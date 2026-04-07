import os
from dotenv import load_dotenv

def get_api_key():
    """
    Tải biến môi trường từ tệp .env và trả về OPENAI_API_KEY.
    """
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key.strip() == "":
        raise ValueError("Không tìm thấy OPENAI_API_KEY hợp lệ trong file .env")
    return api_key
