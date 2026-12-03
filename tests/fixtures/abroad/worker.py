import boto3

s3 = boto3.client("s3", region_name="eu-central-1")


def upload(path):
    s3.upload_file(path, "media", path)
