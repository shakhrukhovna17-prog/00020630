import streamlit as st
import json, csv, os
from datetime import datetime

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

    questions = [
        {"q": "How consistent is your wake-up time on weekdays?",
         "opts": [("Always consistent",0),("Mostly consistent",1),("Sometimes varies",2),("Often varies",3),("Completely irregular",4)]},

        {"q": "How refreshed do you feel upon waking up?",
         "opts": [("Fully refreshed",0),("Mostly refreshed",1),("Neutral",2),("Slightly tired",3),("Very exhausted",4)]},

        {"q": "How often do you delay getting out of bed after waking up?",
         "opts": [("Never",0),("Rarely",1),("Sometimes",2),("Often",3),("Always",4)]},

        {"q": "Do you follow a planned sequence of morning activities?",
         "opts": [("Always",0),("Often",1),("Sometimes",2),("Rarely",3),("Never",4)]},

        {"q": "How much time do you dedicate to your morning routine?",
         "opts": [("More than 60 minutes",0),("45–60 minutes",1),("30–45 minutes",2),("15–30 minutes",3),("Less than 15 minutes",4)]},

        {"q": "How often do you include physical activity?",
         "opts": [("Daily",0),("Frequently",1),("Occasionally",2),("Rarely",3),("Never",4)]},

        {"q": "How often do you skip breakfast?",
         "opts": [("Never",0),("Rarely",1),("Sometimes",2),("Often",3),("Always",4)]},

        {"q": "How quickly do you check your phone after waking up?",
         "opts": [("After 1+ hour",0),("After 30–60 min",1),("After 15–30 min",2),("Within 15 min",3),("Immediately",4)]},

        {"q": "How much time do you spend on your phone in the morning?",
         "opts": [("None",0),("Less than 15 min",1),("15–30 min",2),("30–60 min",3),("More than 1 hour",4)]},

        {"q": "How prepared do you feel before starting classes?",
         "opts": [("Fully prepared",0),("Mostly prepared",1),("Somewhat prepared",2),("Slightly unprepared",3),("Not prepared at all",4)]},

        {"q": "How often are you late or rushed in the morning?",
         "opts": [("Never",0),("Rarely",1),("Sometimes",2),("Often",3),("Always",4)]},

        {"q": "How well can you concentrate during your first class?",
         "opts": [("Excellent",0),("Good",1),("Average",2),("Poor",3),("Very poor",4)]},

        {"q": "What is your typical mood in the morning?",
         "opts": [("Very positive",0),("Positive",1),("Neutral",2),("Negative",3),("Very negative",4)]},

        {"q": "How motivated do you feel at the start of the day?",
         "opts": [("Highly motivated",0),("Motivated",1),("Neutral",2),("Low motivation",3),("No motivation",4)]},

        {"q": "How often do you feel mentally alert in the morning?",
         "opts": [("Always",0),("Often",1),("Sometimes",2),("Rarely",3),("Never",4)]},

        {"q": "How organized is your morning preparation?",
         "opts": [("Fully organized",0),("Mostly organized",1),("Somewhat organized",2),("Disorganized",3),("Completely chaotic",4)]},

        {"q": "Do you prepare for the next day the night before?",
         "opts": [("Always",0),("Often",1),("Sometimes",2),("Rarely",3),("Never",4)]},

        {"q": "Do you include calm activities (reading, journaling)?",
         "opts": [("Daily",0),("Frequently",1),("Occasionally",2),("Rarely",3),("Never",4)]},

        {"q": "How often do you feel stressed in the morning?",
         "opts": [("Never",0),("Rarely",1),("Sometimes",2),("Often",3),("Always",4)]},

        {"q": "How balanced does your morning feel overall?",
         "opts": [("Very balanced",0),("Balanced",1),("Neutral",2),("Unbalanced",3),("Very chaotic",4)]},
    ]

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
            # TXT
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
        sid = st.text_input("Student ID")
        submitted = st.form_submit_button("Start Survey")

    if submitted:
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
            st.success("✅ All inputs valid. Start survey.")
            total_score = 0
            answers = []

            for idx, q in enumerate(questions):
                labels = [opt[0] for opt in q["opts"]]
                choice = st.selectbox(f"Q{idx+1}. {q['q']}", labels, key=idx)
                score = next(s for label, s in q["opts"] if label == choice)
                total_score += score
                answers.append({"question": q["q"], "answer": choice, "score": score})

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
                "answers": answers,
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