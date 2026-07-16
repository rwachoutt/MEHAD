import requests
from fastapi import APIRouter, HTTPException

router = APIRouter()

@router.post("/process-data")
def forward_to_business_logic(data: dict):
    try:
        res = requests.post("http://127.0.0.1:5000/process-data", json=data)
        return res.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))