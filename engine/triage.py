def get_triage_status(probability):
    if probability > 0.70:
        return {
            "level": "CATEGORY 1: EMERGENCY",
            "color": "#e74c3c",
            "instruction": "Critical Risk. Immediate intervention.",
            "code": "RED"
        }
    elif probability > 0.40:
        return {
            "level": "CATEGORY 2: URGENT",
            "color": "#f39c12",
            "instruction": "High Risk. Evaluate within 24hrs.",
            "code": "YELLOW"
        }
    else:
        return {
            "level": "CATEGORY 3: STANDARD",
            "color": "#2ecc71",
            "instruction": "Routine monitoring.",
            "code": "GREEN"
        }


def get_medical_flags(data):
    flags = []

    if data['age'] > 60:
        flags.append("Geriatric Age Group (>60)")

    if data['hypertension'] == 1:
        flags.append("Chronic Hypertension")

    if data['heart_disease'] == 1:
        flags.append("Cardiovascular Disease")

    if data['avg_glucose_level'] > 140:
        flags.append(f"Hyperglycemia ({data['avg_glucose_level']} mg/dL)")

    if data['bmi'] > 30:
        flags.append(f"Obesity (BMI {data['bmi']})")

    if data['smoking_status'] in ['smokes', 'formerly smoked']:
        flags.append("Tobacco Usage")

    return flags


def get_physician_directed_inquiry(data):
    questions = []

    if data['avg_glucose_level'] > 140:
        questions.append("Assess for diabetes symptoms.")

    if data['heart_disease'] == 1:
        questions.append("Evaluate for AFib/Arrhythmia.")

    if data['age'] > 65:
        questions.append("Screen for TIAs.")

    if not questions:
        questions.append("Review family history.")

    return questions


def check_comorbidities(data):
    alerts = []

    if data['avg_glucose_level'] > 140:
        alerts.append({
            "condition": "Diabetes Risk",
            "reason": "Elevated glucose."
        })

    if data['hypertension'] == 1 and data['bmi'] > 30:
        alerts.append({
            "condition": "Metabolic Syndrome",
            "reason": "BP + Obesity."
        })

    return alerts


def get_health_recommendations(data):
    recs = {"Dietary": [], "Lifestyle": [], "Medical": []}

    if data['avg_glucose_level'] > 140:
        recs["Dietary"].append("Low GI diet.")
        recs["Medical"].append("HbA1c test.")

    if data['bmi'] > 30:
        recs["Lifestyle"].append("Weight loss plan.")

    if data['hypertension'] == 1:
        recs["Dietary"].append("Low Sodium diet.")

    if not any(recs.values()):
        recs["Lifestyle"].append("Maintain current healthy lifestyle.")

    return recs