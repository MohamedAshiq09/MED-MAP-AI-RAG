def row_to_record(row):
    return {
        "week": int(row.get("week")),
        "month": str(row.get("month")),
        "service": str(row.get("service")),
        "available_beds": int(row.get("available_beds")),
        "patients_request": int(row.get("patients_request")),
        "patients_admitted": int(row.get("patients_admitted")),
        "patients_refused": int(row.get("patients_refused")),
        "patient_satisfaction": float(row.get("patient_satisfaction")),
        "staff_morale": float(row.get("staff_morale")),
        "event": str(row.get("event"))
    }