"""
MediCare+ — Hospital Patient & Appointment Management System
Course: UE26CS151A — Python for Computational Problem Solving (PES University)
Standard Library Only | Python IDLE & Terminal Compatible
"""

import csv
import json
import os
import re
from datetime import datetime


# =============================================================================
# 1. CONFIGURATION & CONSTANTS
# =============================================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PATIENTS_FILE = os.path.join(BASE_DIR, "patients.csv")
APPOINTMENTS_FILE = os.path.join(BASE_DIR, "appointments.json")
BILLING_FILE = os.path.join(BASE_DIR, "billing.csv")
REPORT_FILE = os.path.join(BASE_DIR, "hospital_report.txt")

PATIENT_FIELDS = ["patient_id", "name", "age", "gender", "contact", "address"]
BILLING_FIELDS = [
    "bill_id",
    "patient_id",
    "appointment_id",
    "date",
    "consultation_fee",
    "treatment_charges",
    "medicine_charges",
    "total_amount",
    "payment_status",
]

VALID_GENDERS = ("Male", "Female", "Other")
VALID_APPT_STATUSES = ("Scheduled", "Completed", "Cancelled")
VALID_PAYMENT_STATUSES = ("Paid", "Pending")
COMMON_CATEGORIES = (
    "General Consultation",
    "Cardiology",
    "Orthopedics",
    "Pediatrics",
    "Dermatology",
    "Diagnostics",
)


# =============================================================================
# 2. ENTITY CLASSES (Simple Unit-4 OOP)
# =============================================================================

class Patient:
    """Represents a registered hospital patient."""

    def __init__(self, patient_id, name, age, gender, contact, address):
        self.patient_id = patient_id.strip().upper()
        self.name = name.strip()
        self.age = int(age)
        self.gender = gender.strip().title()
        self.contact = str(contact).strip()
        self.address = address.strip()

    def to_dict(self):
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "contact": self.contact,
            "address": self.address,
        }


class Appointment:
    """Represents a doctor appointment linked to a registered patient."""

    def __init__(
        self,
        appointment_id,
        patient_id,
        doctor_name,
        category,
        date,
        time,
        status="Scheduled",
        diagnosis_notes="",
    ):
        self.appointment_id = appointment_id.strip().upper()
        self.patient_id = patient_id.strip().upper()
        self.doctor_name = doctor_name.strip()
        self.category = category.strip()
        self.date = date.strip()
        self.time = time.strip()
        self.status = status.strip().title()
        self.diagnosis_notes = diagnosis_notes.strip()

    def to_dict(self):
        return {
            "appointment_id": self.appointment_id,
            "patient_id": self.patient_id,
            "doctor_name": self.doctor_name,
            "category": self.category,
            "date": self.date,
            "time": self.time,
            "status": self.status,
            "diagnosis_notes": self.diagnosis_notes,
        }


class Bill:
    """Represents an itemized hospital bill for a patient."""

    def __init__(
        self,
        bill_id,
        patient_id,
        appointment_id,
        date,
        consultation_fee,
        treatment_charges,
        medicine_charges,
        payment_status="Pending",
        total_amount=None,
    ):
        self.bill_id = bill_id.strip().upper()
        self.patient_id = patient_id.strip().upper()
        self.appointment_id = appointment_id.strip().upper()
        self.date = date.strip()
        self.consultation_fee = round(float(consultation_fee), 2)
        self.treatment_charges = round(float(treatment_charges), 2)
        self.medicine_charges = round(float(medicine_charges), 2)
        self.payment_status = payment_status.strip().title()
        if total_amount is None:
            self.total_amount = self.calculate_total()
        else:
            self.total_amount = round(float(total_amount), 2)

    def calculate_total(self):
        """Calculate total bill amount from itemized charges."""
        return round(
            self.consultation_fee + self.treatment_charges + self.medicine_charges, 2
        )

    def to_dict(self):
        return {
            "bill_id": self.bill_id,
            "patient_id": self.patient_id,
            "appointment_id": self.appointment_id,
            "date": self.date,
            "consultation_fee": f"{self.consultation_fee:.2f}",
            "treatment_charges": f"{self.treatment_charges:.2f}",
            "medicine_charges": f"{self.medicine_charges:.2f}",
            "total_amount": f"{self.total_amount:.2f}",
            "payment_status": self.payment_status,
        }


# =============================================================================
# 3. VALIDATION & ID HELPERS
# =============================================================================

def validate_id(record_id, prefix):
    """Validate ID format such as P001, A001, or B001."""
    cleaned = record_id.strip().upper()
    pattern = rf"^{prefix}\d{{3,}}$"
    if not re.fullmatch(pattern, cleaned):
        raise ValueError(
            f"Invalid ID '{record_id}'. Expected format like {prefix}001."
        )
    return cleaned


def generate_next_id(prefix, existing_ids):
    """Generate the next sequential ID (e.g., P008) from existing IDs."""
    numbers = []
    for rec_id in existing_ids:
        match = re.fullmatch(rf"{prefix}(\d+)", rec_id.upper())
        if match:
            numbers.append(int(match.group(1)))
    next_num = max(numbers) + 1 if numbers else 1
    return f"{prefix}{next_num:03d}"


def validate_non_empty(value, field_name):
    """Ensure a required text field is not blank."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    return cleaned


def validate_age(age_value):
    """Validate that age is an integer between 1 and 120."""
    try:
        age = int(age_value)
    except (ValueError, TypeError):
        raise ValueError("Age must be a valid whole number.")
    if age < 1 or age > 120:
        raise ValueError("Age must be between 1 and 120.")
    return age


def validate_gender(gender_value):
    """Validate gender against Male, Female, or Other."""
    cleaned = gender_value.strip().title()
    if cleaned not in VALID_GENDERS:
        raise ValueError("Gender must be Male, Female, or Other.")
    return cleaned


def validate_contact(contact_value):
    """Validate a 10-digit phone number using regular expressions."""
    cleaned = str(contact_value).strip()
    if not re.fullmatch(r"\d{10}", cleaned):
        raise ValueError("Contact number must be exactly 10 digits.")
    return cleaned


def validate_date(date_str):
    """Validate real calendar date in DD-MM-YYYY format."""
    cleaned = date_str.strip()
    try:
        parsed = datetime.strptime(cleaned, "%d-%m-%Y")
    except ValueError:
        raise ValueError(
            f"Invalid date '{date_str}'. Use a real calendar date in DD-MM-YYYY format."
        )
    return parsed.strftime("%d-%m-%Y")


def validate_time(time_str):
    """Validate 24-hour time in HH:MM format."""
    cleaned = time_str.strip()
    try:
        parsed = datetime.strptime(cleaned, "%H:%M")
    except ValueError:
        raise ValueError(
            f"Invalid time '{time_str}'. Use 24-hour HH:MM format (00:00 to 23:59)."
        )
    return parsed.strftime("%H:%M")


def validate_non_negative(amount_value, field_name="Amount"):
    """Validate that a monetary amount is a non-negative number."""
    try:
        amount = float(amount_value)
    except (ValueError, TypeError):
        raise ValueError(f"{field_name} must be a valid number.")
    if amount < 0:
        raise ValueError(f"{field_name} cannot be negative.")
    return round(amount, 2)


def validate_appointment_status(status_value):
    """Validate appointment status."""
    cleaned = status_value.strip().title()
    if cleaned not in VALID_APPT_STATUSES:
        raise ValueError(
            "Appointment status must be Scheduled, Completed, or Cancelled."
        )
    return cleaned


def validate_payment_status(status_value):
    """Validate billing payment status."""
    cleaned = status_value.strip().title()
    if cleaned not in VALID_PAYMENT_STATUSES:
        raise ValueError("Payment status must be Paid or Pending.")
    return cleaned


def parse_date_key(date_str):
    """Return a datetime object for chronological date sorting."""
    return datetime.strptime(date_str, "%d-%m-%Y")


def parse_datetime_key(date_str, time_str):
    """Return a datetime object for chronological date+time sorting."""
    return datetime.strptime(f"{date_str} {time_str}", "%d-%m-%Y %H:%M")


# =============================================================================
# 4. DATA PERSISTENCE (CSV & JSON)
# =============================================================================

def load_patients(filepath=PATIENTS_FILE):
    """Load patients from CSV into a dictionary keyed by patient_id."""
    patients = {}
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if not row.get("patient_id"):
                    continue
                patient = Patient(
                    patient_id=row["patient_id"],
                    name=row["name"],
                    age=int(row["age"]),
                    gender=row["gender"],
                    contact=row["contact"],
                    address=row["address"],
                )
                patients[patient.patient_id] = patient
    except FileNotFoundError:
        pass
    except (ValueError, KeyError) as err:
        print(f"[Warning] Could not read some patient rows from {filepath}: {err}")
    return patients


def save_patients(patients, filepath=PATIENTS_FILE):
    """Save all patients dictionary to CSV."""
    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=PATIENT_FIELDS)
        writer.writeheader()
        for pid in sorted(patients.keys()):
            writer.writerow(patients[pid].to_dict())


def load_appointments(filepath=APPOINTMENTS_FILE):
    """Load appointments from JSON into a dictionary keyed by appointment_id."""
    appointments = {}
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
            for item in data:
                appt = Appointment(
                    appointment_id=item["appointment_id"],
                    patient_id=item["patient_id"],
                    doctor_name=item["doctor_name"],
                    category=item["category"],
                    date=item["date"],
                    time=item["time"],
                    status=item.get("status", "Scheduled"),
                    diagnosis_notes=item.get("diagnosis_notes", ""),
                )
                appointments[appt.appointment_id] = appt
    except FileNotFoundError:
        pass
    except (json.JSONDecodeError, KeyError, TypeError) as err:
        print(f"[Warning] Could not parse appointments file {filepath}: {err}")
    return appointments


def save_appointments(appointments, filepath=APPOINTMENTS_FILE):
    """Save all appointments dictionary to JSON."""
    records = [appointments[aid].to_dict() for aid in sorted(appointments.keys())]
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=2)


def load_bills(filepath=BILLING_FILE):
    """Load billing records from CSV into a dictionary keyed by bill_id."""
    bills = {}
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if not row.get("bill_id"):
                    continue
                bill = Bill(
                    bill_id=row["bill_id"],
                    patient_id=row["patient_id"],
                    appointment_id=row.get("appointment_id", ""),
                    date=row["date"],
                    consultation_fee=float(row["consultation_fee"]),
                    treatment_charges=float(row["treatment_charges"]),
                    medicine_charges=float(row["medicine_charges"]),
                    payment_status=row["payment_status"],
                    total_amount=float(row["total_amount"]),
                )
                bills[bill.bill_id] = bill
    except FileNotFoundError:
        pass
    except (ValueError, KeyError) as err:
        print(f"[Warning] Could not read some billing rows from {filepath}: {err}")
    return bills


def save_bills(bills, filepath=BILLING_FILE):
    """Save all billing records dictionary to CSV."""
    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=BILLING_FIELDS)
        writer.writeheader()
        for bid in sorted(bills.keys()):
            writer.writerow(bills[bid].to_dict())


# =============================================================================
# 5. CORE BUSINESS LOGIC — PATIENTS, APPOINTMENTS & BILLING
# =============================================================================

# --- Patient Management ---

def register_patient(patients, patient_id, name, age, gender, contact, address):
    """Validate and register a new patient."""
    pid = validate_id(patient_id, "P")
    if pid in patients:
        raise ValueError(f"Patient ID '{pid}' already exists.")
    patient = Patient(
        patient_id=pid,
        name=validate_non_empty(name, "Patient name"),
        age=validate_age(age),
        gender=validate_gender(gender),
        contact=validate_contact(contact),
        address=validate_non_empty(address, "Address"),
    )
    patients[pid] = patient
    return patient


def search_patients(patients, query):
    """Search patients by ID or case-insensitive partial name match."""
    q = query.strip().lower()
    if not q:
        return []
    matches = list(
        filter(
            lambda p: q in p.patient_id.lower() or q in p.name.lower(),
            patients.values(),
        )
    )
    return sorted(matches, key=lambda p: p.patient_id)


def update_patient(
    patients, patient_id, name=None, age=None, gender=None, contact=None, address=None
):
    """Update fields of an existing patient."""
    pid = patient_id.strip().upper()
    if pid not in patients:
        raise ValueError(f"Patient ID '{pid}' not found.")
    patient = patients[pid]

    new_name = validate_non_empty(name, "Patient name") if name is not None else patient.name
    new_age = validate_age(age) if age is not None else patient.age
    new_gender = validate_gender(gender) if gender is not None else patient.gender
    new_contact = validate_contact(contact) if contact is not None else patient.contact
    new_address = validate_non_empty(address, "Address") if address is not None else patient.address

    patient.name = new_name
    patient.age = new_age
    patient.gender = new_gender
    patient.contact = new_contact
    patient.address = new_address
    return patient


def delete_patient(patients, appointments, patient_id):
    """Delete a patient unless they have active (Scheduled) appointments."""
    pid = patient_id.strip().upper()
    if pid not in patients:
        raise ValueError(f"Patient ID '{pid}' not found.")

    active_appts = [
        appt.appointment_id
        for appt in appointments.values()
        if appt.patient_id == pid and appt.status == "Scheduled"
    ]
    if active_appts:
        ids_text = ", ".join(sorted(active_appts))
        raise ValueError(
            f"Cannot delete patient '{pid}': active Scheduled appointment(s) exist ({ids_text}). "
            "Cancel or complete them first."
        )

    return patients.pop(pid)


def get_patient_medical_history(patients, appointments, bills, patient_id):
    """Return a patient's chronological appointments, bills, and billing totals."""
    pid = patient_id.strip().upper()
    if pid not in patients:
        raise ValueError(f"Patient ID '{pid}' not found.")

    patient_appts = [a for a in appointments.values() if a.patient_id == pid]
    patient_appts.sort(key=lambda a: parse_datetime_key(a.date, a.time))

    patient_bills = [b for b in bills.values() if b.patient_id == pid]
    patient_bills.sort(key=lambda b: (parse_date_key(b.date), b.bill_id))

    total_billed = round(sum(b.total_amount for b in patient_bills), 2)
    total_paid = round(
        sum(b.total_amount for b in patient_bills if b.payment_status == "Paid"), 2
    )
    total_pending = round(
        sum(b.total_amount for b in patient_bills if b.payment_status == "Pending"), 2
    )

    return {
        "patient": patients[pid],
        "appointments": patient_appts,
        "bills": patient_bills,
        "total_billed": total_billed,
        "total_paid": total_paid,
        "total_pending": total_pending,
    }


# --- Appointment Management ---

def has_doctor_slot_conflict(
    appointments, doctor_name, date_str, time_str, exclude_appt_id=None
):
    """Check if the same doctor already has a non-cancelled appointment at date+time."""
    doc_lower = doctor_name.strip().lower()
    for appt in appointments.values():
        if exclude_appt_id and appt.appointment_id == exclude_appt_id:
            continue
        if appt.status == "Cancelled":
            continue
        if (
            appt.doctor_name.lower() == doc_lower
            and appt.date == date_str
            and appt.time == time_str
        ):
            return appt
    return None


def add_appointment(
    patients,
    appointments,
    appointment_id,
    patient_id,
    doctor_name,
    category,
    date_str,
    time_str,
    status="Scheduled",
    diagnosis_notes="",
):
    """Validate and add a new appointment with registration and slot-conflict checks."""
    aid = validate_id(appointment_id, "A")
    if aid in appointments:
        raise ValueError(f"Appointment ID '{aid}' already exists.")

    pid = patient_id.strip().upper()
    if pid not in patients:
        raise ValueError(
            f"Patient ID '{pid}' is not registered. Register the patient first."
        )

    doc = validate_non_empty(doctor_name, "Doctor name")
    cat = validate_non_empty(category, "Category")
    valid_date = validate_date(date_str)
    valid_time = validate_time(time_str)
    valid_status = validate_appointment_status(status)

    if valid_status != "Cancelled":
        conflict = has_doctor_slot_conflict(appointments, doc, valid_date, valid_time)
        if conflict:
            raise ValueError(
                f"Slot conflict: {doc} already has an appointment ({conflict.appointment_id}) "
                f"on {valid_date} at {valid_time}."
            )

    appt = Appointment(
        appointment_id=aid,
        patient_id=pid,
        doctor_name=doc,
        category=cat,
        date=valid_date,
        time=valid_time,
        status=valid_status,
        diagnosis_notes=diagnosis_notes,
    )
    appointments[aid] = appt
    return appt


def update_appointment(
    appointments,
    appointment_id,
    doctor_name=None,
    category=None,
    date_str=None,
    time_str=None,
    status=None,
    diagnosis_notes=None,
):
    """Update or cancel an existing appointment, enforcing duplicate-slot checks."""
    aid = appointment_id.strip().upper()
    if aid not in appointments:
        raise ValueError(f"Appointment ID '{aid}' not found.")
    appt = appointments[aid]

    new_doc = validate_non_empty(doctor_name, "Doctor name") if doctor_name is not None else appt.doctor_name
    new_cat = validate_non_empty(category, "Category") if category is not None else appt.category
    new_date = validate_date(date_str) if date_str is not None else appt.date
    new_time = validate_time(time_str) if time_str is not None else appt.time
    new_status = validate_appointment_status(status) if status is not None else appt.status
    new_notes = diagnosis_notes.strip() if diagnosis_notes is not None else appt.diagnosis_notes

    if new_status != "Cancelled":
        conflict = has_doctor_slot_conflict(
            appointments, new_doc, new_date, new_time, exclude_appt_id=aid
        )
        if conflict:
            raise ValueError(
                f"Slot conflict: {new_doc} already has an appointment ({conflict.appointment_id}) "
                f"on {new_date} at {new_time}."
            )

    appt.doctor_name = new_doc
    appt.category = new_cat
    appt.date = new_date
    appt.time = new_time
    appt.status = new_status
    appt.diagnosis_notes = new_notes
    return appt


def get_daily_appointments(appointments, date_str):
    """Return all appointments for a validated date, sorted chronologically by time."""
    valid_date = validate_date(date_str)
    daily = [a for a in appointments.values() if a.date == valid_date]
    daily.sort(key=lambda a: datetime.strptime(a.time, "%H:%M"))
    return daily


# --- Billing Management ---

def create_bill(
    patients,
    appointments,
    bills,
    bill_id,
    patient_id,
    appointment_id,
    date_str,
    consultation_fee,
    treatment_charges,
    medicine_charges,
    payment_status="Pending",
):
    """Validate and create an itemized bill linked to a patient (and optional appointment)."""
    bid = validate_id(bill_id, "B")
    if bid in bills:
        raise ValueError(f"Bill ID '{bid}' already exists.")

    pid = patient_id.strip().upper()
    if pid not in patients:
        raise ValueError(f"Patient ID '{pid}' is not registered.")

    aid = appointment_id.strip().upper() if appointment_id else ""
    if aid:
        if aid not in appointments:
            raise ValueError(f"Appointment ID '{aid}' does not exist.")
        if appointments[aid].patient_id != pid:
            raise ValueError(
                f"Appointment '{aid}' belongs to patient '{appointments[aid].patient_id}', not '{pid}'."
            )

    valid_date = validate_date(date_str)
    consult = validate_non_negative(consultation_fee, "Consultation fee")
    treatment = validate_non_negative(treatment_charges, "Treatment charges")
    medicine = validate_non_negative(medicine_charges, "Medicine charges")
    pay_status = validate_payment_status(payment_status)

    bill = Bill(
        bill_id=bid,
        patient_id=pid,
        appointment_id=aid,
        date=valid_date,
        consultation_fee=consult,
        treatment_charges=treatment,
        medicine_charges=medicine,
        payment_status=pay_status,
    )
    bills[bid] = bill
    return bill


def update_bill(
    bills,
    bill_id,
    consultation_fee=None,
    treatment_charges=None,
    medicine_charges=None,
    payment_status=None,
):
    """Update charges or payment status of an existing bill."""
    bid = bill_id.strip().upper()
    if bid not in bills:
        raise ValueError(f"Bill ID '{bid}' not found.")
    bill = bills[bid]

    new_consult = (
        validate_non_negative(consultation_fee, "Consultation fee")
        if consultation_fee is not None
        else bill.consultation_fee
    )
    new_treatment = (
        validate_non_negative(treatment_charges, "Treatment charges")
        if treatment_charges is not None
        else bill.treatment_charges
    )
    new_medicine = (
        validate_non_negative(medicine_charges, "Medicine charges")
        if medicine_charges is not None
        else bill.medicine_charges
    )
    new_status = (
        validate_payment_status(payment_status)
        if payment_status is not None
        else bill.payment_status
    )

    bill.consultation_fee = new_consult
    bill.treatment_charges = new_treatment
    bill.medicine_charges = new_medicine
    bill.payment_status = new_status
    bill.total_amount = bill.calculate_total()
    return bill


# =============================================================================
# 6. HOSPITAL ANALYTICS & REPORT ENGINE
# =============================================================================

def get_doctor_appointment_counts(appointments):
    """Return list of (doctor_name, count) sorted by count descending, then name."""
    counts = {}
    for appt in appointments.values():
        counts[appt.doctor_name] = counts.get(appt.doctor_name, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def get_top_doctors(appointments):
    """Return (top_doctors_list, max_count) for the doctor(s) with most appointments."""
    ranked = get_doctor_appointment_counts(appointments)
    if not ranked:
        return [], 0
    max_count = ranked[0][1]
    top_docs = [doc for doc, cnt in ranked if cnt == max_count]
    return top_docs, max_count


def get_top_3_doctors(appointments):
    """Return top 3 doctors as list of (doctor_name, count)."""
    return get_doctor_appointment_counts(appointments)[:3]


def get_revenue_summary(bills):
    """Calculate total, paid, and pending hospital revenue."""
    total = round(sum(map(lambda b: b.total_amount, bills.values())), 2)
    paid = round(
        sum(b.total_amount for b in bills.values() if b.payment_status == "Paid"), 2
    )
    pending = round(
        sum(b.total_amount for b in bills.values() if b.payment_status == "Pending"), 2
    )
    paid_count = sum(1 for b in bills.values() if b.payment_status == "Paid")
    pending_count = sum(1 for b in bills.values() if b.payment_status == "Pending")
    return {
        "total_revenue": total,
        "paid_revenue": paid,
        "pending_revenue": pending,
        "total_bills": len(bills),
        "paid_bills": paid_count,
        "pending_bills": pending_count,
    }


def get_most_common_category(appointments):
    """Return (categories_list, max_count) for the most frequent appointment category."""
    if not appointments:
        return [], 0
    counts = {}
    for appt in appointments.values():
        counts[appt.category] = counts.get(appt.category, 0) + 1
    max_count = max(counts.values())
    top_categories = sorted([cat for cat, cnt in counts.items() if cnt == max_count])
    return top_categories, max_count


def get_average_billing(patients, bills):
    """Calculate average billing per billed patient, per registered patient, and per bill."""
    total_revenue = sum(b.total_amount for b in bills.values())
    billed_patient_ids = {b.patient_id for b in bills.values()}

    avg_per_bill = round(total_revenue / len(bills), 2) if bills else 0.0
    avg_per_billed_patient = (
        round(total_revenue / len(billed_patient_ids), 2)
        if billed_patient_ids
        else 0.0
    )
    avg_per_registered_patient = (
        round(total_revenue / len(patients), 2) if patients else 0.0
    )

    return {
        "total_revenue": round(total_revenue, 2),
        "bill_count": len(bills),
        "billed_patients_count": len(billed_patient_ids),
        "registered_patients_count": len(patients),
        "avg_per_bill": avg_per_bill,
        "avg_per_billed_patient": avg_per_billed_patient,
        "avg_per_registered_patient": avg_per_registered_patient,
    }


def get_daily_and_monthly_stats(appointments):
    """Return chronologically sorted daily (DD-MM-YYYY) and monthly (MM-YYYY) counts."""
    daily_counts = {}
    monthly_counts = {}
    for appt in appointments.values():
        daily_counts[appt.date] = daily_counts.get(appt.date, 0) + 1
        month_key = appt.date[3:]  # MM-YYYY
        monthly_counts[month_key] = monthly_counts.get(month_key, 0) + 1

    sorted_daily = sorted(daily_counts.items(), key=lambda item: parse_date_key(item[0]))
    sorted_monthly = sorted(
        monthly_counts.items(),
        key=lambda item: datetime.strptime(item[0], "%m-%Y"),
    )
    return sorted_daily, sorted_monthly


def get_doctor_performance(appointments, bills):
    """Return doctor-wise summary: total, scheduled, completed, cancelled, revenue."""
    summary = {}
    for appt in appointments.values():
        doc = appt.doctor_name
        if doc not in summary:
            summary[doc] = {
                "doctor": doc,
                "total": 0,
                "scheduled": 0,
                "completed": 0,
                "cancelled": 0,
                "revenue": 0.0,
            }
        summary[doc]["total"] += 1
        if appt.status == "Scheduled":
            summary[doc]["scheduled"] += 1
        elif appt.status == "Completed":
            summary[doc]["completed"] += 1
        elif appt.status == "Cancelled":
            summary[doc]["cancelled"] += 1

    for bill in bills.values():
        if bill.appointment_id and bill.appointment_id in appointments:
            doc = appointments[bill.appointment_id].doctor_name
            if doc in summary:
                summary[doc]["revenue"] = round(
                    summary[doc]["revenue"] + bill.total_amount, 2
                )

    return sorted(
        summary.values(),
        key=lambda row: (-row["total"], -row["revenue"], row["doctor"]),
    )


def generate_hospital_report(patients, appointments, bills):
    """Build a formatted text Hospital Activity & Revenue Report."""
    total_appts = len(appointments)
    scheduled_cnt = sum(1 for a in appointments.values() if a.status == "Scheduled")
    completed_cnt = sum(1 for a in appointments.values() if a.status == "Completed")
    cancelled_cnt = sum(1 for a in appointments.values() if a.status == "Cancelled")

    top_3 = get_top_3_doctors(appointments)
    top_cats, top_cat_cnt = get_most_common_category(appointments)
    rev = get_revenue_summary(bills)
    avg = get_average_billing(patients, bills)
    doc_perf = get_doctor_performance(appointments, bills)

    lines = []
    lines.append("=" * 72)
    lines.append("        MEDICARE+ HOSPITAL ACTIVITY & REVENUE REPORT")
    lines.append("=" * 72)
    lines.append(f"Generated On              : {datetime.now().strftime('%d-%m-%Y %H:%M')}")
    lines.append(f"Total Registered Patients : {len(patients)}")
    lines.append(
        f"Total Appointments        : {total_appts} "
        f"(Scheduled: {scheduled_cnt}, Completed: {completed_cnt}, Cancelled: {cancelled_cnt})"
    )
    if top_cats:
        lines.append(
            f"Most Common Category      : {', '.join(top_cats)} ({top_cat_cnt} appointments)"
        )
    else:
        lines.append("Most Common Category      : N/A")

    lines.append("-" * 72)
    lines.append("REVENUE & BILLING SUMMARY")
    lines.append("-" * 72)
    lines.append(f"Total Bills               : {rev['total_bills']} (Paid: {rev['paid_bills']}, Pending: {rev['pending_bills']})")
    lines.append(f"Total Hospital Revenue    : Rs. {rev['total_revenue']:,.2f}")
    lines.append(f"  - Paid Revenue          : Rs. {rev['paid_revenue']:,.2f}")
    lines.append(f"  - Pending Revenue       : Rs. {rev['pending_revenue']:,.2f}")
    lines.append(f"Average Billing / Bill    : Rs. {avg['avg_per_bill']:,.2f}")
    lines.append(f"Average / Billed Patient  : Rs. {avg['avg_per_billed_patient']:,.2f}")

    lines.append("-" * 72)
    lines.append("TOP 3 DOCTORS BY APPOINTMENTS")
    lines.append("-" * 72)
    if top_3:
        for rank, (doc, cnt) in enumerate(top_3, start=1):
            lines.append(f"  {rank}. {doc:<28} {cnt} appointment(s)")
    else:
        lines.append("  No appointments recorded yet.")

    lines.append("-" * 72)
    lines.append("DOCTOR-WISE PERFORMANCE SUMMARY")
    lines.append("-" * 72)
    lines.append(
        f"{'Doctor':<22} {'Total':>6} {'Sched':>6} {'Comp':>6} {'Canc':>6} {'Revenue (Rs.)':>15}"
    )
    lines.append("-" * 72)
    for row in doc_perf:
        lines.append(
            f"{row['doctor']:<22} {row['total']:>6} {row['scheduled']:>6} "
            f"{row['completed']:>6} {row['cancelled']:>6} {row['revenue']:>15,.2f}"
        )
    lines.append("=" * 72)
    return "\n".join(lines)


def export_report_to_file(report_text, filepath=REPORT_FILE):
    """Write the generated hospital report to a plain text file."""
    with open(filepath, "w", encoding="utf-8") as file:
        file.write(report_text + "\n")
    return filepath


# =============================================================================
# 7. TABLE DISPLAY HELPERS (IDLE-Safe Plain Text)
# =============================================================================

def truncate_text(text, max_len):
    """Shorten long text cleanly to keep table columns aligned."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def display_patients_table(patient_list):
    """Print patients in a neatly aligned ASCII table."""
    if not patient_list:
        print("\nNo patient records found.")
        return
    print("\n" + "=" * 96)
    print(
        f"{'ID':<6} {'Name':<22} {'Age':>4} {'Gender':<8} {'Contact':<12} {'Address':<38}"
    )
    print("-" * 96)
    for p in patient_list:
        print(
            f"{p.patient_id:<6} {truncate_text(p.name, 22):<22} {p.age:>4} "
            f"{p.gender:<8} {p.contact:<12} {truncate_text(p.address, 38):<38}"
        )
    print("=" * 96)
    print(f"Total Patients Shown: {len(patient_list)}")


def display_appointments_table(appt_list, patients):
    """Print appointments in a neatly aligned ASCII table."""
    if not appt_list:
        print("\nNo appointment records found.")
        return
    print("\n" + "=" * 108)
    print(
        f"{'ID':<6} {'PID':<6} {'Patient':<18} {'Doctor':<18} {'Category':<20} "
        f"{'Date':<11} {'Time':<6} {'Status':<10}"
    )
    print("-" * 108)
    for a in appt_list:
        pname = patients[a.patient_id].name if a.patient_id in patients else "Unknown"
        print(
            f"{a.appointment_id:<6} {a.patient_id:<6} {truncate_text(pname, 18):<18} "
            f"{truncate_text(a.doctor_name, 18):<18} {truncate_text(a.category, 20):<20} "
            f"{a.date:<11} {a.time:<6} {a.status:<10}"
        )
    print("=" * 108)
    print(f"Total Appointments Shown: {len(appt_list)}")


def display_bills_table(bill_list, patients):
    """Print billing records in a neatly aligned ASCII table."""
    if not bill_list:
        print("\nNo billing records found.")
        return
    print("\n" + "=" * 108)
    print(
        f"{'Bill':<6} {'PID':<6} {'Patient':<18} {'Appt':<6} {'Date':<11} "
        f"{'Consult':>9} {'Treat':>9} {'Meds':>9} {'Total':>10} {'Status':<8}"
    )
    print("-" * 108)
    for b in bill_list:
        pname = patients[b.patient_id].name if b.patient_id in patients else "Unknown"
        appt_col = b.appointment_id if b.appointment_id else "-"
        print(
            f"{b.bill_id:<6} {b.patient_id:<6} {truncate_text(pname, 18):<18} "
            f"{appt_col:<6} {b.date:<11} {b.consultation_fee:>9.2f} "
            f"{b.treatment_charges:>9.2f} {b.medicine_charges:>9.2f} "
            f"{b.total_amount:>10.2f} {b.payment_status:<8}"
        )
    print("=" * 108)
    print(f"Total Bills Shown: {len(bill_list)}")


# =============================================================================
# 8. INTERACTIVE CLI MENUS
# =============================================================================

def prompt_with_default(label, default_val):
    """Prompt user and return default_val if input is left blank."""
    raw = input(f"{label} [{default_val}]: ").strip()
    return raw if raw else default_val


def patient_menu(patients, appointments, bills):
    """Sub-menu for Patient Management."""
    while True:
        print("\n--- PATIENT MANAGEMENT ---")
        print("1. Register New Patient")
        print("2. Display All Patients")
        print("3. Search Patients (by ID or Name)")
        print("4. Update Patient Information")
        print("5. Delete Patient Record")
        print("6. Display Patient Medical History")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            default_id = generate_next_id("P", patients.keys())
            try:
                pid = prompt_with_default("Patient ID", default_id)
                name = input("Full Name: ")
                age = input("Age (1-120): ")
                gender = input("Gender (Male/Female/Other): ")
                contact = input("Contact (10 digits): ")
                address = input("Address: ")
                p = register_patient(patients, pid, name, age, gender, contact, address)
                save_patients(patients)
                print(f"[Success] Registered patient {p.patient_id} ({p.name}) and saved.")
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "2":
            ordered = [patients[pid] for pid in sorted(patients.keys())]
            display_patients_table(ordered)

        elif choice == "3":
            query = input("Enter Patient ID or Name to search: ")
            results = search_patients(patients, query)
            display_patients_table(results)

        elif choice == "4":
            pid = input("Enter Patient ID to update (e.g., P001): ").strip().upper()
            if pid not in patients:
                print(f"[Error] Patient ID '{pid}' not found.")
                continue
            curr = patients[pid]
            print(f"Updating {curr.patient_id} ({curr.name}). Press Enter to keep current value.")
            try:
                name = input(f"Name [{curr.name}]: ").strip() or None
                age = input(f"Age [{curr.age}]: ").strip() or None
                gender = input(f"Gender [{curr.gender}]: ").strip() or None
                contact = input(f"Contact [{curr.contact}]: ").strip() or None
                address = input(f"Address [{curr.address}]: ").strip() or None
                updated = update_patient(patients, pid, name, age, gender, contact, address)
                save_patients(patients)
                print(f"[Success] Updated patient {updated.patient_id} and saved.")
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "5":
            pid = input("Enter Patient ID to delete (e.g., P005): ").strip().upper()
            try:
                removed = delete_patient(patients, appointments, pid)
                save_patients(patients)
                print(f"[Success] Deleted patient {removed.patient_id} ({removed.name}) and saved.")
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "6":
            pid = input("Enter Patient ID for medical history (e.g., P002): ").strip().upper()
            try:
                hist = get_patient_medical_history(patients, appointments, bills, pid)
                p = hist["patient"]
                print("\n" + "=" * 86)
                print(f"MEDICAL HISTORY — {p.patient_id}: {p.name} ({p.age} yrs, {p.gender})")
                print(f"Contact: {p.contact} | Address: {p.address}")
                print("=" * 86)
                print("\nAppointments (Chronological):")
                if hist["appointments"]:
                    for a in hist["appointments"]:
                        notes = a.diagnosis_notes if a.diagnosis_notes else "No notes recorded"
                        print(
                            f"  [{a.date} {a.time}] {a.appointment_id} | {a.doctor_name} "
                            f"({a.category}) | Status: {a.status}"
                        )
                        print(f"      Notes: {notes}")
                else:
                    print("  No appointments recorded.")

                print("\nBilling History:")
                if hist["bills"]:
                    for b in hist["bills"]:
                        appt_ref = b.appointment_id if b.appointment_id else "-"
                        print(
                            f"  [{b.date}] {b.bill_id} (Appt: {appt_ref}) | "
                            f"Total: Rs. {b.total_amount:,.2f} | Status: {b.payment_status}"
                        )
                else:
                    print("  No bills recorded.")
                print("-" * 86)
                print(
                    f"Total Billed: Rs. {hist['total_billed']:,.2f} | "
                    f"Paid: Rs. {hist['total_paid']:,.2f} | "
                    f"Pending: Rs. {hist['total_pending']:,.2f}"
                )
                print("=" * 86)
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "0":
            break
        else:
            print("[Error] Invalid choice. Please select 0-6.")


def appointment_menu(patients, appointments):
    """Sub-menu for Appointment Management."""
    while True:
        print("\n--- APPOINTMENT MANAGEMENT ---")
        print("1. Book New Appointment")
        print("2. Display All Appointments")
        print("3. Display Daily Appointments (by Date)")
        print("4. Update / Reschedule / Complete / Cancel Appointment")
        print("5. Top Doctor by Appointments")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            default_id = generate_next_id("A", appointments.keys())
            print("Common Categories:", ", ".join(COMMON_CATEGORIES))
            try:
                aid = prompt_with_default("Appointment ID", default_id)
                pid = input("Patient ID (e.g., P001): ")
                doctor = input("Doctor Name (e.g., Dr. Ananya Rao): ")
                category = input("Category: ")
                date_str = input("Date (DD-MM-YYYY): ")
                time_str = input("Time (HH:MM, 24-hr): ")
                notes = input("Diagnosis/Booking Notes (optional): ")
                appt = add_appointment(
                    patients,
                    appointments,
                    aid,
                    pid,
                    doctor,
                    category,
                    date_str,
                    time_str,
                    status="Scheduled",
                    diagnosis_notes=notes,
                )
                save_appointments(appointments)
                print(
                    f"[Success] Booked appointment {appt.appointment_id} for {appt.patient_id} "
                    f"with {appt.doctor_name} on {appt.date} at {appt.time}."
                )
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "2":
            ordered = sorted(
                appointments.values(),
                key=lambda a: parse_datetime_key(a.date, a.time),
            )
            display_appointments_table(ordered, patients)

        elif choice == "3":
            date_str = input("Enter Date (DD-MM-YYYY, e.g., 23-12-2026): ")
            try:
                daily = get_daily_appointments(appointments, date_str)
                print(f"\nAppointments on {validate_date(date_str)} (Sorted by Time):")
                display_appointments_table(daily, patients)
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "4":
            aid = input("Enter Appointment ID to update (e.g., A009): ").strip().upper()
            if aid not in appointments:
                print(f"[Error] Appointment ID '{aid}' not found.")
                continue
            curr = appointments[aid]
            print(
                f"Updating {curr.appointment_id} | Patient: {curr.patient_id} | "
                f"Doctor: {curr.doctor_name} | {curr.date} {curr.time} | Status: {curr.status}"
            )
            print("Press Enter to keep the current value.")
            try:
                doc = input(f"Doctor [{curr.doctor_name}]: ").strip() or None
                cat = input(f"Category [{curr.category}]: ").strip() or None
                date_str = input(f"Date DD-MM-YYYY [{curr.date}]: ").strip() or None
                time_str = input(f"Time HH:MM [{curr.time}]: ").strip() or None
                status = input(
                    f"Status (Scheduled/Completed/Cancelled) [{curr.status}]: "
                ).strip() or None
                notes_raw = input(
                    f"Diagnosis/Treatment Notes [{curr.diagnosis_notes or 'None'}]: "
                )
                notes = notes_raw if notes_raw.strip() else None

                updated = update_appointment(
                    appointments, aid, doc, cat, date_str, time_str, status, notes
                )
                save_appointments(appointments)
                print(
                    f"[Success] Updated appointment {updated.appointment_id} "
                    f"(Status: {updated.status}) and saved."
                )
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "5":
            top_docs, max_cnt = get_top_doctors(appointments)
            if not top_docs:
                print("\nNo appointments recorded yet.")
            else:
                print(
                    f"\nTop Doctor(s) by Appointments: {', '.join(top_docs)} "
                    f"({max_cnt} appointments)"
                )

        elif choice == "0":
            break
        else:
            print("[Error] Invalid choice. Please select 0-5.")


def billing_menu(patients, appointments, bills):
    """Sub-menu for Billing Management."""
    while True:
        print("\n--- BILLING MANAGEMENT ---")
        print("1. Create New Bill")
        print("2. Display All Bills")
        print("3. Update Bill (Payment Status / Charges)")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            default_id = generate_next_id("B", bills.keys())
            try:
                bid = prompt_with_default("Bill ID", default_id)
                pid = input("Patient ID (e.g., P001): ")
                aid = input("Linked Appointment ID (optional, press Enter to skip): ").strip()
                date_str = input("Billing Date (DD-MM-YYYY): ")
                consult = input("Consultation Fee (Rs.): ")
                treatment = input("Treatment Charges (Rs.): ")
                medicine = input("Medicine Charges (Rs.): ")
                status = prompt_with_default("Payment Status (Paid/Pending)", "Pending")

                bill = create_bill(
                    patients,
                    appointments,
                    bills,
                    bid,
                    pid,
                    aid,
                    date_str,
                    consult,
                    treatment,
                    medicine,
                    status,
                )
                save_bills(bills)
                print("\n--- ITEMIZED BILL RECEIPT ---")
                print(f"Bill ID            : {bill.bill_id}")
                print(f"Patient            : {bill.patient_id} ({patients[bill.patient_id].name})")
                print(f"Appointment ID     : {bill.appointment_id or '-'}")
                print(f"Consultation Fee   : Rs. {bill.consultation_fee:,.2f}")
                print(f"Treatment Charges  : Rs. {bill.treatment_charges:,.2f}")
                print(f"Medicine Charges   : Rs. {bill.medicine_charges:,.2f}")
                print(f"TOTAL AMOUNT       : Rs. {bill.total_amount:,.2f}")
                print(f"Payment Status     : {bill.payment_status}")
                print("[Success] Bill saved to billing.csv.")
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "2":
            ordered = [bills[bid] for bid in sorted(bills.keys())]
            display_bills_table(ordered, patients)

        elif choice == "3":
            bid = input("Enter Bill ID to update (e.g., B008): ").strip().upper()
            if bid not in bills:
                print(f"[Error] Bill ID '{bid}' not found.")
                continue
            curr = bills[bid]
            print(
                f"Updating {curr.bill_id} | Patient: {curr.patient_id} | "
                f"Total: Rs. {curr.total_amount:,.2f} | Status: {curr.payment_status}"
            )
            print("Press Enter to keep current value.")
            try:
                consult = input(f"Consultation Fee [{curr.consultation_fee:.2f}]: ").strip() or None
                treatment = input(f"Treatment Charges [{curr.treatment_charges:.2f}]: ").strip() or None
                medicine = input(f"Medicine Charges [{curr.medicine_charges:.2f}]: ").strip() or None
                status = input(f"Payment Status (Paid/Pending) [{curr.payment_status}]: ").strip() or None

                updated = update_bill(bills, bid, consult, treatment, medicine, status)
                save_bills(bills)
                print(
                    f"[Success] Updated bill {updated.bill_id} | "
                    f"New Total: Rs. {updated.total_amount:,.2f} | Status: {updated.payment_status}"
                )
            except ValueError as err:
                print(f"[Error] {err}")

        elif choice == "0":
            break
        else:
            print("[Error] Invalid choice. Please select 0-3.")


def analytics_menu(patients, appointments, bills):
    """Sub-menu for Hospital Analytics and Reporting."""
    while True:
        print("\n--- HOSPITAL ANALYTICS & REPORTS ---")
        print("1. Top 3 Doctors by Appointments")
        print("2. Total Hospital Revenue (Paid vs. Pending)")
        print("3. Most Common Appointment Category")
        print("4. Average Patient Billing")
        print("5. Daily & Monthly Appointment Statistics")
        print("6. Doctor-Wise Performance Summary")
        print("7. Generate Full Hospital Activity & Revenue Report")
        print("0. Back to Main Menu")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            top_3 = get_top_3_doctors(appointments)
            print("\nTop 3 Doctors by Appointments:")
            if not top_3:
                print("  No appointments recorded.")
            else:
                for rank, (doc, cnt) in enumerate(top_3, start=1):
                    print(f"  {rank}. {doc:<25} — {cnt} appointment(s)")

        elif choice == "2":
            rev = get_revenue_summary(bills)
            print("\n--- TOTAL HOSPITAL REVENUE ---")
            print(f"Total Revenue   : Rs. {rev['total_revenue']:,.2f} ({rev['total_bills']} bills)")
            print(f"Paid Revenue    : Rs. {rev['paid_revenue']:,.2f} ({rev['paid_bills']} bills)")
            print(f"Pending Revenue : Rs. {rev['pending_revenue']:,.2f} ({rev['pending_bills']} bills)")

        elif choice == "3":
            cats, cnt = get_most_common_category(appointments)
            if not cats:
                print("\nNo appointments recorded.")
            else:
                print(
                    f"\nMost Common Appointment Category: {', '.join(cats)} "
                    f"({cnt} appointments)"
                )

        elif choice == "4":
            avg = get_average_billing(patients, bills)
            print("\n--- AVERAGE PATIENT BILLING ---")
            print(f"Total Revenue                 : Rs. {avg['total_revenue']:,.2f}")
            print(f"Average per Bill ({avg['bill_count']} bills)    : Rs. {avg['avg_per_bill']:,.2f}")
            print(
                f"Average per Billed Patient ({avg['billed_patients_count']}) : "
                f"Rs. {avg['avg_per_billed_patient']:,.2f}"
            )
            print(
                f"Average per Registered Pat.({avg['registered_patients_count']}) : "
                f"Rs. {avg['avg_per_registered_patient']:,.2f}"
            )

        elif choice == "5":
            daily, monthly = get_daily_and_monthly_stats(appointments)
            print("\n--- DAILY APPOINTMENT STATISTICS ---")
            if not daily:
                print("  No appointments recorded.")
            else:
                for d_str, cnt in daily:
                    print(f"  {d_str} : {cnt} appointment(s)")
            print("\n--- MONTHLY APPOINTMENT STATISTICS ---")
            if not monthly:
                print("  No appointments recorded.")
            else:
                for m_str, cnt in monthly:
                    print(f"  {m_str}    : {cnt} appointment(s)")

        elif choice == "6":
            perf = get_doctor_performance(appointments, bills)
            print("\n" + "=" * 76)
            print(
                f"{'Doctor':<22} {'Total':>7} {'Sched':>7} {'Comp':>7} "
                f"{'Canc':>7} {'Revenue (Rs.)':>18}"
            )
            print("-" * 76)
            if not perf:
                print("No doctor data available.")
            else:
                for row in perf:
                    print(
                        f"{row['doctor']:<22} {row['total']:>7} {row['scheduled']:>7} "
                        f"{row['completed']:>7} {row['cancelled']:>7} {row['revenue']:>18,.2f}"
                    )
            print("=" * 76)

        elif choice == "7":
            report = generate_hospital_report(patients, appointments, bills)
            print("\n" + report)
            export_ans = input("\nExport this report to hospital_report.txt? (y/n): ").strip().lower()
            if export_ans == "y":
                path = export_report_to_file(report)
                print(f"[Success] Report exported to {path}")

        elif choice == "0":
            break
        else:
            print("[Error] Invalid choice. Please select 0-7.")


def main():
    """Main entry point for the MediCare+ CLI application."""
    patients = load_patients()
    appointments = load_appointments()
    bills = load_bills()

    print("=" * 64)
    print("  MEDICARE+ — HOSPITAL PATIENT & APPOINTMENT MANAGEMENT SYSTEM")
    print("=" * 64)
    print(
        f"Loaded {len(patients)} patients, {len(appointments)} appointments, "
        f"and {len(bills)} billing records."
    )

    while True:
        print("\n=== MAIN MENU ===")
        print("1. Patient Management")
        print("2. Appointment Management")
        print("3. Billing Management")
        print("4. Hospital Analytics & Reports")
        print("5. Save & Exit")

        choice = input("Enter choice (1-5): ").strip()

        if choice == "1":
            patient_menu(patients, appointments, bills)
        elif choice == "2":
            appointment_menu(patients, appointments)
        elif choice == "3":
            billing_menu(patients, appointments, bills)
        elif choice == "4":
            analytics_menu(patients, appointments, bills)
        elif choice == "5":
            save_patients(patients)
            save_appointments(appointments)
            save_bills(bills)
            print("\nAll records saved cleanly. Thank you for using MediCare+!")
            break
        else:
            print("[Error] Invalid choice. Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()
