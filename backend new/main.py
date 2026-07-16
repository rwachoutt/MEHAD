# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import mysql.connector
import bcrypt
import random



# دالة لتشفير الباسورد
def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

# دالة للتحقق من الباسورد عند تسجيل الدخول
def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

app = FastAPI(title="Seizure System API")

from fitbit_auth import router as fitbit_router
app.include_router(fitbit_router)


from auth_code.auth import router as auth_router
app.include_router(auth_router)

from predict import router as ai_router
app.include_router(ai_router)

# ---------------------------
# Database connection helper
# ---------------------------
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="project"
    )

from business_bridge import router as business_router

app.include_router(business_router)

# ---------------------------
# Pydantic models
# ---------------------------

class Patient(BaseModel):
    Patient_Name: str
    Age: int
    Medical_History: str

class Caregiver(BaseModel):
    Caregiver_Name: str
    Phone_Number: str

class WearableDevice(BaseModel):
    Model: str
    Patient_ID: int

class DataFeature(BaseModel):
    Feature_Name: str
    Feature_Category: str
    Measurement_Unit: str
    Sensor_Signal: str
    Device_ID: int

class HealthRecord(BaseModel):
    Data_Source: str
    Relevant_Clinical_Data: str
    Patient_ID: int

class MachineLearningModel(BaseModel):
    Algorithm_Type: str
    Model_Architecture: str

class SeizureEvent(BaseModel):
    Arrival_Outcome: str
    Probability: float
    Patient_ID: int

class Notification(BaseModel):
    Target_Channel: str
    Seizure_ID: int
    Caregiver_ID: int

class PatientCaregiver(BaseModel):
    Patient_ID: int
    Caregiver_ID: int

class Utilize(BaseModel):
    Feature_ID: int
    Model_ID: int

class BasedOn(BaseModel):
    Model_ID: int
    EMR_Record_ID: int

class Informs(BaseModel):
    Feature_ID: int
    Seizure_ID: int

class Generate(BaseModel):
    Model_ID: int
    Seizure_ID: int

class PredictRequest(BaseModel):
    Patient_ID: int
    Seizure_Type: str
    Seizure_Time: str  

class OTPVerify(BaseModel):
     Email: str
     OTP_Code: str
     
class ResetPassword(BaseModel):
      Email: str
      New_Password: str

    
# نموذج إنشاء مستخدم جديد
class UserAccount(BaseModel):
    Name: str
    Email: str
    Password: str
    Phone_Number: str   
    Patient_ID: Optional[int] = None
    Role: Optional[str] = "PATIENT"
    Is_Active: Optional[bool] = True

# نموذج تحديث بيانات المستخدم
class UserUpdate(BaseModel):
    Name: Optional[str] = None
    Email: Optional[str] = None
    Password: Optional[str] = None
    Phone_Number: Optional[str] = None   # ← نضيفها هنا
    Patient_ID: Optional[int] = None
    Role: Optional[str] = None
    Is_Active: Optional[bool] = None

# نموذج تسجيل الدخول
class LoginRequest(BaseModel):
    Email: str
    Password: str

from pydantic import BaseModel

class EEGInput(BaseModel):
    signal: list  # لازم تكون قائمة طولها 15360



# PATIENT CRUD


@app.post("/patients")
def create_patient(patient: Patient):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Patient (Patient_Name, Age, Medical_History) VALUES (%s, %s, %s)",
        (patient.Patient_Name, patient.Age, patient.Medical_History)
    )
    db.commit()
    patient_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"Patient_ID": patient_id, **patient.dict()}

@app.get("/patients")
def get_patients():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Patient")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Patient WHERE Patient_ID=%s", (patient_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Patient not found")
    return row

@app.put("/patients/{patient_id}")
def update_patient(patient_id: int, patient: Patient):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "UPDATE Patient SET Patient_Name=%s, Age=%s, Medical_History=%s WHERE Patient_ID=%s",
        (patient.Patient_Name, patient.Age, patient.Medical_History, patient_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Patient updated"}

@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Patient WHERE Patient_ID=%s", (patient_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Patient deleted"}


# CAREGIVER CRUD

@app.post("/caregivers")
def create_caregiver(caregiver: Caregiver):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Caregiver (Caregiver_Name, Phone_Number) VALUES (%s, %s)",
        (caregiver.Caregiver_Name, caregiver.Phone_Number)
    )
    db.commit()
    caregiver_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"Caregiver_ID": caregiver_id, **caregiver.dict()}

@app.get("/caregivers")
def get_caregivers():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Caregiver")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/caregivers/{caregiver_id}")
def get_caregiver(caregiver_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Caregiver WHERE Caregiver_ID=%s", (caregiver_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Caregiver not found")
    return row

@app.put("/caregivers/{caregiver_id}")
def update_caregiver(caregiver_id: int, caregiver: Caregiver):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "UPDATE Caregiver SET Caregiver_Name=%s, Phone_Number=%s WHERE Caregiver_ID=%s",
        (caregiver.Caregiver_Name, caregiver.Phone_Number, caregiver_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Caregiver updated"}

@app.delete("/caregivers/{caregiver_id}")
def delete_caregiver(caregiver_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Caregiver WHERE Caregiver_ID=%s", (caregiver_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Caregiver deleted"}


# WEARABLE_DEVICE CRUD

@app.post("/devices")
def create_device(device: WearableDevice):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Wearable_Device (Model, Patient_ID) VALUES (%s, %s)",
        (device.Model, device.Patient_ID)
    )
    db.commit()
    device_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"Device_ID": device_id, **device.dict()}

@app.get("/devices")
def get_devices():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Wearable_Device")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/devices/{device_id}")
def get_device(device_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Wearable_Device WHERE Device_ID=%s", (device_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Device not found")
    return row

@app.put("/devices/{device_id}")
def update_device(device_id: int, device: WearableDevice):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "UPDATE Wearable_Device SET Model=%s, Patient_ID=%s WHERE Device_ID=%s",
        (device.Model, device.Patient_ID, device_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Device updated"}

@app.delete("/devices/{device_id}")
def delete_device(device_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Wearable_Device WHERE Device_ID=%s", (device_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Device deleted"}


# DATA_FEATURE CRUD

@app.post("/features")
def create_feature(feature: DataFeature):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """INSERT INTO Data_Feature
           (Feature_Name, Feature_Category, Measurement_Unit, Sensor_Signal, Device_ID)
           VALUES (%s, %s, %s, %s, %s)""",
        (feature.Feature_Name, feature.Feature_Category,
         feature.Measurement_Unit, feature.Sensor_Signal, feature.Device_ID)
    )
    db.commit()
    feature_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"Feature_ID": feature_id, **feature.dict()}

@app.get("/features")
def get_features():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Data_Feature")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/features/{feature_id}")
def get_feature(feature_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Data_Feature WHERE Feature_ID=%s", (feature_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Feature not found")
    return row

@app.put("/features/{feature_id}")
def update_feature(feature_id: int, feature: DataFeature):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """UPDATE Data_Feature
           SET Feature_Name=%s, Feature_Category=%s, Measurement_Unit=%s,
               Sensor_Signal=%s, Device_ID=%s
           WHERE Feature_ID=%s""",
        (feature.Feature_Name, feature.Feature_Category,
         feature.Measurement_Unit, feature.Sensor_Signal,
         feature.Device_ID, feature_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Feature updated"}

@app.delete("/features/{feature_id}")
def delete_feature(feature_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Data_Feature WHERE Feature_ID=%s", (feature_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Feature deleted"}


# HEALTH_RECORD CRUD

@app.post("/health-records")
def create_health_record(record: HealthRecord):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """INSERT INTO Health_Record
           (Data_Source, Relevant_Clinical_Data, Patient_ID)
           VALUES (%s, %s, %s)""",
        (record.Data_Source, record.Relevant_Clinical_Data, record.Patient_ID)
    )
    db.commit()
    emr_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"EMR_Record_ID": emr_id, **record.dict()}

@app.get("/health-records")
def get_health_records():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Health_Record")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/health-records/{emr_id}")
def get_health_record(emr_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Health_Record WHERE EMR_Record_ID=%s", (emr_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Health record not found")
    return row

@app.put("/health-records/{emr_id}")
def update_health_record(emr_id: int, record: HealthRecord):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """UPDATE Health_Record
           SET Data_Source=%s, Relevant_Clinical_Data=%s, Patient_ID=%s
           WHERE EMR_Record_ID=%s""",
        (record.Data_Source, record.Relevant_Clinical_Data, record.Patient_ID, emr_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Health record updated"}

@app.delete("/health-records/{emr_id}")
def delete_health_record(emr_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Health_Record WHERE EMR_Record_ID=%s", (emr_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Health record deleted"}


# MACHINE_LEARNING_MODEL CRUD


@app.post("/models")
def create_model(model: MachineLearningModel):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Machine_Learning_Model (Algorithm_Type, Model_Architecture) VALUES (%s, %s)",
        (model.Algorithm_Type, model.Model_Architecture)
    )
    db.commit()
    model_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"Model_ID": model_id, **model.dict()}

@app.get("/models")
def get_models():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Machine_Learning_Model")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/models/{model_id}")
def get_model(model_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Machine_Learning_Model WHERE Model_ID=%s", (model_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Model not found")
    return row

@app.put("/models/{model_id}")
def update_model(model_id: int, model: MachineLearningModel):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "UPDATE Machine_Learning_Model SET Algorithm_Type=%s, Model_Architecture=%s WHERE Model_ID=%s",
        (model.Algorithm_Type, model.Model_Architecture, model_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Model updated"}

@app.delete("/models/{model_id}")
def delete_model(model_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Machine_Learning_Model WHERE Model_ID=%s", (model_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Model deleted"}


# SEIZURE_EVENT CRUD

@app.post("/seizure-events")
def create_seizure_event(event: SeizureEvent):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """INSERT INTO Seizure_Event (Arrival_Outcome, Probability, Patient_ID)
           VALUES (%s, %s, %s)""",
        (event.Arrival_Outcome, event.Probability, event.Patient_ID)
    )
    db.commit()
    seizure_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"Seizure_ID": seizure_id, **event.dict()}

@app.get("/seizure-events")
def get_seizure_events():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Seizure_Event")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/seizure-events/{seizure_id}")
def get_seizure_event(seizure_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Seizure_Event WHERE Seizure_ID=%s", (seizure_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Seizure event not found")
    return row

@app.put("/seizure-events/{seizure_id}")
def update_seizure_event(seizure_id: int, event: SeizureEvent):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """UPDATE Seizure_Event
           SET Arrival_Outcome=%s, Probability=%s, Patient_ID=%s
           WHERE Seizure_ID=%s""",
        (event.Arrival_Outcome, event.Probability, event.Patient_ID, seizure_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Seizure event updated"}

@app.delete("/seizure-events/{seizure_id}")
def delete_seizure_event(seizure_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Seizure_Event WHERE Seizure_ID=%s", (seizure_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Seizure event deleted"}


# NOTIFICATION CRUD

@app.post("/notifications")
def create_notification(notification: Notification):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """INSERT INTO Notification (Target_Channel, Seizure_ID, Caregiver_ID)
           VALUES (%s, %s, %s)""",
        (notification.Target_Channel, notification.Seizure_ID, notification.Caregiver_ID)
    )
    db.commit()
    notification_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"Notification_ID": notification_id, **notification.dict()}

@app.get("/notifications")
def get_notifications():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Notification")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/notifications/{notification_id}")
def get_notification(notification_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Notification WHERE Notification_ID=%s", (notification_id,))
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Notification not found")
    return row

@app.put("/notifications/{notification_id}")
def update_notification(notification_id: int, notification: Notification):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        """UPDATE Notification
           SET Target_Channel=%s, Seizure_ID=%s, Caregiver_ID=%s
           WHERE Notification_ID=%s""",
        (notification.Target_Channel, notification.Seizure_ID,
         notification.Caregiver_ID, notification_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Notification updated"}

@app.delete("/notifications/{notification_id}")
def delete_notification(notification_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM Notification WHERE Notification_ID=%s", (notification_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Notification deleted"}


# PATIENT_CAREGIVER CRUD (M:M)


@app.post("/patient-caregivers")
def create_patient_caregiver(link: PatientCaregiver):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Patient_Caregiver (Patient_ID, Caregiver_ID) VALUES (%s, %s)",
        (link.Patient_ID, link.Caregiver_ID)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Patient-Caregiver link created"}

@app.get("/patient-caregivers")
def get_patient_caregivers():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Patient_Caregiver")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/patient-caregivers/{patient_id}/{caregiver_id}")
def get_patient_caregiver(patient_id: int, caregiver_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM Patient_Caregiver WHERE Patient_ID=%s AND Caregiver_ID=%s",
        (patient_id, caregiver_id)
    )
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Link not found")
    return row

@app.delete("/patient-caregivers/{patient_id}/{caregiver_id}")
def delete_patient_caregiver(patient_id: int, caregiver_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "DELETE FROM Patient_Caregiver WHERE Patient_ID=%s AND Caregiver_ID=%s",
        (patient_id, caregiver_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Patient-Caregiver link deleted"}


# UTILIZE CRUD (M:M Feature-Model)


@app.post("/utilize")
def create_utilize(link: Utilize):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Utilize (Feature_ID, Model_ID) VALUES (%s, %s)",
        (link.Feature_ID, link.Model_ID)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Utilize link created"}

@app.get("/utilize")
def get_utilize():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Utilize")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/utilize/{feature_id}/{model_id}")
def get_utilize_link(feature_id: int, model_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM Utilize WHERE Feature_ID=%s AND Model_ID=%s",
        (feature_id, model_id)
    )
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Utilize link not found")
    return row

@app.delete("/utilize/{feature_id}/{model_id}")
def delete_utilize(feature_id: int, model_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "DELETE FROM Utilize WHERE Feature_ID=%s AND Model_ID=%s",
        (feature_id, model_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Utilize link deleted"}


# BASED_ON CRUD (M:M Model-Health_Record)


@app.post("/based-on")
def create_based_on(link: BasedOn):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Based_On (Model_ID, EMR_Record_ID) VALUES (%s, %s)",
        (link.Model_ID, link.EMR_Record_ID)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Based_On link created"}

@app.get("/based-on")
def get_based_on():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Based_On")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/based-on/{model_id}/{emr_id}")
def get_based_on_link(model_id: int, emr_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM Based_On WHERE Model_ID=%s AND EMR_Record_ID=%s",
        (model_id, emr_id)
    )
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Based_On link not found")
    return row

@app.delete("/based-on/{model_id}/{emr_id}")
def delete_based_on(model_id: int, emr_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "DELETE FROM Based_On WHERE Model_ID=%s AND EMR_Record_ID=%s",
        (model_id, emr_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Based_On link deleted"}

# INFORMS CRUD (M:M Feature-Seizure)

@app.post("/informs")
def create_informs(link: Informs):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Informs (Feature_ID, Seizure_ID) VALUES (%s, %s)",
        (link.Feature_ID, link.Seizure_ID)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Informs link created"}

@app.get("/informs")
def get_informs():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Informs")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/informs/{feature_id}/{seizure_id}")
def get_informs_link(feature_id: int, seizure_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM Informs WHERE Feature_ID=%s AND Seizure_ID=%s",
        (feature_id, seizure_id)
    )
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Informs link not found")
    return row

@app.delete("/informs/{feature_id}/{seizure_id}")
def delete_informs(feature_id: int, seizure_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "DELETE FROM Informs WHERE Feature_ID=%s AND Seizure_ID=%s",
        (feature_id, seizure_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Informs link deleted"}


# GENERATE CRUD (M:M Model-Seizure)


@app.post("/generate-links")
def create_generate(link: Generate):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO Generate (Model_ID, Seizure_ID) VALUES (%s, %s)",
        (link.Model_ID, link.Seizure_ID)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Generate link created"}

@app.get("/generate-links")
def get_generate_links():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Generate")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

@app.get("/generate-links/{model_id}/{seizure_id}")
def get_generate_link(model_id: int, seizure_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM Generate WHERE Model_ID=%s AND Seizure_ID=%s",
        (model_id, seizure_id)
    )
    row = cursor.fetchone()
    cursor.close()
    db.close()
    if not row:
        raise HTTPException(404, "Generate link not found")
    return row

@app.delete("/generate-links/{model_id}/{seizure_id}")
def delete_generate(model_id: int, seizure_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "DELETE FROM Generate WHERE Model_ID=%s AND Seizure_ID=%s",
        (model_id, seizure_id)
    )
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Generate link deleted"}


# إنشاء مستخدم جديد مع تشفير الباسورد
@app.post("/users")
def create_user(user: UserAccount):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    hashed_pw = hash_password(user.Password)

    cursor.execute(
        """INSERT INTO User_Account 
           (Email, Password_Hash, Patient_ID, Role, Is_Active)
           VALUES (%s, %s, %s, %s, %s)""",
        (user.Email, hashed_pw, user.Patient_ID, user.Role, user.Is_Active)
    )
    db.commit()

    user_id = cursor.lastrowid
    cursor.close()
    db.close()

    return {"User_ID": user_id, "Email": user.Email, "Role": user.Role}

# جلب جميع المستخدمين (بدون إظهار Password_Hash)
@app.get("/users")
def get_users():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT User_ID, Email, Patient_ID, Role, Is_Active, Created_At FROM User_Account"
    )
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows


# جلب مستخدم واحد
@app.get("/users/{user_id}")
def get_user(user_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT User_ID, Email, Patient_ID, Role, Is_Active, Created_At FROM User_Account WHERE User_ID=%s",
        (user_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    db.close()

    if not row:
        raise HTTPException(404, "User not found")

    return row

# تحديث بيانات المستخدم (مع إعادة تشفير الباسورد إذا تغيّر)
@app.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM User_Account WHERE User_ID=%s", (user_id,))
    existing = cursor.fetchone()

    if not existing:
        raise HTTPException(404, "User not found")

    new_email = user.Email or existing["Email"]
    new_patient = user.Patient_ID if user.Patient_ID is not None else existing["Patient_ID"]
    new_role = user.Role or existing["Role"]
    new_active = user.Is_Active if user.Is_Active is not None else existing["Is_Active"]

    if user.Password:
        new_hash = hash_password(user.Password)
    else:
        new_hash = existing["Password_Hash"]

    cursor.execute(
        """UPDATE User_Account
           SET Email=%s, Password_Hash=%s, Patient_ID=%s, Role=%s, Is_Active=%s
           WHERE User_ID=%s""",
        (new_email, new_hash, new_patient, new_role, new_active, user_id)
    )

    db.commit()
    cursor.close()
    db.close()

    return {"message": "User updated"}

# حذف مستخدم
@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("DELETE FROM User_Account WHERE User_ID=%s", (user_id,))
    db.commit()
    cursor.close()
    db.close()
    return {"message": "User deleted"}


#  تسجيل الدخول (Login)


@app.post("/login")
def login(req: LoginRequest):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM User_Account WHERE Email=%s", (req.Email,))
    user = cursor.fetchone()

    cursor.close()
    db.close()

    if not user:
        raise HTTPException(401, "Invalid email or password")

    if not verify_password(req.Password, user["Password_Hash"]):
        raise HTTPException(401, "Invalid email or password")

    return {
        "message": "Login successful",
        "User_ID": user["User_ID"],
        "Role": user["Role"]
    }
from datetime import datetime, timedelta

class OTPRequest(BaseModel):
    Email: str

@app.post("/send-otp")
def send_otp(request: OTPRequest):
    otp = str(random.randint(100000, 999999))
    expiration = datetime.now() + timedelta(minutes=5)

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "INSERT INTO OTP_Codes (Email, OTP_Code, Expiration) VALUES (%s, %s, %s)",
        (request.Email, otp, expiration)
    )
    db.commit()
    cursor.close()
    db.close()

    print("OTP:", otp)  # مؤقتًا نطبعه في السيرفر

    return {"message": "OTP sent to email"}
   
@app.post("/verify-otp")
def verify_otp(data: OTPVerify):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM OTP_Codes WHERE Email=%s ORDER BY OTP_ID DESC LIMIT 1",
        (data.Email,)
    )
    row = cursor.fetchone()

    if not row:
        raise HTTPException(404, "No OTP found for this email")

    if row["OTP_Code"] != data.OTP_Code:
        raise HTTPException(400, "Invalid OTP")

    if datetime.now() > row["Expiration"]:
        raise HTTPException(400, "OTP expired")

    cursor.close()
    db.close()

    return {"message": "OTP verified successfully"}

#reset password
@app.post("/reset-password")
def reset_password(data: ResetPassword):
    hashed = hash_password(data.New_Password)

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "UPDATE User_Account SET Password_Hash=%s WHERE Email=%s",
        (hashed, data.Email)
    )
    db.commit()
    cursor.close()
    db.close()

    return {"message": "Password updated successfully"}


# MOCK AI ENDPOINT
@app.post("/predict")
def predict(req: PredictRequest):
    return {
        "prediction": "High risk",
        "confidence": 0.87,
        "model_version": "mock-v1"
    }
