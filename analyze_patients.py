import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------------------------------------------------
# PATIENT DATA ANALYSIS DASHBOARD
# Pharm.D project | Illustrative synthetic data only
# ---------------------------------------------------------
st.set_page_config(
    page_title="Patient Data Analysis Dashboard",
    page_icon="🏥",
    layout="wide"
)

DATA_FILE = Path("patients.xlsx")

st.markdown("""
<style>
    .main-title {
        background: linear-gradient(90deg, #0b456b, #07345c);
        color: white; padding: 18px; border-radius: 12px;
        text-align: center; margin-bottom: 10px;
    }
    .main-title h1 { color: white; margin: 0; font-size: 30px; }
    .main-title p { color: #e4f3ff; margin: 5px 0 0 0; }
    div[data-testid="stMetric"] {
        background: #eef7fc; padding: 12px; border-radius: 10px;
        border: 1px solid #c9e2f2;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-title">
  <h1>🏥 PATIENT DATA ANALYSIS DASHBOARD</h1>
  <p>Illustrative synthetic dataset • Update the Excel file to refresh the dashboard</p>
</div>
""", unsafe_allow_html=True)

# Create a 100-patient example workbook the first time the app is run.
def create_sample_excel(path):
    age_groups = [
        (0, 10, 5), (11, 20, 8), (21, 30, 7), (31, 40, 12),
        (41, 50, 9), (51, 60, 13), (61, 70, 11), (71, 80, 10),
        (81, 90, 9), (91, 100, 16)
    ]
    ages = []
    for low, high, count in age_groups:
        ages.extend([(low + high) // 2] * count)

    genders = ["Male"] * 42 + ["Female"] * 58
    blood_groups = (
        ["O+"] * 30 + ["B+"] * 18 + ["AB+"] * 14 + ["A+"] * 12 +
        ["O-"] * 8 + ["B-"] * 7 + ["A-"] * 6 + ["AB-"] * 5
    )
    outcomes = ["Recovered"] * 60 + ["Stable"] * 40

    # Counts are illustrative and may overlap: one patient can have multiple diagnoses.
    disease_counts = {
        "Diabetes Mellitus": 28, "Hypertension": 24,
        "Upper Respiratory Tract Infection": 12, "Jaundice": 5,
        "Gout": 4, "CVA": 8, "Peptic Lesion": 5, "Stroke": 7,
        "Ischemic Heart Disease": 10, "Vertigo": 6, "Tuberculosis": 5,
        "Peptic Ulcer": 8, "Asthma": 11, "Diabetic Foot Ulcer": 6,
        "COPD": 9, "Cancer": 4, "CAD": 10, "Seizure": 5,
        "Anemia": 13, "Hyperthyroidism": 4, "Rheumatoid Arthritis": 5,
        "Dengue": 7, "Lower Respiratory Tract Infection": 9,
        "Angina": 6, "CKD": 8, "Osteoarthritis": 12
    }
    symptom_counts = {
        "Diarrhoea": 18, "Fever": 16, "Vomiting": 15,
        "Difficulty Breathing": 14, "Nausea": 13, "Itching": 9,
        "Loss of Appetite": 8, "Others": 4
    }

    diagnoses = [[] for _ in range(100)]
    for disease, count in disease_counts.items():
        for i in range(count):
            diagnoses[(i * 7 + len(disease) * 3) % 100].append(disease)

    symptoms = [[] for _ in range(100)]
    for symptom, count in symptom_counts.items():
        for i in range(count):
            symptoms[(i * 9 + len(symptom) * 2) % 100].append(symptom)

    # Deterministic sample values; these are not real patient records.
    data = []
    for i in range(100):
        data.append({
            "Patient_ID": f"P{i+1:03d}",
            "Age": ages[i],
            "Gender": genders[i],
            "Blood_Group": blood_groups[i],
            "Diagnosis": "; ".join(diagnoses[i]) if diagnoses[i] else "Not specified",
            "Symptoms": "; ".join(symptoms[i]) if symptoms[i] else "Not specified",
            "Outcome": outcomes[i]
        })

    pd.DataFrame(data).to_excel(path, index=False)

if not DATA_FILE.exists():
    create_sample_excel(DATA_FILE)

# Read Excel each time Streamlit reruns.
@st.cache_data
def load_data(file_path, modified_time):
    return pd.read_excel(file_path)

if st.button("🔄 Refresh dashboard from Excel"):
    st.cache_data.clear()
    st.rerun()

try:
    df = load_data(str(DATA_FILE), DATA_FILE.stat().st_mtime)
except Exception as error:
    st.error(f"Could not read {DATA_FILE}. Close the Excel file and try again. Details: {error}")
    st.stop()

required_columns = [
    "Patient_ID", "Age", "Gender", "Blood_Group",
    "Diagnosis", "Symptoms", "Outcome"
]
missing = [col for col in required_columns if col not in df.columns]
if missing:
    st.error("Your Excel file is missing these columns: " + ", ".join(missing))
    st.info("Keep the column headings exactly as shown in the project instructions.")
    st.stop()

# Clean basic fields and remove completely blank patient rows.
df = df.dropna(how="all").copy()
df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
df = df.dropna(subset=["Patient_ID", "Age"])
df["Age"] = df["Age"].astype(int)
for col in ["Gender", "Blood_Group", "Diagnosis", "Symptoms", "Outcome"]:
    df[col] = df[col].fillna("Not specified").astype(str).str.strip()
df = df[df["Patient_ID"].astype(str).str.strip() != ""]

# Sidebar filters
st.sidebar.header("Dashboard filters")
gender_options = sorted(df["Gender"].unique().tolist())
outcome_options = sorted(df["Outcome"].unique().tolist())
selected_gender = st.sidebar.multiselect("Gender", gender_options, default=gender_options)
selected_outcome = st.sidebar.multiselect("Patient outcome", outcome_options, default=outcome_options)
min_age = int(df["Age"].min()) if not df.empty else 0
max_age = int(df["Age"].max()) if not df.empty else 100
age_range = st.sidebar.slider("Age range", min_age, max_age, (min_age, max_age))

filtered = df[
    df["Gender"].isin(selected_gender) &
    df["Outcome"].isin(selected_outcome) &
    df["Age"].between(age_range[0], age_range[1])
].copy()

if filtered.empty:
    st.warning("No patients match the selected filters. Change the filters to see the dashboard.")
    st.stop()

# Summary metrics
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total patients", len(filtered))
m2.metric("Average age", f"{filtered['Age'].mean():.1f} years")
m3.metric("Male patients", int((filtered["Gender"].str.lower() == "male").sum()))
m4.metric("Female patients", int((filtered["Gender"].str.lower() == "female").sum()))

# Age distribution
age_bins = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
age_labels = ["0–10", "11–20", "21–30", "31–40", "41–50",
              "51–60", "61–70", "71–80", "81–90", "91–100"]
age_group = pd.cut(
    filtered["Age"], bins=[-1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
    labels=age_labels, include_lowest=True
)
age_data = age_group.value_counts().reindex(age_labels, fill_value=0).rename_axis("Age group").reset_index(name="Patients")

# Gender and blood group
gender_data = filtered["Gender"].value_counts().rename_axis("Gender").reset_index(name="Patients")
blood_data = filtered["Blood_Group"].value_counts().rename_axis("Blood group").reset_index(name="Patients")

# Expand multiple diagnoses/symptoms into one item per patient-item.
def explode_items(series, output_name):
    temp = series.fillna("").astype(str).str.split(";").explode().str.strip()
    temp = temp[temp.ne("") & temp.ne("Not specified")]
    return temp.value_counts().rename_axis(output_name).reset_index(name="Patients")

disease_data = explode_items(filtered["Diagnosis"], "Disease")
symptom_data = explode_items(filtered["Symptoms"], "Symptom")
outcome_data = filtered["Outcome"].value_counts().rename_axis("Outcome").reset_index(name="Patients")

# Main charts in a dashboard layout
left, middle, right = st.columns([1.35, 1, 1])
with left:
    st.subheader("👥 Age distribution")
    fig = px.bar(age_data, x="Age group", y="Patients", text="Patients",
                 color="Patients", color_continuous_scale="Blues")
    fig.update_layout(showlegend=False, coloraxis_showscale=False,
                      xaxis_title="Age group (years)", yaxis_title="Number of patients",
                      margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

with middle:
    st.subheader("⚧️ Gender distribution")
    fig = px.bar(gender_data, x="Gender", y="Patients", text="Patients",
                 color="Gender", color_discrete_sequence=["#07518a", "#10a6b3"])
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Number of patients",
                      margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("🩸 Blood group distribution")
    fig = px.pie(blood_data, names="Blood group", values="Patients", hole=0,
                 color_discrete_sequence=px.colors.sequential.Blues)
    fig.update_traces(textposition="inside", textinfo="percent")
    fig.update_layout(margin=dict(l=5, r=5, t=20, b=5), legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)

st.divider()
disease_col, symptom_col, outcome_col = st.columns([1.5, 1.25, 1])
with disease_col:
    st.subheader("🩺 Disease distribution")
    if not disease_data.empty:
        fig = px.treemap(disease_data, path=["Disease"], values="Patients",
                         color="Patients", color_continuous_scale="Blues")
        fig.update_traces(textinfo="label+value")
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No diagnosis data available.")

with symptom_col:
    st.subheader("📋 Common symptoms / reactions")
    if not symptom_data.empty:
        symptom_data = symptom_data.sort_values("Patients", ascending=True)
        fig = px.bar(symptom_data, x="Patients", y="Symptom", orientation="h",
                     text="Patients", color="Patients", color_continuous_scale="Blues")
        fig.update_layout(showlegend=False, coloraxis_showscale=False,
                          xaxis_title="Number of patients", yaxis_title="",
                          margin=dict(l=5, r=5, t=10, b=5))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No symptom data available.")

with outcome_col:
    st.subheader("📊 Patient outcome")
    fig = px.pie(outcome_data, names="Outcome", values="Patients", hole=0.55,
                 color_discrete_sequence=["#07577b", "#7bd2d4"])
    fig.update_traces(textposition="inside", textinfo="percent")
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), legend_title_text="")
    st.plotly_chart(fig, use_container_width=True)

st.caption("Note: The starter workbook contains illustrative synthetic data only, not real patient information. Disease and symptom counts can overlap because one patient may have multiple entries.")

with st.expander("View patient records"):
    st.dataframe(filtered, use_container_width=True, hide_index=True)

st.subheader("How to update the dashboard")
st.markdown("""
1. Open *patients.xlsx* in the same folder as app.py.
2. Add a new patient as a new row. Do not change the column headings.
3. For multiple diagnoses or symptoms, separate each item with a semicolon (;).
4. Save and close Excel.
5. Return to this app and click *Refresh dashboard from Excel*.

The charts and patient totals will recalculate from all rows in the Excel file.
""")
