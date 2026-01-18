import json
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('InspectionMetadata')

def lambda_handler(event, context):
    for record in event['Records']:
        body = json.loads(record['body'])
        message = json.loads(body['Message'])

        bucket = message['Records'][0]['s3']['bucket']['name']
        key = message['Records'][0]['s3']['object']['key']

        print(f"Processing image: {bucket}/{key}")

        table.update_item(
            Key={'imageKey': key},
            UpdateExpression="SET #s = :status",
            ExpressionAttributeNames={'#s': 'status'},
            ExpressionAttributeValues={':status': 'processed'}
        )

    return {"status": "success"}
