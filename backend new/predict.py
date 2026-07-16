from fastapi import APIRouter
from pydantic import BaseModel
from ai_model import model
from preprocessing import preprocess_signal
import torch
import torch.nn.functional as F

router = APIRouter(prefix="/ai", tags=["AI"])

class SignalInput(BaseModel):
    data: list

@router.post("/predict")
def predict(input: SignalInput):
    data = input.data

    print("===== DEBUG START =====")

    # 1) RAW INPUT
    print("RAW LENGTH:", len(data))
    print("RAW FIRST 20:", data[:20])

    # 2) AFTER PREPROCESSING
    x = preprocess_signal(data)
    print("AFTER PREPROCESSING FIRST 20:", x[0, 0, :20].tolist())
    print("MEAN:", x.mean().item())
    print("STD:", x.std().item())

    # 3) SHAPE BEFORE MODEL
    print("TENSOR SHAPE:", x.shape)

    # 4) MODEL OUTPUT
    with torch.no_grad():
        logits = model(x)
        probs = F.softmax(logits, dim=1)

        print("LOGITS:", logits)
        print("SOFTMAX:", probs)

        predicted_class = torch.argmax(probs, dim=1).item()
        probability = torch.max(probs).item()

    print("===== DEBUG END =====")

    return {
        "prediction": predicted_class,
        "probability": probability,
        "model_id": 1
    }