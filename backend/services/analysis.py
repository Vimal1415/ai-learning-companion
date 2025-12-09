import os
import tempfile
from dotenv import load_dotenv
import boto3
from pypdf import PdfReader

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION")
AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")

s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
)

def download_from_s3(s3_key: str) -> str:
    """
    Download object `s3_key` from configured bucket to a temp file.
    Returns local file path.
    """
    fd, tmp_path = tempfile.mkstemp(suffix=os.path.splitext(s3_key)[1] or ".pdf")
    os.close(fd)  # we will open it separately for writing
    with open(tmp_path, "wb") as f:
        s3_client.download_fileobj(Bucket=AWS_BUCKET_NAME, Key=s3_key, Fileobj=f)
    return tmp_path

def extract_text_from_pdf_path(path: str) -> str:
    """
    Extract text using pypdf from a local file path.
    Returns full text as a string.
    """
    reader = PdfReader(path)
    out_text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            out_text.append(page_text)
    return "\n\n".join(out_text)

def split_text_into_chunks(text: str, max_chars: int = 2000, overlap: int = 200):
    """
    Yield chunks of text sized approx <= max_chars with overlap.
    """
    start = 0
    L = len(text)
    while start < L:
        end = min(start + max_chars, L)
        chunk = text[start:end]
        yield chunk
        start = max(end - overlap, end)
