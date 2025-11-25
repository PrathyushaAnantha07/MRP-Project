import pandas as pd

def load_data():
    # TODO: if you move the CSVs, update this base_path
    base_path = "/Users/saisrivatsat/Downloads/UDownloads/Hruthik #SLU/MRP/App/Synthetic_Alumni_Data"

    alumni = pd.read_csv(f"{base_path}/alumni_profiles.csv")
    skills = pd.read_csv(f"{base_path}/skills_interests.csv")
    mentor = pd.read_csv(f"{base_path}/mentorship.csv")
    events = pd.read_csv(f"{base_path}/events_registrations.csv")
    jobs = pd.read_csv(f"{base_path}/jobs_applications.csv")
    msgs = pd.read_csv(f"{base_path}/messages_engagement.csv")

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