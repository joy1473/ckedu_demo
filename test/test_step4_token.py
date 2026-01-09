import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = os.getenv('OPENBANK_API_BASE_URL') + "/oauth/2.0/token"

headers = {
    "Content-Type": "application/x-www-form-urlencoded"
}

data = {
    "code": "여기에_받은_인가코드",
    "client_id": os.getenv('OPENBANK_CLIENT_ID'),
    "client_secret": os.getenv('OPENBANK_CLIENT_SECRET'),
    "redirect_uri": os.getenv('OPENBANK_CALLBACK_URL'),
    "grant_type": "authorization_code"
}

response = requests.post(url, headers=headers, data=data)

print(response.json())