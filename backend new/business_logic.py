from flask import Flask, request, jsonify
import requests
import mysql.connector
from email_service import send_email

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Qa123456M",
        database="project"
    )

@app.route('/process-data', methods=['POST'])
def handle_logic():
    data = request.json
    patient_id = data.get("patient_id")

    if not patient_id:
        return jsonify({"error": "patient_id is required"}), 400

    if "data" not in data:
        return jsonify({"error": "data is required"}), 400

    ai_res = requests.post(
        "http://127.0.0.1:8000/ai/predict",
        json={"data": data["data"]}
    ).json()

    prob = ai_res.get("probability", 0)
    pred = ai_res.get("prediction", 0)
    m_id = ai_res.get("model_id", 1)

    db = get_db()
    cursor = db.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            INSERT INTO Seizure_Event (Arrival_Outcome, Probability, Patient_ID)
            VALUES (%s, %s, %s)
            """,
            (str(pred), prob, patient_id)
        )
        s_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO Generate (Model_ID, Seizure_ID) VALUES (%s, %s)",
            (m_id, s_id)
        )

        if pred != 0 and prob >= 0.8:

            cursor.execute(
                "SELECT Email FROM User_Account WHERE Patient_ID = %s",
                (patient_id,)
            )
            patient = cursor.fetchone()

            if patient and patient.get("Email"):
                send_email(
                    patient["Email"],
                    "Seizure Risk Alert",
                    patient_id,
                    prob,
                    recipient_type="patient"
                )

            cursor.execute(
                """
                SELECT Caregiver.Email, Caregiver.Caregiver_ID
                FROM Caregiver
                JOIN Patient_Caregiver
                    ON Caregiver.Caregiver_ID = Patient_Caregiver.Caregiver_ID
                WHERE Patient_Caregiver.Patient_ID = %s
                """,
                (patient_id,)
            )
            caregivers = cursor.fetchall()

            for c in caregivers:
                if c.get("Email"):
                    send_email(
                        c["Email"],
                        "Patient Seizure Alert",
                        patient_id,
                        prob,
                        recipient_type="caregiver"
                    )

                    cursor.execute(
                        """
                        INSERT INTO Notification (Target_Channel, Seizure_ID, Caregiver_ID)
                        VALUES (%s, %s, %s)
                        """,
                        ("Email", s_id, c["Caregiver_ID"])
                    )

        db.commit()
        return jsonify({
            "status": "success",
            "message": "Processing completed successfully",
            "seizure_id": s_id,
            "prediction": pred,
            "probability": prob
        }), 201

    except Exception as e:
        db.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        cursor.close()
        db.close()

if __name__ == '__main__':
    app.run(port=5000, debug=True)