import pandas as pd


def clean_categorical_input(data):
    cleaned = data.copy()

    g = str(cleaned.get('gender', 'female')).strip().lower()
    cleaned['gender'] = g if g in ['male', 'female'] else 'female'

    s = str(cleaned.get('smoking_status', 'unknown')).strip().lower()
    if 'never' in s:
        s = 'never smoked'
    elif 'formerly' in s:
        s = 'formerly smoked'
    elif 'smokes' in s:
        s = 'smokes'
    else:
        s = 'unknown'

    cleaned['smoking_status'] = s

    cleaned['work_type'] = str(cleaned.get('work_type', 'Private')).strip()
    cleaned['ever_married'] = str(cleaned.get('ever_married', 'Yes')).strip().capitalize()
    cleaned['Residence_type'] = str(cleaned.get('Residence_type', 'Urban')).strip().capitalize()

    return cleaned


def safe_convert(val, default, dtype):
    if pd.isna(val) or val == "" or str(val).strip() == "":
        return default

    try:
        return dtype(val)
    except:
        return default