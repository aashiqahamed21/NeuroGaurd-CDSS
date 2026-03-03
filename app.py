import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import joblib
import time

from engine.framingham import calculate_framingham_risk
from engine.triage import get_triage_status
from reporting.pdf_generator import generate_pdf_report

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(
    page_title="NeuroGuard | Professional CDSS",
    layout="wide",
    initial_sidebar_state="expanded",
    page_icon="🧠"
)

# ---------------- LOAD ML MODEL ---------------- #
ml_model = joblib.load("engine/logistic_model.pkl")

# ---------------- GAUGE FUNCTION ---------------- #
def create_gauge_chart(probability):
    value = probability * 100
    color = "#e74c3c" if value > 70 else "#f39c12" if value > 40 else "#2ecc71"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': "Integrated Stroke Risk Score (0-100)"},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': color}
        }
    ))
    fig.update_layout(height=280)
    return fig

# ---------------- SIDEBAR ---------------- #
with st.sidebar:
    st.title("🧠 NeuroGuard CDSS")
    st.caption("Hybrid Clinical Decision Support System")
    st.divider()

    app_mode = st.radio(
        "Navigation",
        ["Single Patient Analysis", "Batch Processing Dashboard"]
    )

    st.info("Uses Hybrid Model (ML + Clinical Scoring)")

# ======================================================
#                 SINGLE PATIENT MODE
# ======================================================
if app_mode == "Single Patient Analysis":

    st.title("Clinical Risk Console")

    patient_name = st.text_input("Full Patient Name")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Demographics & History")
        gender = st.selectbox("Gender", ["Male", "Female"]).lower()
        age = st.number_input("Age", 0, 120, 50)
        hypertension = st.radio("Hypertension History?", ["No", "Yes"], horizontal=True)
        heart_disease = st.radio("Heart Disease History?", ["No", "Yes"], horizontal=True)
        ever_married = st.selectbox("Ever Married", ["Yes", "No"])

    with col2:
        st.subheader("Vitals & Lifestyle")
        residence_type = st.selectbox("Residence Type", ["Urban", "Rural"])
        avg_glucose_level = st.number_input("Avg Glucose (mg/dL)", 50.0, 300.0, 100.0)
        bmi = st.number_input("BMI", 10.0, 60.0, 25.0)
        smoking = st.selectbox(
            "Smoking Status",
            ["never smoked", "formerly smoked", "smokes", "Unknown"]
        )

    input_data = {
        "gender": gender,
        "age": age,
        "hypertension": 1 if hypertension == "Yes" else 0,
        "heart_disease": 1 if heart_disease == "Yes" else 0,
        "ever_married": ever_married,
        "work_type": "Private",
        "Residence_type": residence_type,
        "avg_glucose_level": avg_glucose_level,
        "bmi": bmi,
        "smoking_status": smoking.lower()
    }

    if st.button("Generate Assessment", type="primary"):

        if not patient_name:
            st.warning("Please enter patient name.")
        else:
            # -------- ML Prediction -------- #
            input_df = pd.DataFrame([input_data])
            ml_prob = ml_model.predict_proba(input_df)[0][1]

            # -------- Framingham Prediction -------- #
            fram_pred, fram_prob = calculate_framingham_risk(input_data)

            # -------- Hybrid Integrated Score -------- #
            final_prob = (0.7 * ml_prob) + (0.3 * fram_prob)
            pred = 1 if final_prob >= 0.5 else 0
            prob = final_prob

            triage = get_triage_status(prob)

            st.divider()

            r1, r2 = st.columns([1, 1.2])

            with r1:
                st.plotly_chart(create_gauge_chart(prob), use_container_width=True)

            with r2:
                st.markdown(f"""
                <div style="background-color:{triage['color']};
                            padding:20px;
                            border-radius:10px;">
                    <h3 style="color:white;">{triage['level']}</h3>
                    <p style="color:white;">{triage['instruction']}</p>
                </div>
                """, unsafe_allow_html=True)

            # -------- PDF -------- #
            # ---------------- SMART RECOMMENDATIONS ---------------- #

                recommendations = {
                         "Dietary": [],
                         "Lifestyle": [],
                         "Medical": []
                }

            # Glucose
            if avg_glucose_level >= 140:
                recommendations["Medical"].append("Fasting glucose & HbA1c evaluation recommended.")
                recommendations["Dietary"].append("Reduce refined carbohydrates and sugary intake.")

            # BMI
            if bmi >= 25:
                recommendations["Lifestyle"].append("Structured weight reduction program advised.")
                recommendations["Dietary"].append("Adopt calorie-controlled balanced diet.")

            # Hypertension
            if hypertension == "Yes":
                recommendations["Medical"].append("Regular blood pressure monitoring required.")
                recommendations["Lifestyle"].append("Reduce sodium intake and increase aerobic exercise.")

            # Heart Disease
            if heart_disease == "Yes":
                recommendations["Medical"].append("Cardiology follow-up strongly recommended.")

            # Smoking
            if smoking.lower() in ["smokes", "formerly smoked"]:
                recommendations["Lifestyle"].append("Smoking cessation program recommended.")

            # High Risk Category
            if prob >= 0.7:
                recommendations["Medical"].append("Immediate specialist referral advised.")
            elif prob >= 0.5:
                recommendations["Medical"].append("Comprehensive cardiovascular assessment within 30 days.")
            elif prob >= 0.3:
                recommendations["Lifestyle"].append("Quarterly monitoring suggested.")

            # If still empty
            if not any(recommendations.values()):
                recommendations["Lifestyle"].append("Maintain current healthy lifestyle.")

            pdf_bytes = generate_pdf_report(
                patient_name,
                input_data,
                pred,
                prob,
                [],
                triage,
                [],
                recommendations
            )

            st.download_button(
                "📥 Download Lab Report",
                data=pdf_bytes,
                file_name=f"NeuroGuard_{patient_name}.pdf",
                mime="application/pdf"
            )

# ======================================================
#                 BATCH PROCESSING MODE
# ======================================================
elif app_mode == "Batch Processing Dashboard":

    st.title("📂 Population Health Dashboard")
    st.markdown("Upload bulk patient records for automated hybrid risk stratification.")

    uploaded_file = st.file_uploader("Upload Patient Cohort (CSV)", type="csv")

    if uploaded_file:

        df = pd.read_csv(uploaded_file)

        if st.button("Initialize Batch Triage", type="primary"):

            results = []
            probabilities = []

            progress_bar = st.progress(0)

            for i, row in df.iterrows():

                input_data = row.to_dict()
                input_df = pd.DataFrame([input_data])

                try:
                    ml_prob = ml_model.predict_proba(input_df)[0][1]
                    fram_pred, fram_prob = calculate_framingham_risk(input_data)

                    final_prob = (0.7 * ml_prob) + (0.3 * fram_prob)
                    pred = 1 if final_prob >= 0.5 else 0

                    results.append("Elevated Risk" if pred == 1 else "Standard Risk")
                    probabilities.append(final_prob)

                except:
                    results.append("Error")
                    probabilities.append(0)

                progress_bar.progress((i + 1) / len(df))

            df["Protocol_Result"] = results
            df["Risk_Probability"] = probabilities

            st.success("Batch Analysis Complete")
            st.divider()

            # ---------------- KPI METRICS ---------------- #
            total = len(df)
            high_risk = len(df[df["Protocol_Result"] == "Elevated Risk"])
            low_risk = total - high_risk

            k1, k2, k3 = st.columns(3)
            k1.metric("Total Screened", total)
            k2.metric("Elevated Risk Cases", high_risk)
            k3.metric("Standard Monitoring", low_risk)

            st.divider()

            # ---------------- PIE CHART ---------------- #
            st.subheader("Risk Distribution")
            fig_pie = px.pie(
                df,
                names="Protocol_Result",
                hole=0.4
            )
            st.plotly_chart(fig_pie, use_container_width=True)

            # ---------------- AGE GROUP ANALYSIS ---------------- #
            if "age" in df.columns:

                st.subheader("Age Group Risk Analysis")

                df["Age Group"] = pd.cut(
                    df["age"],
                    bins=[0, 30, 50, 70, 100],
                    labels=["0-30", "31-50", "51-70", "71+"]
                )

                chart_data = df.groupby(["Age Group", "Protocol_Result"]).size().reset_index(name="Count")

                fig_bar = px.bar(
                    chart_data,
                    x="Age Group",
                    y="Count",
                    color="Protocol_Result",
                    barmode="group"
                )

                st.plotly_chart(fig_bar, use_container_width=True)

            st.divider()

            st.subheader("Actionable Data Roster")
            st.dataframe(df, use_container_width=True)

            st.download_button(
                "📥 Export Triage Results",
                df.to_csv(index=False),
                "NeuroGuard_Batch_Results.csv",
                "text/csv"
            )