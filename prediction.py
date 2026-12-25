
import streamlit as st
import pandas as pd
import joblib

from pathlib import Path
from sqlalchemy import text
from database import engine

MODEL_PATH = Path(__file__).parent / "waiting_time_model.pkl"


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def save_prediction(age, gender, department, priority, hour, prediction):

    query = text("""
        INSERT INTO prediction_history
        (
            patient_age,
            gender,
            department,
            priority,
            appointment_hour,
            predicted_waiting_time
        )
        VALUES (
            :age,
            :gender,
            :department,
            :priority,
            :hour,
            :prediction
        )
    """)

    with engine.begin() as connection:
        connection.execute(
            query,
            {
                "age": age,
                "gender": gender,
                "department": department,
                "priority": priority,
                "hour": hour,
                "prediction": float(prediction)
            }
        )


def show_prediction_page():

    st.header("Patient Waiting Time Prediction")

    st.caption(
        "AI-powered operational estimate using synthetic demo data."
    )

    try:

        model = load_model()

        col1, col2 = st.columns(2)

        with col1:

            age = st.number_input(
                "Patient Age",
                min_value=1,
                max_value=110,
                value=35
            )

            gender = st.selectbox(
                "Gender",
                ["Female", "Male"]
            )

            department = st.selectbox(
                "Department",
                [
                    "Cardiology",
                    "Neurology",
                    "Orthopedics",
                    "General Medicine",
                    "Dermatology"
                ]
            )

        with col2:

            priority = st.selectbox(
                "Appointment Priority",
                ["Normal", "High", "Urgent"]
            )

            appointment_hour = st.selectbox(
                "Appointment Hour",
                list(range(9, 17)),
                format_func=lambda hour: f"{hour:02d}:00"
            )

        if st.button("Predict Waiting Time", type="primary"):

            input_data = pd.DataFrame([{
                "age": age,
                "gender": gender,
                "department": department,
                "priority": priority,
                "appointment_hour": appointment_hour
            }])

            prediction = float(model.predict(input_data)[0])

            save_prediction(
                age,
                gender,
                department,
                priority,
                appointment_hour,
                prediction
            )

            st.markdown("---")
            st.subheader("Prediction Result")

            st.metric(
                label="Estimated Waiting Time",
                value=f"{prediction:.1f} minutes"
            )

            st.markdown("""
            <div style="
                background-color: #102F2B;
                border: 1px solid #0F766E;
                border-radius: 10px;
                padding: 14px 18px;
                margin-top: 15px;
                color: #F1F5F9;
            ">
                <span style="color:#5EEAD4; font-weight:600;">
                    ✓ Prediction Saved Successfully
                </span>
                <p style="margin:6px 0 0 0; color:#F1F5F9;">
                    Your waiting-time estimate has been saved
                    to the prediction history.
                </p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            st.subheader("Important Information")

            st.markdown("""
            <div style="
                background-color: #142536;
                border: 1px solid #0F766E;
                border-left: 4px solid #22D3EE;
                border-radius: 10px;
                padding: 18px;
                color: #F1F5F9;
            ">
                <h4 style="
                    color: #22D3EE;
                    margin-top: 0;
                ">
                    About This Prediction
                </h4>
                <p style="
                    color: #F1F5F9;
                    margin-bottom: 0;
                ">
                    This is an experimental estimate based on
                    synthetic training data. It is not an actual
                    hospital waiting time or a clinical decision.
                    Real-world use requires appropriate validation.
                </p>
            </div>
            """, unsafe_allow_html=True)

    except FileNotFoundError:

        st.error(
            "Trained model not found. Run train_model.py first."
        )

    except Exception as error:

        st.error(f"Prediction Error: {error}")
