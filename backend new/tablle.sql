CREATE DATABASE project;
USE project;
-- 1) Patient
CREATE TABLE Patient (
    Patient_ID INT PRIMARY KEY AUTO_INCREMENT,
    Patient_Name VARCHAR(255),
    Age INT,
    Medical_History TEXT
);

-- 2) Caregiver
CREATE TABLE Caregiver (
    Caregiver_ID INT PRIMARY KEY AUTO_INCREMENT,
    Caregiver_Name VARCHAR(255),
    Phone_Number VARCHAR(20),
     Email VARCHAR(255)

);

-- 3) Patient_Caregiver (M:M)
CREATE TABLE Patient_Caregiver (
    Patient_ID INT,
    Caregiver_ID INT,
    PRIMARY KEY (Patient_ID, Caregiver_ID),
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID),
    FOREIGN KEY (Caregiver_ID) REFERENCES Caregiver(Caregiver_ID)
);

-- 4) Wearable_Device
CREATE TABLE Wearable_Device (
    Device_ID INT PRIMARY KEY AUTO_INCREMENT,
    Model VARCHAR(255),
    Patient_ID INT,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID)
);

-- 5) Data_Feature
CREATE TABLE Data_Feature (
    Feature_ID INT PRIMARY KEY AUTO_INCREMENT,
    Feature_Name VARCHAR(255),
    Feature_Category VARCHAR(255),
    Measurement_Unit VARCHAR(255),
    Sensor_Signal VARCHAR(255),
    Device_ID INT,
    FOREIGN KEY (Device_ID) REFERENCES Wearable_Device(Device_ID)
);

-- 6) Health_Record
CREATE TABLE Health_Record (
    EMR_Record_ID INT PRIMARY KEY AUTO_INCREMENT,
    Data_Source VARCHAR(255),
    Relevant_Clinical_Data TEXT,
    Patient_ID INT,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID)
);

-- 7) Machine_Learning_Model
CREATE TABLE Machine_Learning_Model (
    Model_ID INT PRIMARY KEY AUTO_INCREMENT,
    Algorithm_Type VARCHAR(255),
    Model_Architecture TEXT
);

-- 8) Utilize (M:M between Model & Feature)
CREATE TABLE Utilize (
    Feature_ID INT,
    Model_ID INT,
    PRIMARY KEY (Feature_ID, Model_ID),
    FOREIGN KEY (Feature_ID) REFERENCES Data_Feature(Feature_ID),
    FOREIGN KEY (Model_ID) REFERENCES Machine_Learning_Model(Model_ID)
);

-- 9) Based_On (M:M between Model & Health_Record)
CREATE TABLE Based_On (
    Model_ID INT,
    EMR_Record_ID INT,
    PRIMARY KEY (Model_ID, EMR_Record_ID),
    FOREIGN KEY (Model_ID) REFERENCES Machine_Learning_Model(Model_ID),
    FOREIGN KEY (EMR_Record_ID) REFERENCES Health_Record(EMR_Record_ID)
);

-- 10) Seizure_Event
CREATE TABLE Seizure_Event (
    Seizure_ID INT PRIMARY KEY AUTO_INCREMENT,
    Arrival_Outcome VARCHAR(255),
    Probability FLOAT,
    Patient_ID INT,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID)
);

-- 11) Notification
CREATE TABLE Notification (
    Notification_ID INT PRIMARY KEY AUTO_INCREMENT,
    Target_Channel VARCHAR(255),
    Seizure_ID INT,
    Caregiver_ID INT,
    FOREIGN KEY (Seizure_ID) REFERENCES Seizure_Event(Seizure_ID),
    FOREIGN KEY (Caregiver_ID) REFERENCES Caregiver(Caregiver_ID)
);

-- 12) Informs (M:M between Feature & Seizure)
CREATE TABLE Informs (
    Feature_ID INT,
    Seizure_ID INT,
    PRIMARY KEY (Feature_ID, Seizure_ID),
    FOREIGN KEY (Feature_ID) REFERENCES Data_Feature(Feature_ID),
    FOREIGN KEY (Seizure_ID) REFERENCES Seizure_Event(Seizure_ID)
);

-- 13) Generate (M:M between Model & Seizure)
CREATE TABLE Generate (
    Model_ID INT,
    Seizure_ID INT,
    PRIMARY KEY (Model_ID, Seizure_ID),
    FOREIGN KEY (Model_ID) REFERENCES Machine_Learning_Model(Model_ID),
    FOREIGN KEY (Seizure_ID) REFERENCES Seizure_Event(Seizure_ID)
);
CREATE TABLE User_Account (
    User_ID INT PRIMARY KEY AUTO_INCREMENT,
    Email VARCHAR(255) UNIQUE NOT NULL,
    Password_Hash VARCHAR(255) NOT NULL,
    Patient_ID INT,
    Role VARCHAR(50) DEFAULT 'PATIENT',
    Is_Active BOOLEAN DEFAULT TRUE,
    Created_At DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID)
);

