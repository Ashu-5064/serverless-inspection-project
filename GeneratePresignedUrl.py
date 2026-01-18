import json
import boto3
import time
import random

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('InspectionMetadata')  # DynamoDB table name

BUCKET_NAME = "inspection-images-ashu"  # replace with your bucket

def lambda_handler(event, context):
    try:
        # get file type from request
        body = json.loads(event.get("body", "{}"))
        file_type = body.get("fileType", "application/octet-stream")  # default

        # create unique filename
        key = f"images/{int(time.time())}-{random.randint(1000,9999)}"
        if file_type == "image/png":
            key += ".png"
        elif file_type == "image/jpeg":
            key += ".jpg"
        else:
            key += ".bin"

        # generate presigned URL
        upload_url = s3.generate_presigned_url(
            ClientMethod='put_object',
            Params={
                'Bucket': BUCKET_NAME,
                'Key': key,
                'ContentType': file_type  # must match frontend
            },
            ExpiresIn=300  # valid for 5 minutes
        )

        # store metadata in DynamoDB
        table.put_item(Item={
            'imageKey': key,
            'timestamp': int(time.time()),
            'status': 'pending',
            'fileType': file_type
        })

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'  # allow browser calls
            },
            'body': json.dumps({'uploadUrl': upload_url, 'key': key})
        }

    except Exception as e:
        print(e)
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Failed to generate presigned URL'})
        }
