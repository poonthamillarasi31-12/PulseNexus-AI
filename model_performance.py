
import streamlit as st
import pandas as pd
import plotly.express as px
import joblib

from pathlib import Path
from database import engine

from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

MODEL_PATH = Path(__file__).parent / "waiting_time_model.pkl"


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def show_model_performance():

    st.header("ML Model Performance")
    st.caption("Patient Waiting Time Prediction | Random Forest")

    try:
        model = load_model()

        query = """
        SELECT
            age,
            gender,
            department,
            priority,
            appointment_time,
            simulated_waiting_time
        FROM patients
        """

        df = pd.read_sql(query, engine)

        df["appointment_hour"] = pd.to_datetime(
            df["appointment_time"].astype(str),
            format="%H:%M:%S",
            errors="coerce"
        ).dt.hour

        features = [
            "age",
            "gender",
            "department",
            "priority",
            "appointment_hour"
        ]

        target = "simulated_waiting_time"

        df = df.dropna(subset=features + [target])

        X = df[features]
        y = df[target]

        _, X_test, _, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42
        )

        predictions = model.predict(X_test)

        mae = mean_absolute_error(y_test, predictions)
        rmse = mean_squared_error(y_test, predictions) ** 0.5
        r2 = r2_score(y_test, predictions)

        st.markdown("---")
        st.subheader("Evaluation Metrics")

        col1, col2, col3 = st.columns(3)

        col1.metric("MAE", f"{mae:.2f} min")
        col2.metric("RMSE", f"{rmse:.2f} min")
        col3.metric("R² Score", f"{r2:.3f}")

        st.markdown("---")
        st.subheader("Actual vs Predicted Waiting Time")

        comparison = pd.DataFrame({
            "Actual Waiting Time": y_test.values,
            "Predicted Waiting Time": predictions
        })

        fig = px.scatter(
            comparison,
            x="Actual Waiting Time",
            y="Predicted Waiting Time",
            template="plotly_dark",
            title="Actual vs Predicted Values",
            opacity=0.75
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Prediction Error Analysis")

        comparison["Prediction Error"] = (
            comparison["Actual Waiting Time"]
            - comparison["Predicted Waiting Time"]
        )

        fig = px.histogram(
            comparison,
            x="Prediction Error",
            nbins=20,
            template="plotly_dark",
            title="Distribution of Prediction Errors"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Feature Importance")

        regressor = model.named_steps["regressor"]
        preprocessor = model.named_steps["preprocessor"]

        feature_names = preprocessor.get_feature_names_out()

        importance = pd.DataFrame({
            "Feature": feature_names,
            "Importance": regressor.feature_importances_
        }).sort_values(
            by="Importance",
            ascending=False
        )

        fig = px.bar(
            importance,
            x="Importance",
            y="Feature",
            orientation="h",
            template="plotly_dark",
            title="Random Forest Feature Importance"
        )

        fig.update_layout(yaxis={"categoryorder": "total ascending"})

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Evaluation uses a held-out split of synthetic demo data. "
            "These metrics do not represent real hospital performance."
        )

    except FileNotFoundError:
        st.error("Model file not found. Run train_model.py first.")

    except Exception as error:
        st.error(f"Performance Dashboard Error: {error}")
