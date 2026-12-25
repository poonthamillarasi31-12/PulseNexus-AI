
import streamlit as st
import pandas as pd

from database import engine

REQUIRED_COLUMNS = [
    "patient_name",
    "department",
    "appointment_date",
    "waiting_time_minutes",
    "age",
    "gender",
    "doctor_name",
    "appointment_time",
    "priority",
    "appointment_status",
    "simulated_waiting_time"
]


def show_patient_upload_page():

    # PAGE STYLING
    st.markdown("""
    <style>

    .upload-description {
        color: #CBD5E1;
        margin-top: -12px;
        margin-bottom: 12px;
        font-size: 15px;
    }

    .upload-info-card {
        background: linear-gradient(
            135deg,
            #142536,
            #102D3B
        );
        border: 1px solid #0F766E;
        border-left: 4px solid #22D3EE;
        border-radius: 12px;
        padding: 18px 20px;
        margin: 18px 0;
    }

    .upload-info-title {
        color: #22D3EE;
        font-size: 17px;
        font-weight: 600;
        margin-bottom: 6px;
    }

    .upload-info-text {
        color: #CBD5E1;
        font-size: 14px;
        margin-bottom: 0;
    }

    .upload-section {
        color: #22D3EE;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }

    [data-testid="stFileUploader"] {
        background-color: #142536;
        border: 1px solid #0F766E;
        border-radius: 12px;
        padding: 14px;
        margin-top: 8px;
    }

    [data-testid="stFileUploader"] label {
        color: #22D3EE !important;
        font-size: 16px !important;
        font-weight: 600 !important;
    }

    [data-testid="stFileUploader"] section {
        background-color: #0B1220;
        border-radius: 8px;
    }

    [data-testid="stFileUploader"] button {
        background-color: #0F766E !important;
        color: #FFFFFF !important;
        border-radius: 7px !important;
    }

    [data-testid="stFileUploader"] section button *,
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploaderDropzoneInstructions"] * {
        color: #F1F5F9 !important;
        opacity: 1 !important;
    }

    [data-testid="stMetric"] {
        background: #142536;
        border: 1px solid #0F766E;
        padding: 16px;
        border-radius: 10px;
    }

    [data-testid="stMetricLabel"] {
        color: #22D3EE !important;
    }

    [data-testid="stMetricValue"] {
        color: #F1F5F9 !important;
    }

    .stButton button {
        background-color: #0F766E;
        color: #FFFFFF;
        border-radius: 8px;
        font-weight: 600;
    }

    </style>
    """, unsafe_allow_html=True)

    # PAGE HEADER
    st.title("📤 Patient Records Management")

    st.markdown(
        '<p class="upload-description">'
        'Secure Hospital Records Integration & Data Management'
        '</p>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # INFORMATION PANEL
    st.markdown("""
    <div class="upload-info-card">
        <div class="upload-info-title">
            Hospital Data Integration
        </div>
        <p class="upload-info-text">
            Import structured patient records into the
            PulseNexus AI analytics platform. Review,
            validate and manage uploaded records through
            a streamlined data processing workflow.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "**Supported Formats:** CSV (.csv) and Excel (.xlsx)"
    )

    st.caption(
        "This demonstration environment uses fictional, "
        "synthetic patient records. Do not upload real patient data."
    )

    # STEP 01 - FILE UPLOAD
    st.markdown(
        '<div class="upload-section">'
        'STEP 01 · SELECT DATA FILE'
        '</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Upload Patient Records",
        type=["csv", "xlsx"],
        help="Select a CSV or Excel file containing the required patient columns."
    )

    # EMPTY UPLOAD STATE
    if uploaded_file is None:

        st.markdown("---")

        st.markdown("""
        <div class="upload-info-card">
            <div class="upload-info-title">
                Ready for Data Import
            </div>
            <p class="upload-info-text">
                No file selected. Select a patient records file
                above to initiate data processing and validation.
            </p>
        </div>
        """, unsafe_allow_html=True)

        return

    try:

        # READ FILE
        if uploaded_file.name.lower().endswith(".csv"):

            df = pd.read_csv(uploaded_file)

        else:

            df = pd.read_excel(uploaded_file)

        # EMPTY FILE CHECK
        if df.empty:

            st.warning(
                "The uploaded file does not contain any records."
            )

            return

        # FILE PREVIEW
        st.markdown("---")

        st.subheader("📋 Uploaded File Preview")

        st.caption(
            "Review the first 10 records before database integration."
        )

        st.dataframe(
            df.head(10),
            use_container_width=True,
            hide_index=True
        )

        # STEP 02 - VALIDATION
        st.markdown("---")

        st.markdown(
            '<div class="upload-section">'
            'STEP 02 · DATA VALIDATION'
            '</div>',
            unsafe_allow_html=True
        )

        missing_columns = [
            col for col in REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing_columns:

            st.error(
                "Required columns are missing: "
                + ", ".join(missing_columns)
            )

            return

        df = df[REQUIRED_COLUMNS].copy()

        # EMPTY VALUES CHECK
        if df.isnull().any().any():

            empty_columns = (
                df.columns[df.isnull().any()]
                .tolist()
            )

            st.error(
                "Empty values detected in: "
                + ", ".join(empty_columns)
            )

            return

        # DATE CONVERSION
        df["appointment_date"] = pd.to_datetime(
            df["appointment_date"],
            errors="coerce"
        ).dt.date

        # TIME CONVERSION
        df["appointment_time"] = pd.to_datetime(
            df["appointment_time"].astype(str),
            errors="coerce"
        ).dt.time

        # NUMERIC CONVERSION
        numeric_columns = [
            "waiting_time_minutes",
            "age",
            "simulated_waiting_time"
        ]

        for col in numeric_columns:

            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

        # INVALID VALUES CHECK
        if df.isnull().any().any():

            st.error(
                "Invalid date, time or numeric values detected. "
                "Please correct the uploaded file."
            )

            return

        # RANGE VALIDATION
        if (
            (df["age"] < 0).any()
            or (df["age"] > 120).any()
            or (df["waiting_time_minutes"] < 0).any()
            or (df["simulated_waiting_time"] < 0).any()
        ):

            st.error(
                "Age and waiting-time values are outside "
                "the accepted range."
            )

            return

        # VALIDATION SUCCESS
        st.success(
            f"Data validation completed successfully. "
            f"{len(df):,} records are ready for review."
        )

        # SUMMARY METRICS
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Records",
            f"{len(df):,}"
        )

        col2.metric(
            "Departments",
            df["department"].nunique()
        )

        col3.metric(
            "Average Waiting",
            f"{df['waiting_time_minutes'].mean():.1f} min"
        )

        # DEPARTMENT SUMMARY
        st.markdown("---")

        st.subheader("Department Summary")

        department_summary = (
            df.groupby("department")
            .size()
            .reset_index(name="Total Patients")
            .sort_values(
                "Total Patients",
                ascending=False
            )
        )

        st.dataframe(
            department_summary,
            use_container_width=True,
            hide_index=True
        )

        # STEP 03 - DATABASE INTEGRATION
        st.markdown("---")

        st.markdown(
            '<div class="upload-section">'
            'STEP 03 · DATABASE INTEGRATION'
            '</div>',
            unsafe_allow_html=True
        )

        st.subheader("Save Patient Records")

        st.caption(
            "Validated records will be appended to the "
            "existing PostgreSQL patient table."
        )

        st.warning(
            "This action adds new records to the database. "
            "Existing records will not be deleted. "
            "Avoid uploading duplicate files."
        )

        if st.button(
            "💾 Save Records to Database",
            use_container_width=True,
            type="primary"
        ):

            try:

                with st.spinner(
                    "Integrating patient records into database..."
                ):

                    df.to_sql(
                        name="patients",
                        con=engine,
                        if_exists="append",
                        index=False,
                        chunksize=500,
                        method="multi"
                    )

                st.success(
                    f"Successfully integrated {len(df):,} "
                    "patient records into the database!"
                )

                st.balloons()

            except Exception as e:

                st.error(
                    f"Database integration failed: {e}"
                )

    except Exception as e:

        st.error(
            f"Unable to process uploaded file: {e}"
        )
