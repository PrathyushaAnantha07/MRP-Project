# data_loader.py

import os
import pandas as pd

# Base path = folder where *this* file lives (the repo root on Streamlit Cloud)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_PATH = os.path.join(BASE_DIR, "Synthetic_Alumni_Data")

def load_data():
    # Use relative paths so it works both locally and in the cloud
    alumni = pd.read_csv(os.path.join(BASE_PATH, "alumni_profiles.csv"))
    skills = pd.read_csv(os.path.join(BASE_PATH, "skills_interests.csv"))
    mentor = pd.read_csv(os.path.join(BASE_PATH, "mentorship.csv"))
    events = pd.read_csv(os.path.join(BASE_PATH, "events_registrations.csv"))
    jobs = pd.read_csv(os.path.join(BASE_PATH, "jobs_applications.csv"))
    msgs = pd.read_csv(os.path.join(BASE_PATH, "messages_engagement.csv"))

    # Try to parse dates (ignore errors instead of crashing)
    date_cols = {
        "mentor": ["match_date", "last_session_date"],
        "events": ["event_date", "invite_sent_date", "registration_date", "check_in_time"],
        "jobs": ["posting_date", "application_date", "interview_date", "offer_date"],
        "msgs": ["sent_date", "opened_date", "clicked_date"],
    }

    for col in date_cols["mentor"]:
        if col in mentor.columns:
            mentor[col] = pd.to_datetime(mentor[col], errors="coerce")

    for col in date_cols["events"]:
        if col in events.columns:
            events[col] = pd.to_datetime(events[col], errors="coerce")

    for col in date_cols["jobs"]:
        if col in jobs.columns:
            jobs[col] = pd.to_datetime(jobs[col], errors="coerce")

    for col in date_cols["msgs"]:
        if col in msgs.columns:
            msgs[col] = pd.to_datetime(msgs[col], errors="coerce")

    # Normalize booleans that might come in as strings
    if "attended" in events.columns:
        events["attended"] = events["attended"].astype(str).str.lower().isin(["true", "1", "yes"])

    if "hired" in jobs.columns:
        jobs["hired"] = jobs["hired"].astype(str).str.lower().isin(["true", "1", "yes"])

    if "responded" in msgs.columns:
        msgs["responded"] = msgs["responded"].astype(str).str.lower().isin(["true", "1", "yes"])

    if "bounce_flag" in msgs.columns:
        msgs["bounce_flag"] = msgs["bounce_flag"].astype(str).str.lower().isin(["true", "1", "yes"])

    return alumni, skills, mentor, events, jobs, msgs