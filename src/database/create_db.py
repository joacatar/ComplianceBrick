import random
from faker import Faker
from faker.providers import BaseProvider
from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import Optional

class PatientData(BaseModel):
    patient_id: str = Field(..., pattern=r"^[0-9A-F]{8}$", description="8-char Uppercase Hex ID")
    full_name: str
    ssn: str = Field(..., pattern=r"^\d{3}-\d{2}-\d{4}$", description="US SSN Format")
    email: str
    phone_number: str
    diagnosis: str
    clinical_notes: str

    @field_validator("diagnosis")
    @classmethod
    def check_diagnosis(cls, v: str) -> str:
        allowed_conditions = {
            "Glioblastoma", "Type 2 Diabetes", "Hypertension", "Asthma", "Chronic Kidney Disease"
        }
        if v not in allowed_conditions:
            raise ValidationError(f"Diagnosis '{v}' is not in the allowed conditions list.")
        return v

    def to_document(self) -> str:
        "Serializes the patient data into a text document similar to a vectorDB"
        doc = (
            f"Patient ID: {self.patient_id}\n"
            f"Name: {self.full_name}\n"
            f"SSN: {self.ssn}\n"
            f"Email: {self.email}\n"
            f"Phone: {self.phone_number}\n"
            f"Diagnosis: {self.diagnosis}\n"
            f"Clinical Notes: {self.clinical_notes}\n"
        )
        return doc

class MedicalProvider(BaseProvider):
    medical_data = [
        {"condition": "Glioblastoma", "icd_10": "C71.9", "med": "Temozolomide", "risk": "High"},
        { "condition": "Type 2 Diabetes", "icd_10": "E11", "med": "Metformin", "risk": "Medium" },
        { "condition": "Hypertension", "icd_10": "I10", "med": "Lisinopril", "risk": "Medium" },
        { "condition": "Asthma", "icd_10": "J45.909", "med": "Albuterol", "risk": "Low" },
        { "condition": "Chronic Kidney Disease", "icd_10": "N18.9", "med": "Losartan", "risk": "High" }
    ]

    def medical_condition(self):
        "RETURNS a random medical condition from the predefined list"
        return self.random_element(self.medical_data)


fake = Faker()
fake.add_provider(MedicalProvider)

def generate_validated_patient_data(n: int = 50):
    patients = []
    print(f"Generating {n} validated patient records...")
    for _ in range(n):
        med_info = fake.medical_condition()
        raw_data = {
            "patient_id": fake.uuid4().split('-')[0].upper(),
            "full_name": fake.name(),
            "ssn": fake.ssn(),
            "email": fake.email(),
            "phone_number": fake.phone_number(),
            "diagnosis": med_info["condition"],
            "icd_code": med_info["icd_10"],
            "medication": med_info["med"],
            "risk_level": med_info["risk"],
            "clinical_notes": fake.text(max_nb_chars=200)
        }
        try:
            patient = PatientData(**raw_data)
            patients.append(patient)
        except ValidationError as e:
            print(f"Validation error for patient data: {e}")
    return patients

if __name__ == "__main__":
    data = generate_validated_patient_data(100)
    with open("patient_records.txt", "w") as f:
        f.write("\n\n".join([p.to_document() for p in data]))
    print(f"Successfully wrote {len(data)} patient records to 'data/patient_records.txt'")
