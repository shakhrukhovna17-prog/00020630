import streamlit as st
import json, csv, os
from datetime import datetime
import random

# ---------------- VARIABLES ----------------
version_float = 1.1
dummy_range = range(10)
dummy_set = set()
dummy_frozenset = frozenset([1,2,3])
dummy_bool = True
dummy_tuple = (1, 2, 3)
dummy_list = [1, 2, 3]
dummy_dict = {"example": 1}
dummy_int = 42
dummy_str = "example"

# ---------------- LOAD QUESTIONS ----------------
base_dir = os.path.dirname(__file__)
file_path = os.path.join(base_dir, "questions.json")

try:
    with open(file_path, "r", encoding="utf-8") as f:
        questions = json.load(f)
except Exception:
    st.error("Failed to load questions.json!")
    questions = []

# ---------------- PSYCHOLOGICAL STATES ----------------
psych_states = {
    "Excellent Routine — Highly effective start": (0, 15),
    "Good Routine — Minor improvements needed": (16, 30),
    "Moderate Routine — Inconsistent habits": (31, 45),
    "Poor Routine — Affects academic performance": (46, 60),
    "Very Poor Routine  — High disruption": (61, 70),
    "Critical Routine — Immediate lifestyle changes needed": (71, 80),
}

# ---------------- FUNCTIONS ----------------
def validate_name(name: str) -> bool:
    allowed_chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-' "
    return len(name.strip()) > 0 and all(c in allowed_chars for c in name)

def validate_dob(dob: str) -> bool:
    try:
        datetime.strptime(dob, "%Y-%m-%d")
        return True
    except:
        return False

def interpret_score(score: int) -> str:
    for state, (low, high) in psych_states.items():
        if low <= score <= high:
            return state
    return "Unknown"

def save_json(filename: str, data: dict):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def save_csv(filename: str, data: dict):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for key, value in data.items():
            writer.writerow([key, value])

def save_txt(filename: str, data: dict):
    with open(filename, "w", encoding="utf-8") as f:
        for key, value in data.items():
            f.write(f"{key}: {value}\n")

# ---------------- STREAMLIT APP ----------------
st.set_page_config(page_title="Student Psychological Survey")
st.title("📝 Student Psychological Survey")

# ---------------- APP MODE ----------------
mode = st.radio("Choose mode:", ["Start New Survey", "Load Previous Results"])

if mode == "Load Previous Results":
    uploaded_file = st.file_uploader("Upload JSON/CSV/TXT results")
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".json"):
            data = json.load(uploaded_file)
        elif uploaded_file.name.endswith(".csv"):
            data = dict(csv.reader(uploaded_file.read().decode().splitlines()))
        else:
            lines = uploaded_file.read().decode().splitlines()
            data = {line.split(": ")[0]: line.split(": ")[1] for line in lines}
        st.write("### Loaded Results:")
        st.json(data)

elif mode == "Start New Survey":
    # ---------------- USER INPUT ----------------
    with st.form("user_form"):
        name = st.text_input("Given Name")
        surname = st.text_input("Surname")
        dob = st.text_input("Date of Birth (YYYY-MM-DD)")
        sid = st.text_input("Student ID (digits only)")
        start_survey = st.form_submit_button("Start Survey")

    if start_survey:
        errors = []
        if not validate_name(name):
            errors.append("❌ Invalid given name.")
        if not validate_name(surname):
            errors.append("❌ Invalid surname.")
        if not validate_dob(dob):
            errors.append("❌ Invalid date of birth format.")
        if not sid.isdigit():
            errors.append("❌ Student ID must contain only digits.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            st.success("✅ All inputs valid. You can start the survey now.")

            # ---------------- INITIALIZE SESSION STATE ----------------
            if "answers" not in st.session_state:
                st.session_state.answers = [None] * len(questions)
            if "submitted" not in st.session_state:
                st.session_state.submitted = False

            # ---------------- SURVEY QUESTIONS ----------------
            st.write("### Answer the following questions:")
            for idx, q in enumerate(questions):
                labels = [opt[0] for opt in q["opts"]]
                st.session_state.answers[idx] = st.selectbox(
                    f"Q{idx+1}. {q['q']}",
                    labels,
                    index=0 if st.session_state.answers[idx] is None else labels.index(st.session_state.answers[idx]),
                    key=f"q{idx}"
                )

            # ---------------- AUTO-FILL BUTTON ----------------
            if st.button("Auto-fill answers for testing"):
                for idx, q in enumerate(questions):
                    st.session_state.answers[idx] = random.choice([opt[0] for opt in q["opts"]])
                st.experimental_rerun()

            # ---------------- SUBMIT SURVEY ----------------
            if st.button("Submit Survey"):
                st.session_state.submitted = True

            # ---------------- DISPLAY RESULTS ----------------
            if st.session_state.submitted:
                total_score = 0
                answers_list = []
                for idx, q in enumerate(questions):
                    choice = st.session_state.answers[idx]
                    score = next(s for label, s in q["opts"] if label == choice)
                    total_score += score
                    answers_list.append({"question": q["q"], "answer": choice, "score": score})

                status = interpret_score(total_score)
                st.markdown(f"## Result: {status}")
                st.write(f"Total Score: {total_score}")

                record = {
                    "name": name,
                    "surname": surname,
                    "dob": dob,
                    "student_id": sid,
                    "score": total_score,
                    "result": status,
                    "answers": answers_list,
                    "version": version_float
                }

                st.download_button("Download JSON", json.dumps(record, indent=2), file_name=f"{sid}.json")

                save_format = st.radio("Choose save format:", ["JSON", "CSV", "TXT"])
                if st.button("Save Result"):
                    if save_format == "JSON":
                        save_json(f"{sid}.json", record)
                    elif save_format == "CSV":
                        save_csv(f"{sid}.csv", record)
                    else:
                        save_txt(f"{sid}.txt", record)
                    st.success(f"Results saved as {sid}.{save_format.lower()}")
