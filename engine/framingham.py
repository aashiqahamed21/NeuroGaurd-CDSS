def calculate_framingham_risk(data):
    """
    Calculates 10-year stroke probability using Framingham-based scoring logic.
    """

    age = data['age']
    sex = data['gender']

    # Estimated SBP proxy
    sbp = 150 if data['hypertension'] == 1 else 120

    diabetes = 1 if data['avg_glucose_level'] > 140 else 0
    smoker = 1 if data['smoking_status'] == 'smokes' else 0
    cvd = data['heart_disease']

    if sex == 'male':
        points = 0

        if 55 <= age <= 56: points += 0
        elif 57 <= age <= 59: points += 1
        elif 60 <= age <= 62: points += 2
        elif 63 <= age <= 65: points += 3
        elif 66 <= age <= 68: points += 4
        elif 69 <= age <= 72: points += 5
        elif 73 <= age <= 75: points += 6
        elif 76 <= age <= 78: points += 7
        elif 79 <= age <= 81: points += 8
        elif 82 <= age <= 84: points += 9
        elif age >= 85: points += 10

        if sbp < 120: points += 0
        elif 120 <= sbp <= 129: points += 1
        elif 130 <= sbp <= 139: points += 2
        elif 140 <= sbp <= 159: points += 3
        elif 160 <= sbp <= 199: points += 4
        elif sbp >= 200: points += 5

        if diabetes: points += 2
        if smoker: points += 3
        if cvd: points += 4

        risk_map = {
            1:3, 2:3, 3:4, 4:4, 5:5, 6:5, 7:6, 8:7, 9:8, 10:10,
            11:11, 12:13, 13:15, 14:17, 15:20, 16:22, 17:26,
            18:29, 19:33, 20:37
        }

    else:
        points = 0

        if 55 <= age <= 56: points += 0
        elif 57 <= age <= 59: points += 1
        elif 60 <= age <= 62: points += 2
        elif 63 <= age <= 65: points += 3
        elif 66 <= age <= 68: points += 4
        elif 69 <= age <= 72: points += 5
        elif 73 <= age <= 75: points += 6
        elif 76 <= age <= 78: points += 7
        elif 79 <= age <= 81: points += 8
        elif 82 <= age <= 84: points += 9
        elif age >= 85: points += 10

        if sbp < 120: points += 0
        elif 120 <= sbp <= 129: points += 1
        elif 130 <= sbp <= 139: points += 2
        elif 140 <= sbp <= 149: points += 3
        elif 150 <= sbp <= 159: points += 4
        elif 160 <= sbp <= 199: points += 5
        elif sbp >= 200: points += 6

        if diabetes: points += 3
        if smoker: points += 3
        if cvd: points += 2

        risk_map = {
            1:1, 2:1, 3:2, 4:2, 5:2, 6:3, 7:4, 8:4, 9:5, 10:6,
            11:8, 12:9, 13:11, 14:13, 15:16, 16:19, 17:23,
            18:27, 19:32, 20:37
        }

    if points > 20:
        percent_risk = 0.40
    elif points < 1:
        percent_risk = 0.01
    else:
        percent_risk = risk_map.get(points, 1) / 100.0

    acute_score = min(percent_risk * 3.5, 0.99)
    is_high_risk = 1 if acute_score > 0.30 else 0

    return is_high_risk, acute_score