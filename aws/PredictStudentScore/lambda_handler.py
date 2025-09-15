import json
import boto3
import os

from botocore.exceptions import ClientError
from aws_lambda_powertools import Logger

# Configure logging
logger = Logger()

# Initialize SageMaker runtime client
sagemaker_runtime = boto3.client('sagemaker-runtime')

@logger.inject_lambda_context(log_event=True)
def lambda_handler(event, context):
    """
    Lambda function to handle API requests and invoke SageMaker endpoint
    """
    request_id = context.aws_request_id
    logger.append_keys(request_id=request_id)

    try:
        # Get the endpoint name from environment variable
        endpoint_name = os.environ.get('SAGEMAKER_ENDPOINT_NAME')
        if not endpoint_name:
            return {
                'statusCode': 500,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({
                    'error': 'SageMaker endpoint name not configured'
                })
            }

        # Parse the input data from the API Gateway event
        event_body = json.loads(event.get('body')) if 'body' in event else event

        # Convert input data to JSON string for SageMaker
        # Wrap input data if necessary
        wrapped_input = {"features": event_body}
        payload = json.dumps(wrapped_input)

        # Invoke SageMaker endpoint
        response = sagemaker_runtime.invoke_endpoint(
            EndpointName=endpoint_name,
            ContentType='application/json',
            Body=payload
        )

        # Parse the response
        result = json.loads(response['Body'].read().decode())

        # Return the prediction
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type',
                'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
            },
            'body': json.dumps(result)
        }

    except ClientError as e:
        logger.info(f"SageMaker error: {e}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': 'SageMaker invocation failed',
                'details': str(e)
            })
        }
    except json.JSONDecodeError as e:
        logger.info(f"JSON parsing error: {e}")
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': 'Invalid JSON input',
                'details': str(e)
            })
        }
    except Exception as e:
        logger.info(f"Unexpected error: {e}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'error': 'Internal server error',
                'details': str(e)
            })
        }
