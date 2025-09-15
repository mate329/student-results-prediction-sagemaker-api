#!/usr/bin/env python3
import aws_cdk as cdk
from aws_cdk import (
    Stack,
    aws_iam as iam,
)
from constructs import Construct


class GitHubActionsBootstrapStack(Stack):
    """
    Bootstrap stack that creates the GitHub Actions OIDC role.
    This must be deployed once manually before the CI/CD pipeline can take over.
    """
    
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # GitHub Actions OIDC Role for CI/CD Pipeline
        github_actions_role = iam.Role(
            self,
            "GitHubActionsRole",
            role_name="StudentPredictionGitHubActionsRole",
            assumed_by=iam.FederatedPrincipal(
                federated=f"arn:aws:iam::{self.account}:oidc-provider/token.actions.githubusercontent.com",
                conditions={
                    "StringEquals": {
                        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
                    },
                    "StringLike": {
                        "token.actions.githubusercontent.com:sub": "repo:mate329/student-results-prediction-sagemaker-api:*"
                    }
                },
                assume_role_action="sts:AssumeRoleWithWebIdentity"
            ),
            inline_policies={
                "GitHubActionsCDKPolicy": iam.PolicyDocument(
                    statements=[
                        # CloudFormation permissions for CDK
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "cloudformation:CreateStack",
                                "cloudformation:UpdateStack",
                                "cloudformation:DeleteStack",
                                "cloudformation:DescribeStacks",
                                "cloudformation:DescribeStackEvents",
                                "cloudformation:DescribeStackResources",
                                "cloudformation:GetTemplate",
                                "cloudformation:ListStackResources",
                                "cloudformation:ValidateTemplate",
                                "cloudformation:CreateChangeSet",
                                "cloudformation:DeleteChangeSet",
                                "cloudformation:DescribeChangeSet",
                                "cloudformation:ExecuteChangeSet"
                            ],
                            resources=[
                                f"arn:aws:cloudformation:{self.region}:{self.account}:stack/SageMakerEndpointStack/*",
                                f"arn:aws:cloudformation:{self.region}:{self.account}:stack/CDKToolkit/*"
                            ]
                        ),
                        # S3 permissions for CDK assets and model artifacts
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "s3:CreateBucket",
                                "s3:DeleteBucket",
                                "s3:GetBucketLocation",
                                "s3:GetBucketPolicy",
                                "s3:PutBucketPolicy",
                                "s3:DeleteBucketPolicy",
                                "s3:GetObject",
                                "s3:PutObject",
                                "s3:DeleteObject",
                                "s3:ListBucket",
                                "s3:GetBucketVersioning",
                                "s3:PutBucketVersioning"
                            ],
                            resources=[
                                f"arn:aws:s3:::cdk-*-assets-{self.account}-{self.region}",
                                f"arn:aws:s3:::cdk-*-assets-{self.account}-{self.region}/*"
                            ]
                        ),
                        # ECR permissions for container images
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "ecr:CreateRepository",
                                "ecr:DeleteRepository",
                                "ecr:DescribeRepositories",
                                "ecr:GetAuthorizationToken",
                                "ecr:BatchCheckLayerAvailability",
                                "ecr:GetDownloadUrlForLayer",
                                "ecr:BatchGetImage",
                                "ecr:PutImage",
                                "ecr:InitiateLayerUpload",
                                "ecr:UploadLayerPart",
                                "ecr:CompleteLayerUpload",
                                "ecr:DescribeImages",
                                "ecr:GetRepositoryPolicy",
                                "ecr:SetRepositoryPolicy"
                            ],
                            resources=["*"]  # ECR requires wildcard for some operations
                        ),
                        # SageMaker permissions
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "sagemaker:CreateModel",
                                "sagemaker:DeleteModel",
                                "sagemaker:DescribeModel",
                                "sagemaker:CreateEndpointConfig",
                                "sagemaker:DeleteEndpointConfig",
                                "sagemaker:DescribeEndpointConfig",
                                "sagemaker:CreateEndpoint",
                                "sagemaker:DeleteEndpoint",
                                "sagemaker:DescribeEndpoint",
                                "sagemaker:UpdateEndpoint"
                            ],
                            resources=[
                                f"arn:aws:sagemaker:{self.region}:{self.account}:model/*",
                                f"arn:aws:sagemaker:{self.region}:{self.account}:endpoint-config/*",
                                f"arn:aws:sagemaker:{self.region}:{self.account}:endpoint/*"
                            ]
                        ),
                        # Lambda permissions
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "lambda:CreateFunction",
                                "lambda:DeleteFunction",
                                "lambda:UpdateFunctionCode",
                                "lambda:UpdateFunctionConfiguration",
                                "lambda:GetFunction",
                                "lambda:ListFunctions",
                                "lambda:AddPermission",
                                "lambda:RemovePermission",
                                "lambda:TagResource",
                                "lambda:UntagResource"
                            ],
                            resources=[f"arn:aws:lambda:{self.region}:{self.account}:function:*"]
                        ),
                        # API Gateway permissions
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "apigateway:GET",
                                "apigateway:POST",
                                "apigateway:PUT",
                                "apigateway:DELETE",
                                "apigateway:PATCH"
                            ],
                            resources=[f"arn:aws:apigateway:{self.region}::/*"]
                        ),
                        # IAM permissions for role management
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "iam:CreateRole",
                                "iam:DeleteRole",
                                "iam:GetRole",
                                "iam:PassRole",
                                "iam:AttachRolePolicy",
                                "iam:DetachRolePolicy",
                                "iam:PutRolePolicy",
                                "iam:DeleteRolePolicy",
                                "iam:GetRolePolicy",
                                "iam:TagRole",
                                "iam:UntagRole"
                            ],
                            resources=[
                                f"arn:aws:iam::{self.account}:role/SageMakerEndpointStack-*",
                                f"arn:aws:iam::{self.account}:role/cdk-*"
                            ]
                        ),
                        # SSM permissions
                        iam.PolicyStatement(
                            effect=iam.Effect.ALLOW,
                            actions=[
                                "ssm:GetParameter",
                                "ssm:GetParameters",
                                "ssm:GetParametersByPath"
                            ],
                            resources=["*"]
                        )
                    ]
                )
            }
        )

        # Output the role ARN for use in GitHub Actions
        cdk.CfnOutput(
            self,
            "GitHubActionsRoleArn",
            value=github_actions_role.role_arn,
            description="ARN of the GitHub Actions role for CI/CD pipeline",
            export_name="GitHubActionsRoleArn"
        )


if __name__ == "__main__":
    app = cdk.App()
    GitHubActionsBootstrapStack(app, "GitHubActionsBootstrapStack")
    app.synth()