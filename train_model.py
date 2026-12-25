
import pandas as pd
import joblib

from database import engine

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

# 1. Load synthetic patient data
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

print("Synthetic patient dataset loaded!")
print("Total records:", len(df))

# 2. Prepare features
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

# 3. Preprocessing
numeric_features = ["age", "appointment_hour"]

categorical_features = [
    "gender",
    "department",
    "priority"
]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", "passthrough", numeric_features),
        (
            "cat",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ]
)

# 4. Model pipeline
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                random_state=42
            )
        )
    ]
)

# 5. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# 6. Train
print("\nTraining model...")
model.fit(X_train, y_train)

# 7. Evaluate
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

print("\nMODEL PERFORMANCE")
print("-------------------------")
print(f"Mean Absolute Error: {mae:.2f} minutes")
print(f"R2 Score: {r2:.3f}")

# 8. Save
joblib.dump(model, "waiting_time_model.pkl")

print("\nModel saved successfully!")
