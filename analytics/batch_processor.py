def process_batch_dataframe(df, calculate_risk, get_triage, safe_convert):
    """
    Processes a batch dataframe using Framingham engine and triage logic.
    Returns updated dataframe with risk labels and priority codes.
    """

    labels = []
    priorities = []

    for _, row in df.iterrows():
        try:
            patient_input = {
                "gender": str(row.get('gender', 'female')).lower(),
                "age": safe_convert(row.get('age'), 50.0, float),
                "hypertension": safe_convert(row.get('hypertension'), 0, int),
                "heart_disease": safe_convert(row.get('heart_disease'), 0, int),
                "work_type": str(row.get('work_type', 'Private')),
                "ever_married": str(row.get('ever_married', 'Yes')),
                "Residence_type": str(row.get('Residence_type', 'Urban')),
                "avg_glucose_level": safe_convert(row.get('avg_glucose_level'), 100.0, float),
                "bmi": safe_convert(row.get('bmi'), 25.0, float),
                "smoking_status": str(row.get('smoking_status', 'unknown')).lower()
            }

            pred, prob = calculate_risk(patient_input)
            triage = get_triage(prob)

            labels.append("Elevated Risk" if pred == 1 else "Standard Risk")
            priorities.append(triage['code'])

        except Exception:
            labels.append("Error")
            priorities.append("GRAY")

    df['Protocol_Result'] = labels
    df['Priority_Code'] = priorities

    return df