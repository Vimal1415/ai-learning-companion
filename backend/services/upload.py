import boto3
import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION")
AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")

s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION,
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
)

def upload_file_to_s3(file_path: str, filename: str):
    # open the file in binary mode
    with open(file_path, "rb") as f:
        s3_client.upload_fileobj(f, AWS_BUCKET_NAME, filename)

    return f"https://{AWS_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{filename}"
print("BUCKET:", AWS_BUCKET_NAME)
print("REGION:", AWS_REGION)


