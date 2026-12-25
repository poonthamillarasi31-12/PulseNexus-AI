import streamlit as st
import pandas as pd
import plotly.express as px

from database import get_patient_data, engine
from prediction import show_prediction_page
from model_performance import show_model_performance
from patient_upload import show_patient_upload_page


st.set_page_config(
    page_title="PulseNexus AI",
    page_icon="🏥",
    layout="wide"
)


# ==========================================
# MIDNIGHT TEAL THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0B1220;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #142536;
}

[data-testid="stHeader"] {
    background-color: #0B1220;
}

h1, h2, h3, h4, h5, h6 {
    color: #F1F5F9 !important;
}

p, label, span {
    color: #F1F5F9;
}

.stButton > button {
    background-color: #0F766E;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 18px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #22D3EE;
    color: #0B1220;
}

[data-testid="stMetric"] {
    background-color: #142536;
    border: 1px solid #0F766E;
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

[data-testid="stMetricValue"] {
    color: #22D3EE !important;
}

.stSelectbox div,
.stNumberInput input,
.stTextInput input,
.stDateInput input {
    background-color: #142536;
    color: #F1F5F9;
}

div[data-baseweb="select"] {
    background-color: #142536;
}

.stDataFrame {
    border: 1px solid #0F766E;
    border-radius: 10px;
}

hr {
    border-color: #0F766E;
}

/* Make text inside warning/info boxes readable */
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #0B1220 !important;
}

/* Make download buttons readable */
.stDownloadButton button {
    background-color: #0F766E;
    border: none;
}

.stDownloadButton button p {
    color: white !important;
}

.stDownloadButton button:hover {
    background-color: #22D3EE;
}

.stDownloadButton button:hover p {
    color: #0B1220 !important;
}

/* Make input boxes readable */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTimeInput input,
.stSelectbox [data-baseweb="select"] *,
.stMultiSelect [data-baseweb="select"] input {
    color: #F1F5F9 !important;
    -webkit-text-fill-color: #F1F5F9 !important;
}

[data-baseweb="input"],
[data-baseweb="base-input"],
.stNumberInput button {
    background-color: #142536 !important;
    color: #F1F5F9 !important;
}

.stSelectbox svg {
    fill: #F1F5F9;
}

/* Make dropdown lists readable */
[data-baseweb="popover"] ul,
[role="listbox"],
[role="option"] {
    background-color: #142536 !important;
}

[role="option"],
[role="option"] * {
    color: #F1F5F9 !important;
}

[role="option"]:hover {
    background-color: #0F766E !important;
}

/* Make form submit buttons readable */
.stFormSubmitButton button {
    background-color: #0F766E;
    border: none;
}

.stFormSubmitButton button p {
    color: white !important;
}

/* Selected value inside dropdown boxes */
.stSelectbox *,
.stSelectbox input {
    color: #F1F5F9 !important;
    -webkit-text-fill-color: #F1F5F9 !important;
}

/* No dark patch behind dropdown labels */
.stSelectbox label,
.stSelectbox label * {
    background-color: transparent !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# CHART DISPLAY FUNCTION
# ==========================================

def show_chart(fig, height=None):

    if height:
        fig.update_layout(height=height)

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#142536",
        plot_bgcolor="#142536",
        font=dict(
            family="Arial",
            size=13,
            color="#F1F5F9"
        ),
        title=dict(
            font=dict(
                size=18,
                color="#22D3EE"
            )
        ),
        legend=dict(
            font=dict(color="#F1F5F9"),
            title_font=dict(color="#F1F5F9")
        ),
        margin=dict(
            l=50,
            r=30,
            t=60,
            b=50
        )
    )

    fig.update_xaxes(
        tickfont=dict(color="#CBD5E1"),
        title_font=dict(color="#F1F5F9"),
        gridcolor="#263D50",
        zerolinecolor="#526779",
        showline=True,
        linecolor="#526779"
    )

    fig.update_yaxes(
        tickfont=dict(color="#CBD5E1"),
        title_font=dict(color="#F1F5F9"),
        gridcolor="#263D50",
        zerolinecolor="#526779",
        showline=True,
        linecolor="#526779"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown(
    """
    <div style="text-align:center; padding:15px;">
        <h1 style="color:#22D3EE;">🏥 PulseNexus AI</h1>
        <p style="color:#CBD5E1;">Hospital Intelligence Platform</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Patient Management",
        "Upload Patient Records",
        "Bed Management",
        "Doctor Management",
        "Analytics",
        "Smart Alerts",
        "Waiting Time Prediction",
        "ML Model Performance",
        "Prediction History"
    ]
)

st.sidebar.markdown("---")

st.sidebar.caption("PulseNexus AI | Midnight Teal")


# ==========================================
# DATABASE CONNECTION
# ==========================================

try:

    patients = get_patient_data()

    beds = pd.read_sql(
        "SELECT * FROM hospital_beds",
        engine
    )

    doctors = pd.read_sql(
        "SELECT * FROM doctors",
        engine
    )


    # ==========================================
    # 1. OVERVIEW
    # ==========================================

    if page == "Overview":

        st.title("🏥 PulseNexus AI")
        st.caption("Intelligent Hospital Operations Dashboard")

        st.markdown("---")

        st.subheader("Hospital Overview")

        total_patients = len(patients)

        if "waiting_time_minutes" in patients.columns:
            average_waiting = patients["waiting_time_minutes"].mean()
        else:
            average_waiting = 0

        if "available_beds" in beds.columns:
            available_beds = beds["available_beds"].sum()
        else:
            available_beds = 0

        if "total_beds" in beds.columns:
            total_beds = beds["total_beds"].sum()
        else:
            total_beds = 0

        total_doctors = len(doctors)

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Patients",
            f"{total_patients:,}"
        )

        c2.metric(
            "Average Waiting Time",
            f"{average_waiting:.1f} min"
        )

        c3.metric(
            "Available Beds",
            f"{available_beds:,}"
        )

        c4.metric(
            "Total Doctors",
            f"{total_doctors:,}"
        )

        st.markdown("---")

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Patient Department Distribution")

            if "department" in patients.columns:

                department_data = (
                    patients["department"]
                    .value_counts()
                    .reset_index()
                )

                department_data.columns = [
                    "Department",
                    "Patients"
                ]

                fig = px.pie(
                    department_data,
                    names="Department",
                    values="Patients",
                    hole=0.45,
                    title="Patients by Department"
                )

                show_chart(fig)

        with col2:

            st.subheader("Patient Priority Distribution")

            if "priority" in patients.columns:

                priority_data = (
                    patients["priority"]
                    .value_counts()
                    .reset_index()
                )

                priority_data.columns = [
                    "Priority",
                    "Patients"
                ]

                fig = px.bar(
                    priority_data,
                    x="Priority",
                    y="Patients",
                    color="Priority",
                    title="Patient Priority Overview"
                )

                show_chart(fig)

        st.markdown("---")

        st.subheader("Recent Patient Records")

        st.dataframe(
            patients.head(10),
            use_container_width=True
        )


    # ==========================================
    # 2. PATIENT MANAGEMENT
    # ==========================================

    elif page == "Patient Management":

        st.title("👥 Patient Management")

        st.caption(
            "View and manage hospital patient records."
        )

        st.markdown("---")

        col1, col2 = st.columns(2)

        with col1:

            search_patient = st.text_input(
                "Search Patient ID"
            )

        with col2:

            if "department" in patients.columns:

                department_filter = st.selectbox(
                    "Filter Department",
                    ["All"] + sorted(
                        patients["department"]
                        .dropna()
                        .astype(str)
                        .unique()
                        .tolist()
                    )
                )

            else:

                department_filter = "All"

        filtered_patients = patients.copy()

        if search_patient:

            if "patient_id" in filtered_patients.columns:

                filtered_patients = filtered_patients[
                    filtered_patients["patient_id"]
                    .astype(str)
                    .str.contains(
                        search_patient,
                        case=False,
                        na=False
                    )
                ]

        if department_filter != "All":

            filtered_patients = filtered_patients[
                filtered_patients["department"]
                == department_filter
            ]

        st.markdown("---")

        c1, c2 = st.columns(2)

        c1.metric(
            "Total Records",
            f"{len(filtered_patients):,}"
        )

        c2.metric(
            "Departments",
            filtered_patients["department"].nunique()
            if "department" in filtered_patients.columns
            else 0
        )

        st.subheader("Patient Records")

        st.dataframe(
            filtered_patients,
            use_container_width=True,
            height=450
        )


    # ==========================================
    # 3. UPLOAD PATIENT RECORDS
    # ==========================================

    elif page == "Upload Patient Records":

        show_patient_upload_page()


    # ==========================================
    # 4. BED MANAGEMENT
    # ==========================================

    elif page == "Bed Management":

        st.title("🛏️ Bed Management")

        st.caption(
            "Monitor hospital bed availability and occupancy."
        )

        st.markdown("---")

        if not beds.empty:

            total_beds = beds["total_beds"].sum()

            available_beds = beds["available_beds"].sum()

            occupied_beds = total_beds - available_beds

            occupancy_rate = (
                (occupied_beds / total_beds) * 100
                if total_beds > 0
                else 0
            )

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Total Beds",
                f"{total_beds:,.0f}"
            )

            c2.metric(
                "Available Beds",
                f"{available_beds:,.0f}"
            )

            c3.metric(
                "Occupied Beds",
                f"{occupied_beds:,.0f}"
            )

            c4.metric(
                "Occupancy Rate",
                f"{occupancy_rate:.1f}%"
            )

            st.markdown("---")

            st.subheader("Department Bed Availability")

            fig = px.bar(
                beds,
                x="department",
                y="available_beds",
                color="department",
                title="Available Beds by Department"
            )

            show_chart(fig)

            st.markdown("---")

            st.subheader("Bed Records")

            st.dataframe(
                beds,
                use_container_width=True
            )

        else:

            st.info("No bed records available.")


    # ==========================================
    # 5. DOCTOR MANAGEMENT
    # ==========================================

    elif page == "Doctor Management":

        st.title("👨‍⚕️ Doctor Management")

        st.caption(
            "Monitor doctor availability and workload."
        )

        st.markdown("---")

        if not doctors.empty:

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total Doctors",
                len(doctors)
            )

            if "availability_status" in doctors.columns:

                available_doctors = doctors[
                    doctors["availability_status"]
                    .astype(str)
                    .str.lower()
                    == "available"
                ]

                c2.metric(
                    "Available Doctors",
                    len(available_doctors)
                )

            else:

                c2.metric(
                    "Available Doctors",
                    "N/A"
                )

            if "patients_assigned" in doctors.columns:

                average_workload = doctors[
                    "patients_assigned"
                ].mean()

                c3.metric(
                    "Average Workload",
                    f"{average_workload:.1f}"
                )

            else:

                c3.metric(
                    "Average Workload",
                    "N/A"
                )

            st.markdown("---")

            if "department" in doctors.columns:

                st.subheader("Doctor Department Distribution")

                department_count = (
                    doctors["department"]
                    .value_counts()
                    .reset_index()
                )

                department_count.columns = [
                    "Department",
                    "Doctors"
                ]

                fig = px.bar(
                    department_count,
                    x="Department",
                    y="Doctors",
                    color="Department"
                )

                show_chart(fig)

            st.markdown("---")

            st.subheader("Doctor Records")

            st.dataframe(
                doctors,
                use_container_width=True
            )

        else:

            st.info("No doctor records available.")


    # ==========================================
    # 6. ANALYTICS
    # ==========================================

    elif page == "Analytics":

        st.title("📊 Hospital Analytics")

        st.caption(
            "Explore hospital operations through data analytics."
        )

        st.markdown("---")

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Department-wise Patient Analysis")

            if "department" in patients.columns:

                department_data = (
                    patients["department"]
                    .value_counts()
                    .reset_index()
                )

                department_data.columns = [
                    "Department",
                    "Patients"
                ]

                fig = px.bar(
                    department_data,
                    x="Department",
                    y="Patients",
                    color="Department",
                    title="Patient Distribution"
                )

                show_chart(fig)

        with col2:

            st.subheader("Waiting Time Analysis")

            if "waiting_time_minutes" in patients.columns:

                fig = px.histogram(
                    patients,
                    x="waiting_time_minutes",
                    nbins=30,
                    title="Waiting Time Distribution"
                )

                show_chart(fig)

        st.markdown("---")

        col3, col4 = st.columns(2)

        with col3:

            st.subheader("Priority Analysis")

            if "priority" in patients.columns:

                priority_data = (
                    patients["priority"]
                    .value_counts()
                    .reset_index()
                )

                priority_data.columns = [
                    "Priority",
                    "Count"
                ]

                fig = px.pie(
                    priority_data,
                    names="Priority",
                    values="Count",
                    hole=0.4
                )

                show_chart(fig)

        with col4:

            st.subheader("Age Distribution")

            if "age" in patients.columns:

                fig = px.histogram(
                    patients,
                    x="age",
                    nbins=25,
                    title="Patient Age Distribution"
                )

                show_chart(fig)

        st.markdown("---")

        st.subheader("Analytics Dataset")

        st.dataframe(
            patients.describe(include="all"),
            use_container_width=True
        )


    # ==========================================
    # 7. SMART ALERTS
    # ==========================================

    elif page == "Smart Alerts":

        st.title("🚨 Smart Hospital Alerts")

        st.caption(
            "Monitor important hospital operational indicators."
        )

        st.markdown("---")

        WAITING_THRESHOLD = 45

        BED_AVAILABILITY_THRESHOLD = 20

        # ======================================
        # PATIENT WAITING ALERTS
        # ======================================

        if "waiting_time_minutes" in patients.columns:

            waiting_alerts = patients[
                patients["waiting_time_minutes"]
                >= WAITING_THRESHOLD
            ].copy()

        else:

            waiting_alerts = pd.DataFrame()

        # ======================================
        # BED AVAILABILITY ALERTS
        # ======================================

        if (
            not beds.empty
            and "available_beds" in beds.columns
            and "total_beds" in beds.columns
        ):

            bed_alerts = beds.copy()

            bed_alerts["availability_percentage"] = (
                bed_alerts["available_beds"]
                / bed_alerts["total_beds"].replace(0, pd.NA)
            ) * 100

            low_bed_alerts = bed_alerts[
                bed_alerts["availability_percentage"]
                <= BED_AVAILABILITY_THRESHOLD
            ].copy()

        else:

            low_bed_alerts = pd.DataFrame()

        # ======================================
        # DOCTOR WORKLOAD ALERTS
        # ======================================

        if (
            not doctors.empty
            and "patients_assigned" in doctors.columns
        ):

            workload_threshold = doctors[
                "patients_assigned"
            ].quantile(0.90)

            doctor_alerts = doctors[
                doctors["patients_assigned"]
                >= workload_threshold
            ].copy()

        else:

            doctor_alerts = pd.DataFrame()

        # ======================================
        # HIGH PRIORITY ALERTS
        # ======================================

        if "priority" in patients.columns:

            priority_alerts = patients[
                patients["priority"]
                .astype(str)
                .str.lower()
                .isin(["emergency", "high"])
            ].copy()

        else:

            priority_alerts = pd.DataFrame()

        # ======================================
        # ALERT METRICS
        # ======================================

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Long Waiting Records",
            f"{len(waiting_alerts):,}"
        )

        c2.metric(
            "Low Availability Departments",
            len(low_bed_alerts)
        )

        c3.metric(
            "High Workload Doctors",
            len(doctor_alerts)
        )

        c4.metric(
            "High Priority Records",
            f"{len(priority_alerts):,}"
        )

        st.markdown("---")

        # ======================================
        # OPERATIONAL ALERT SUMMARY
        # ======================================

        st.subheader("Operational Alert Summary")

        total_alerts = (
            len(waiting_alerts)
            + len(low_bed_alerts)
            + len(doctor_alerts)
            + len(priority_alerts)
        )

        st.markdown("### Alert Status")

        if total_alerts == 0:

            st.write("No operational alerts detected.")

            st.caption(
                "All monitored operational indicators are currently "
                "within the configured thresholds."
            )

        else:

            st.write(
                f"**{total_alerts:,} alert indicators identified.** "
                "Review the detailed alert sections below."
            )

            st.caption(
                "Note: The same patient or department may appear in "
                "more than one alert category. This total represents "
                "alert indicators, not unique patients."
            )

        st.markdown("---")

        # ======================================
        # PATIENT WAITING TIME ALERTS
        # ======================================

        st.subheader("⏱️ Patient Waiting Time Alerts")

        st.caption(
            f"Records with waiting time of "
            f"{WAITING_THRESHOLD} minutes or more."
        )

        if waiting_alerts.empty:

            st.write("No long waiting time records detected.")

        else:

            st.warning(
                f"{len(waiting_alerts):,} records have waiting times "
                f"of {WAITING_THRESHOLD} minutes or more."
            )

            st.dataframe(
                waiting_alerts,
                use_container_width=True
            )

        st.markdown("---")

        # ======================================
        # BED AVAILABILITY ALERTS
        # ======================================

        st.subheader("🛏️ Bed Availability Alerts")

        st.caption(
            "Departments with bed availability at or below "
            f"{BED_AVAILABILITY_THRESHOLD}%."
        )

        if low_bed_alerts.empty:

            st.write("No low bed availability alerts detected.")

        else:

            st.warning(
                f"{len(low_bed_alerts)} departments have low "
                "bed availability."
            )

            st.dataframe(
                low_bed_alerts,
                use_container_width=True
            )

        st.markdown("---")

        # ======================================
        # DOCTOR WORKLOAD ALERTS
        # ======================================

        st.subheader("👨‍⚕️ Doctor Workload Alerts")

        st.caption(
            "Doctors whose assigned patient count is at or above "
            "the 90th percentile workload threshold."
        )

        if doctor_alerts.empty:

            st.write("No high workload doctor records detected.")

        else:

            st.dataframe(
                doctor_alerts,
                use_container_width=True
            )

        st.markdown("---")

        # ======================================
        # HIGH PRIORITY PATIENT RECORDS
        # ======================================

        st.subheader("🚑 High Priority Patient Records")

        st.caption(
            "Patients marked with Emergency or High priority."
        )

        if priority_alerts.empty:

            st.write("No high priority patient records detected.")

        else:

            st.warning(
                f"{len(priority_alerts):,} high priority records found."
            )

            st.dataframe(
                priority_alerts,
                use_container_width=True
            )

        st.markdown("---")

        # ======================================
        # EXPORT ALERT RECORDS
        # ======================================

        st.subheader("📥 Export Alert Records")

        export_col1, export_col2 = st.columns(2)

        with export_col1:

            if not waiting_alerts.empty:

                waiting_csv = waiting_alerts.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Waiting Alerts",
                    data=waiting_csv,
                    file_name="waiting_time_alerts.csv",
                    mime="text/csv"
                )

            else:

                st.caption(
                    "No waiting alerts available for export."
                )

        with export_col2:

            if not priority_alerts.empty:

                priority_csv = priority_alerts.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Priority Alerts",
                    data=priority_csv,
                    file_name="priority_alerts.csv",
                    mime="text/csv"
                )

            else:

                st.caption(
                    "No priority alerts available for export."
                )

        st.markdown("---")

        st.caption(
            "PulseNexus AI operational alerts are experimental indicators "
            "based on the available synthetic dataset. They are not "
            "clinical decisions or real-time emergency monitoring."
        )


    # ==========================================
    # 8. WAITING TIME PREDICTION
    # ==========================================

    elif page == "Waiting Time Prediction":

        show_prediction_page()


    # ==========================================
    # 9. ML MODEL PERFORMANCE
    # ==========================================

    elif page == "ML Model Performance":

        show_model_performance()


    # ==========================================
    # 10. PREDICTION HISTORY
    # ==========================================

    elif page == "Prediction History":

        st.title("📈 Prediction History")

        st.caption(
            "Review previously generated waiting time predictions."
        )

        st.markdown("---")

        history_query = """
            SELECT *
            FROM prediction_history
            ORDER BY created_at DESC
        """

        history = pd.read_sql(
            history_query,
            engine
        )

        if not history.empty:

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Total Predictions",
                len(history)
            )

            if "predicted_waiting_time" in history.columns:

                average_prediction = history[
                    "predicted_waiting_time"
                ].mean()

                c2.metric(
                    "Average Predicted Waiting Time",
                    f"{average_prediction:.1f} min"
                )

                maximum_prediction = history[
                    "predicted_waiting_time"
                ].max()

                c3.metric(
                    "Maximum Predicted Waiting Time",
                    f"{maximum_prediction:.1f} min"
                )

            st.markdown("---")

            st.subheader("Prediction Records")

            st.dataframe(
                history,
                use_container_width=True
            )

            st.markdown("---")

            if "predicted_waiting_time" in history.columns:

                st.subheader("Prediction Waiting Time Distribution")

                fig = px.histogram(
                    history,
                    x="predicted_waiting_time",
                    nbins=25,
                    title="Predicted Waiting Time Distribution"
                )

                show_chart(fig)

            st.markdown("---")

            history_csv = history.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Prediction History",
                data=history_csv,
                file_name="prediction_history.csv",
                mime="text/csv"
            )

        else:

            st.write("No prediction history available yet.")

            st.caption(
                "Generate a waiting time prediction to create "
                "your first prediction history record."
            )


except Exception as error:

    st.error(
        f"Application Error: {error}"
    )