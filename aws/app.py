#!/usr/bin/env python3
import aws_cdk as cdk
from aws_cdk import (
    Stack,
    aws_iam as iam,
    aws_ecr_assets as ecr_assets,
    aws_s3_assets as s3_assets,
    aws_sagemaker as sagemaker,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
)
from constructs import Construct


class SageMakerEndpointStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # IAM role for SageMaker to access S3/ECR
        role = iam.Role(
            self,
            "SageMakerRole",
            assumed_by=iam.ServicePrincipal("sagemaker.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("AmazonSageMakerFullAccess"),
                iam.ManagedPolicy.from_aws_managed_policy_name("AmazonS3FullAccess"),
            ],
        )

        # 1. Build & push Docker image from local ./container folder
        image_asset = ecr_assets.DockerImageAsset(
            self,
            "XGBImage",
            directory="./docker",  # Path where Dockerfile + inference.py live
        )

        # 2. Upload model.tar.gz to S3
        model_asset = s3_assets.Asset(
            self,
            "XGBModel",
            path="./model.tar.gz",
        )

        # 3. Create SageMaker Model
        sm_model = sagemaker.CfnModel(
            self,
            "XGBModelResource",
            execution_role_arn=role.role_arn,
            primary_container=sagemaker.CfnModel.ContainerDefinitionProperty(
                image=image_asset.image_uri,
                model_data_url=model_asset.s3_object_url,
            ),
        )

        # Ensure model.tar.gz upload finishes first
        sm_model.node.add_dependency(model_asset)

        # 4. Create EndpointConfig using Serverless Inference
        endpoint_config = sagemaker.CfnEndpointConfig(
            self,
            "XGBEndpointConfig",
            production_variants=[
                sagemaker.CfnEndpointConfig.ProductionVariantProperty(
                    model_name=sm_model.attr_model_name,
                    initial_variant_weight=1.0,
                    variant_name="AllTraffic",
                    # Serverless config replaces instance_type/initial_instance_count
                    serverless_config=sagemaker.CfnEndpointConfig.ServerlessConfigProperty(
                        memory_size_in_mb=1024,
                        max_concurrency=5,
                    ),
                )
            ],
        )

        # 5. Create Endpoint
        sm_endpoint = sagemaker.CfnEndpoint(
            self,
            "XGBEndpoint",
            endpoint_config_name=endpoint_config.attr_endpoint_config_name,
        )

        # 6. Create the Lambda and open it to public (API Gateway)
        predict_student_score_lambda = _lambda.Function(
            self,
            "PredictStudentScoreLambda",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="lambda_handler.lambda_handler",
            code=_lambda.Code.from_asset(
            "./PredictStudentScore",
            bundling={
                "image": _lambda.Runtime.PYTHON_3_12.bundling_image,
                "command": ["bash", "-c", "pip install aws-lambda-powertools -t /asset-output && cp -r . /asset-output"],
            },
            ),
            environment={
                "SAGEMAKER_ENDPOINT_NAME": sm_endpoint.attr_endpoint_name
            },
            timeout=cdk.Duration.seconds(30)
        )

        # Allow Lambda to invoke SageMaker endpoint
        predict_student_score_lambda.add_to_role_policy(
            iam.PolicyStatement(
                actions=["sagemaker:InvokeEndpoint"],
                resources=[
                    f"arn:aws:sagemaker:{self.region}:{self.account}:endpoint/{sm_endpoint.attr_endpoint_name}"
                ]
            )
        )

        # API Gateway
        api = apigw.RestApi(
            self,
            "StudentScoreApi",
            rest_api_name="StudentScore API",
            description="StudentScore Services API",
            deploy=True,
            deploy_options=apigw.StageOptions(
                stage_name="score"
            ),
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=apigw.Cors.ALL_METHODS,
                allow_headers=apigw.Cors.DEFAULT_HEADERS,
            ),
        )

        # API Gateway Integrations
        predict_score_integration = apigw.LambdaIntegration(predict_student_score_lambda)

        # API Gateway Resources and Methods
        api.root.add_resource("predict-student-score").add_method("POST", predict_score_integration)

        # Outputs
        cdk.CfnOutput(
            self,
            "ApiEndpoint",
            value=api.url,
            description="API Gateway endpoint URL",
            export_name="StudentPredictionApiEndpoint"
        )


app = cdk.App()
SageMakerEndpointStack(app, "SageMakerEndpointStack")
app.synth()