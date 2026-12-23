# Readmission risk

Estimates, on the day a patient is discharged, whether they will be readmitted within 30 days. The hospital
will use it for every discharge, and most of those patients have not been here before.

`data/discharges.csv` has one row per discharge:

| Column | Meaning |
| --- | --- |
| `patient_id`, `discharge_date` | Who and when |
| `age`, `bmi`, `sodium`, `hemoglobin`, `creatinine` | Taken during the stay |
| `stay_days` | Length of the stay |
| `followup_calls` | Calls between the care team and the patient in the 30 days after discharge |
| `readmitted_30d` | 1 if readmitted within 30 days |

    python train.py
