import time
import requests
import numpy as np
import torch

# استيراد الموديل الجاهز من ai_model.py
from ai_model import model

# استيراد دالة المعالجة من preprocessing.py
from preprocessing import preprocess_signal

# استيراد دالة الإيميل من email_service.py
from email_service import send_email


FITBIT_TOKEN = "YOUR_TOKEN_HERE"


def get_data(url, token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response.json()


def poll_signals():
    data = {}

    # 1) Heart Rate
    data["heart"] = get_data(
        "https://api.fitbit.com/1/user/-/activities/heart/date/today/1d.json",
        FITBIT_TOKEN
    )

    # 2) Steps
    data["steps"] = get_data(
        "https://api.fitbit.com/1/user/-/activities/steps/date/today/1d.json",
        FITBIT_TOKEN
    )

    # 3) Sleep
    data["sleep"] = get_data(
        "https://api.fitbit.com/1.2/user/-/sleep/date/today.json",
        FITBIT_TOKEN
    )

    # 4) SpO2
    data["spo2"] = get_data(
        "https://api.fitbit.com/1/user/-/spo2/date/today.json",
        FITBIT_TOKEN
    )

    # 5) HRV
    data["hrv"] = get_data(
        "https://api.fitbit.com/1/user/-/hrv/date/today/1d.json",
        FITBIT_TOKEN
    )

    return data

def extract_multi_signal(data):
    # Heart Rate
    try:
        hr = data["heart"]["activities-heart"][0]["value"]["heartRateZones"][0]["min"]
    except:
        hr = 70

    # Steps
    try:
        steps = data["steps"]["activities-steps"][0]["value"]
    except:
        steps = 0

    # Sleep efficiency
    try:
        sleep = data["sleep"]["sleep"][0]["efficiency"]
    except:
        sleep = 0

    # SpO2
    try:
        spo2 = data["spo2"]["spo2"][0]["value"]["avg"]
    except:
        spo2 = 97

    # HRV
    try:
        hrv = data["hrv"]["hrv"][0]["value"]["dailyRmssd"]
    except:
        hrv = 30

    # Normalize values
    hr_norm = hr / 200
    steps_norm = steps / 20000
    spo2_norm = spo2 / 100
    hrv_norm = hrv / 200
    sleep_norm = sleep / 100

    # Weighted combination
    combined = (
        hr_norm * 0.30 +
        spo2_norm * 0.25 +
        hrv_norm * 0.20 +
        sleep_norm * 0.15 +
        steps_norm * 0.10
    )

    # Repeat to match model input length
    signal = [combined] * 15360

    return signal



def main():
    print("SYSTEM STARTED")

    while True:
        print("\n--- Polling Fitbit ---")

        # 1) Fetch all signals
        data = poll_signals()

        # 2) Convert to multi-signal
        signal = extract_multi_signal(data)

        # 3) Preprocess
        x = preprocess_signal(signal)

        # 4) Predict
        with torch.no_grad():
            output = model(x)
            probs = torch.softmax(output, dim=1)
            predicted_class = torch.argmax(probs, dim=1).item()
            probability = probs[0][predicted_class].item()

        print("Multi-signal sample:", signal[0])
        print("Prediction:", predicted_class, "Probability:", probability)

        # 5) Alert
        if predicted_class == 1:
            send_email(
                to_email="YOUR_EMAIL@gmail.com",
                subject="⚠️ High Seizure Risk Alert",
                patient_id="N/A",
                probability=probability,
                recipient_type="patient"
            )
            print("⚠️ تم إرسال تنبيه عبر الإيميل")

        time.sleep(30)


if __name__ == "__main__":
    main()