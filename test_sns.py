import boto3
import os
from dotenv import load_dotenv

load_dotenv()

def test_sns_connection():
    print("--- Sentinel SNS Connectivity Test ---")
    
    # 1. Load config
    topic_arn = os.getenv('SNS_TOPIC_ARN')
    region = os.getenv('AWS_DEFAULT_REGION', 'ap-south-1')
    key_id = os.getenv('AWS_ACCESS_KEY_ID')
    
    print(f"Target Topic: {topic_arn}")
    print(f"AWS Region:   {region}")
    print(f"Using Key:    {key_id[:5]}...{key_id[-4:] if key_id else ''}")

    # 2. Initialize Client
    try:
        sns = boto3.client(
            'sns',
            region_name=region,
            aws_access_key_id=key_id,
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
        )
        
        # 3. Send Test Message
        print("\nSending test message...")
        response = sns.publish(
            TopicArn=topic_arn,
            Subject="[SENTINEL] Connection Test",
            Message="Hello! If you are reading this, your AWS SNS configuration for Project Sentinel is working perfectly."
        )
        
        print(f"SUCCESS! Message ID: {response['MessageId']}")
        print("\nCheck your email (and spam folder) for the test alert.")
        print("Note: If you haven't clicked 'Confirm Subscription' in the AWS email, you won't see it yet.")
        
    except Exception as e:
        print(f"\nFAILED: {e}")

if __name__ == "__main__":
    test_sns_connection()
