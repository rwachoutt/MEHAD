from fastapi import APIRouter
import requests
from requests.auth import HTTPBasicAuth

router = APIRouter()

CLIENT_ID = "23V92W"
CLIENT_SECRET = "f4b55a0cc121ca496997c18e87327bbd"

@router.get("/fitbit/callback")
def fitbit_callback(code: str):
    url = "https://api.fitbit.com/oauth2/token"
    data = {
        "client_id": CLIENT_ID,
        "grant_type": "authorization_code",
        "redirect_uri": "http://localhost:8000/fitbit/callback",
        "code": code
    }

    response = requests.post(
        url,
        data=data,
        auth=HTTPBasicAuth(CLIENT_ID, CLIENT_SECRET)
    )

    token_data = response.json()
    print("TOKEN:", token_data)
    return token_data
