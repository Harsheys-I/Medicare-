"""
Automated Assert-Based Test Suite for MediCare+ (UE26CS151A Unit 4 Style)
Runs in an isolated temporary directory so pre-seeded demo data is untouched.
"""

import os
import tempfile

import medicare_plus as mp


def expect_value_error(func, *args, **kwargs):
    """Helper to verify that calling func raises ValueError."""
    try:
        func(*args, **kwargs)
    except ValueError:
        return
    raise AssertionError(f"Expected ValueError from {func.__name__}, but none was raised.")


def test_validations():
    """Test all input validation helpers and guardrails."""
    # Valid inputs
    assert mp.validate_id("p001", "P") == "P001"
    assert mp.validate_age("34") == 34
    assert mp.validate_gender("female") == "Female"
    assert mp.validate_contact("9845123401") == "9845123401"
    assert mp.validate_date("23-12-2026") == "23-12-2026"
    assert mp.validate_time("09:30") == "09:30"
    assert mp.validate_non_negative("0") == 0.0
    assert mp.validate_non_negative("450.5") == 450.5

    # Invalid inputs (mandatory guardrails)
    expect_value_error(mp.validate_date, "31-02-2026")
    expect_value_error(mp.validate_date, "2026-12-23")
    expect_value_error(mp.validate_time, "25:60")
    expect_value_error(mp.validate_time, "24:00")
    expect_value_error(mp.validate_age, 0)
    expect_value_error(mp.validate_age, 125)
    expect_value_error(mp.validate_age, "abc")
    expect_value_error(mp.validate_gender, "Unknown")
    expect_value_error(mp.validate_contact, "98451234")
    expect_value_error(mp.validate_contact, "98451234AB")
    expect_value_error(mp.validate_non_negative, -10, "Fee")
    expect_value_error(mp.validate_id, "X001", "P")
    print("[PASS] Validation guardrails")


def test_patient_crud_and_integrity():
    """Test patient registration, search, update, history, and deletion integrity."""
    patients = {}
    appointments = {}
    bills = {}

    p1 = mp.register_patient(
        patients, "P001", "Aarav Sharma", 34, "Male", "9845123401", "Indiranagar"
    )
    p2 = mp.register_patient(
        patients, "P002", "Meera Krishnan", 64, "Female", "9845123402", "Jayanagar"
    )
    assert len(patients) == 2
    assert p1.patient_id == "P001"

    # Duplicate patient ID rejected
    expect_value_error(
        mp.register_patient,
        patients,
        "P001",
        "Duplicate",
        30,
        "Male",
        "9845123499",
        "Test",
    )

    # Auto ID generation
    assert mp.generate_next_id("P", patients.keys()) == "P003"

    # Case-insensitive partial name and ID search
    assert len(mp.search_patients(patients, "meera")) == 1
    assert mp.search_patients(patients, "p001")[0].name == "Aarav Sharma"
    assert len(mp.search_patients(patients, "nonexistent")) == 0

    # Update patient
    updated = mp.update_patient(patients, "P001", age=35, address="Koramangala")
    assert updated.age == 35
    assert updated.address == "Koramangala"

    # Book a scheduled appointment for P001 -> deletion must be blocked
    mp.add_appointment(
        patients,
        appointments,
        "A001",
        "P001",
        "Dr. Ananya Rao",
        "Cardiology",
        "23-12-2026",
        "10:00",
    )
    expect_value_error(mp.delete_patient, patients, appointments, "P001")

    # Patient without scheduled appointments (P002) can be deleted cleanly
    removed = mp.delete_patient(patients, appointments, "P002")
    assert removed.patient_id == "P002"
    assert "P002" not in patients

    # Medical history
    mp.create_bill(
        patients, appointments, bills, "B001", "P001", "A001", "23-12-2026", 800, 500, 200, "Paid"
    )
    hist = mp.get_patient_medical_history(patients, appointments, bills, "P001")
    assert len(hist["appointments"]) == 1
    assert len(hist["bills"]) == 1
    assert hist["total_billed"] == 1500.0
    assert hist["total_paid"] == 1500.0
    assert hist["total_pending"] == 0.0
    print("[PASS] Patient CRUD, search, medical history & referential integrity")


def test_appointment_guardrails_and_daily_sort():
    """Test patient check, duplicate-slot prevention, cancelled rebooking, and sorting."""
    patients = {}
    appointments = {}
    mp.register_patient(patients, "P001", "Aarav", 34, "Male", "9845123401", "Bengaluru")
    mp.register_patient(patients, "P002", "Meera", 64, "Female", "9845123402", "Bengaluru")

    # Unregistered patient rejected
    expect_value_error(
        mp.add_appointment,
        patients,
        appointments,
        "A001",
        "P999",
        "Dr. Ananya Rao",
        "Cardiology",
        "23-12-2026",
        "10:30",
    )

    # Book valid slots out of time order
    mp.add_appointment(
        patients, appointments, "A001", "P001", "Dr. Ananya Rao", "Cardiology", "23-12-2026", "11:30"
    )
    mp.add_appointment(
        patients, appointments, "A002", "P002", "Dr. Priya Menon", "General Consultation", "23-12-2026", "09:00"
    )

    # Duplicate doctor + date + time blocked
    expect_value_error(
        mp.add_appointment,
        patients,
        appointments,
        "A003",
        "P002",
        "Dr. Ananya Rao",
        "Cardiology",
        "23-12-2026",
        "11:30",
    )

    # Duplicate slot blocked on reschedule too
    expect_value_error(
        mp.update_appointment,
        appointments,
        "A002",
        doctor_name="Dr. Ananya Rao",
        date_str="23-12-2026",
        time_str="11:30",
    )

    # Cancel A001 -> same doctor+date+time slot can now be rebooked!
    mp.update_appointment(appointments, "A001", status="Cancelled", diagnosis_notes="Cancelled by patient")
    rebooked = mp.add_appointment(
        patients, appointments, "A003", "P002", "Dr. Ananya Rao", "Cardiology", "23-12-2026", "11:30"
    )
    assert rebooked.appointment_id == "A003"

    # Daily appointments sorted chronologically by time
    daily = mp.get_daily_appointments(appointments, "23-12-2026")
    assert [a.time for a in daily] == ["09:00", "11:30", "11:30"]
    print("[PASS] Appointment guardrails, reschedule conflict check & daily sorting")


def test_billing_and_analytics():
    """Test billing calculations, negative charge guard, all 6 analytics, and empty safety."""
    # Empty dataset zero-division safety
    empty_avg = mp.get_average_billing({}, {})
    assert empty_avg["avg_per_bill"] == 0.0
    assert empty_avg["avg_per_billed_patient"] == 0.0
    assert empty_avg["avg_per_registered_patient"] == 0.0

    # Load pre-seeded dataset (read-only) to verify analytics on realistic records
    patients = mp.load_patients()
    appointments = mp.load_appointments()
    bills = mp.load_bills()

    assert len(patients) == 7
    assert len(appointments) == 12
    assert len(bills) == 10

    # Top doctor & top 3 doctors
    top_docs, max_cnt = mp.get_top_doctors(appointments)
    assert top_docs == ["Dr. Ananya Rao"] and max_cnt == 4
    top_3 = mp.get_top_3_doctors(appointments)
    assert len(top_3) == 3
    assert top_3[0] == ("Dr. Ananya Rao", 4)

    # Revenue summary
    rev = mp.get_revenue_summary(bills)
    assert rev["total_revenue"] == 20300.0
    assert rev["paid_revenue"] == 15250.0
    assert rev["pending_revenue"] == 5050.0
    assert rev["paid_bills"] == 7 and rev["pending_bills"] == 3

    # Most common category
    cats, cat_cnt = mp.get_most_common_category(appointments)
    assert cats == ["Cardiology"] and cat_cnt == 4

    # Average billing
    avg = mp.get_average_billing(patients, bills)
    assert avg["avg_per_bill"] == 2030.0
    assert avg["billed_patients_count"] == 6
    assert avg["avg_per_billed_patient"] == round(20300.0 / 6, 2)

    # Daily & monthly stats chronological order
    daily, monthly = mp.get_daily_and_monthly_stats(appointments)
    assert [m for m, _ in monthly] == ["11-2026", "12-2026"]
    assert monthly == [("11-2026", 4), ("12-2026", 8)]
    assert daily[0][0] == "14-11-2026" and daily[-1][0] == "24-12-2026"

    # Doctor-wise performance
    perf = mp.get_doctor_performance(appointments, bills)
    ananya = [r for r in perf if r["doctor"] == "Dr. Ananya Rao"][0]
    assert ananya["total"] == 4
    assert ananya["completed"] == 3
    assert ananya["scheduled"] == 1
    assert ananya["revenue"] == 9900.0

    # Negative charge & invalid patient on billing
    test_bills = dict(bills)
    expect_value_error(
        mp.create_bill, patients, appointments, test_bills, "B099", "P999", "", "23-12-2026", 500, 0, 0
    )
    expect_value_error(
        mp.create_bill, patients, appointments, test_bills, "B099", "P001", "", "23-12-2026", -50, 0, 0
    )
    # Update bill recalculates total
    mp.create_bill(
        patients, appointments, test_bills, "B099", "P001", "A009", "23-12-2026", 500, 200, 100, "Pending"
    )
    assert test_bills["B099"].total_amount == 800.0
    mp.update_bill(test_bills, "B099", medicine_charges=300, payment_status="Paid")
    assert test_bills["B099"].total_amount == 1000.0
    assert test_bills["B099"].payment_status == "Paid"
    print("[PASS] Billing calculations & all 6 hospital analytics functions")


def test_persistence_and_report_export():
    """Test CSV/JSON save & reload round-trip and hospital_report.txt export."""
    with tempfile.TemporaryDirectory() as tmpdir:
        p_file = os.path.join(tmpdir, "patients.csv")
        a_file = os.path.join(tmpdir, "appointments.json")
        b_file = os.path.join(tmpdir, "billing.csv")
        r_file = os.path.join(tmpdir, "hospital_report.txt")

        patients = {}
        appointments = {}
        bills = {}

        mp.register_patient(patients, "P001", "Test Patient", 40, "Other", "9999988888", "Bengaluru")
        mp.add_appointment(
            patients, appointments, "A001", "P001", "Dr. Rao", "Cardiology", "23-12-2026", "10:00",
            status="Completed", diagnosis_notes="Normal ECG"
        )
        mp.create_bill(
            patients, appointments, bills, "B001", "P001", "A001", "23-12-2026", 800, 400, 150, "Paid"
        )

        mp.save_patients(patients, p_file)
        mp.save_appointments(appointments, a_file)
        mp.save_bills(bills, b_file)

        # Reload fresh from disk
        p_loaded = mp.load_patients(p_file)
        a_loaded = mp.load_appointments(a_file)
        b_loaded = mp.load_bills(b_file)

        assert "P001" in p_loaded and p_loaded["P001"].age == 40
        assert "A001" in a_loaded and a_loaded["A001"].diagnosis_notes == "Normal ECG"
        assert "B001" in b_loaded and b_loaded["B001"].total_amount == 1350.0

        # Report generation and file export
        report = mp.generate_hospital_report(p_loaded, a_loaded, b_loaded)
        assert "MEDICARE+ HOSPITAL ACTIVITY & REVENUE REPORT" in report
        assert "1,350.00" in report
        mp.export_report_to_file(report, r_file)
        assert os.path.exists(r_file)
        with open(r_file, "r", encoding="utf-8") as f:
            content = f.read()
        assert "Dr. Rao" in content
    print("[PASS] CSV/JSON persistence round-trip & report export")


if __name__ == "__main__":
    test_validations()
    test_patient_crud_and_integrity()
    test_appointment_guardrails_and_daily_sort()
    test_billing_and_analytics()
    test_persistence_and_report_export()
    print("\nALL MEDICARE+ AUTOMATED TESTS PASSED SUCCESSFULLY!")
