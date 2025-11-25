# views/dashboard.py

import streamlit as st
import pandas as pd
import altair as alt


def render(alumni_df, skills_df, mentor_df, events_df, jobs_df, msgs_df):
    st.title("🎓 Alumni Engagement Dashboard")

    # ----------------- FILTER TOGGLE -----------------
    st.markdown("### 🔍 Interactive Filters")

    enable_filters = st.checkbox("Enable filters for graduation year, country, and job status")

    # defaults: no filtering
    alumni_filtered = alumni_df.copy()
    jobs_filtered = jobs_df.copy()
    events_filtered = events_df.copy()
    mentor_filtered = mentor_df.copy()

    sel_grad_years = []
    sel_countries = []
    sel_job_statuses = []

    # ----------------- FILTER BAR (ONLY WHEN CHECKED) -----------------
    if enable_filters:
        col_f1, col_f2, col_f3 = st.columns(3)

        with col_f1:
            grad_options = sorted(alumni_df["grad_year"].dropna().unique().tolist())
            sel_grad_years = st.multiselect(
                "Graduation Year",
                options=grad_options,
                default=[],          # no default selection
            )

        with col_f2:
            country_options = sorted(alumni_df["country"].dropna().unique().tolist())
            sel_countries = st.multiselect(
                "Country",
                options=country_options,
                default=[],          # no default selection
            )

        with col_f3:
            status_options = sorted(jobs_df["status"].dropna().unique().tolist())
            sel_job_statuses = st.multiselect(
                "Job Status",
                options=status_options,
                default=[],          # no default selection
            )

        # ---- APPLY FILTERS ONLY WHEN SOMETHING IS SELECTED ----
        # Alumni-based filters
        if sel_grad_years:
            alumni_filtered = alumni_filtered[alumni_filtered["grad_year"].isin(sel_grad_years)]

        if sel_countries:
            alumni_filtered = alumni_filtered[alumni_filtered["country"].isin(sel_countries)]

        # Job-based filters
        if sel_job_statuses:
            jobs_filtered = jobs_filtered[jobs_filtered["status"].isin(sel_job_statuses)]

        # (For now, events and mentorship remain global; you can later tie them to alumni if needed)

    st.markdown("---")

    # ----------------- KPI CARDS (DYNAMIC) -----------------
    st.markdown("### 📊 Key Metrics")

    total_alumni = len(alumni_filtered)
    active_mentorships = mentor_filtered[mentor_filtered["status"] == "Active"].shape[0]
    total_events = events_filtered["event_id"].nunique()
    total_job_apps = len(jobs_filtered)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Alumni", f"{total_alumni:,}")
    c2.metric("Active Mentorships", f"{active_mentorships:,}")
    c3.metric("Unique Events", f"{total_events:,}")
    c4.metric("Job Applications", f"{total_job_apps:,}")

    st.markdown("---")

    # ----------------- ROW 1: ALUMNI DISTRIBUTION -----------------
    col1, col2 = st.columns(2)

    # 1A. Alumni by Grad Year
    with col1:
        st.subheader("Alumni by Graduation Year")

        if not alumni_filtered.empty:
            grad_counts = (
                alumni_filtered["grad_year"]
                .value_counts()
                .sort_index()
                .reset_index()
            )
            grad_counts.columns = ["grad_year", "count"]

            chart_grad = (
                alt.Chart(grad_counts)
                .mark_bar(color="#4C72B0")
                .encode(
                    x=alt.X("grad_year:O", title="Graduation Year"),
                    y=alt.Y("count:Q", title="Number of Alumni"),
                    tooltip=["grad_year", "count"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_grad, use_container_width=True)
        else:
            st.info("No alumni match the current filters.")

    # 1B. Alumni by Country
    with col2:
        st.subheader("Top Countries by Alumni Count")

        if not alumni_filtered.empty:
            country_counts = (
                alumni_filtered["country"]
                .value_counts()
                .reset_index()
            )
            country_counts.columns = ["country", "count"]

            chart_country = (
                alt.Chart(country_counts.head(10))
                .mark_bar(color="#DD8452")
                .encode(
                    x=alt.X("count:Q", title="Number of Alumni"),
                    y=alt.Y("country:N", sort="-x", title="Country"),
                    tooltip=["country", "count"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_country, use_container_width=True)
        else:
            st.info("No country data for the current filters.")

    st.markdown("---")

    # ----------------- ROW 2: EVENTS & MENTORSHIP -----------------
    col3, col4 = st.columns(2)

    # 2A. Event Attendance by Type
    with col3:
        st.subheader("Event Attendance by Type")

        if not events_filtered.empty:
            attended_series = events_filtered["attended"].astype(str).str.lower() == "true"

            ev_attendance = (
                events_filtered.assign(attended_bool=attended_series)
                .groupby("event_type")["attended_bool"]
                .sum()
                .reset_index()
            )
            ev_attendance.columns = ["event_type", "attended_count"]

            chart_events = (
                alt.Chart(ev_attendance)
                .mark_bar(color="#55A868")
                .encode(
                    x=alt.X("event_type:N", title="Event Type"),
                    y=alt.Y("attended_count:Q", title="Total Check-ins"),
                    tooltip=["event_type", "attended_count"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_events, use_container_width=True)
        else:
            st.info("No events available for the current filters.")

    # 2B. Mentorship Status Distribution
    with col4:
        st.subheader("Mentorship Status Distribution")

        if not mentor_filtered.empty:
            status_counts = (
                mentor_filtered["status"]
                .value_counts()
                .reset_index()
            )
            status_counts.columns = ["status", "count"]

            chart_mentors = (
                alt.Chart(status_counts)
                .mark_arc(innerRadius=60)
                .encode(
                    theta=alt.Theta("count:Q", title="Count"),
                    color=alt.Color("status:N", title="Status"),
                    tooltip=["status", "count"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_mentors, use_container_width=True)
        else:
            st.info("No mentorship records for the current filters.")

    st.markdown("---")

    # ----------------- ROW 3: JOBS & MESSAGES -----------------
    col5, col6 = st.columns(2)

    # 3A. Job Applications by Status
    with col5:
        st.subheader("Job Applications by Status")

        if not jobs_filtered.empty:
            job_counts = (
                jobs_filtered["status"]
                .value_counts()
                .reset_index()
            )
            job_counts.columns = ["status", "count"]

            chart_jobs = (
                alt.Chart(job_counts)
                .mark_bar(color="#9370DB")
                .encode(
                    x=alt.X("status:N", title="Application Status"),
                    y=alt.Y("count:Q", title="Number of Applications"),
                    tooltip=["status", "count"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_jobs, use_container_width=True)
        else:
            st.info("No job applications for the current filters.")

    # 3B. Message Engagement by Channel (global – not filtered by alumni/job filters)
    with col6:
        st.subheader("Message Engagement by Channel")

        if "engagement_score" in msgs_df.columns and not msgs_df.empty:
            channel_eng = (
                msgs_df.groupby("channel")
                .agg(
                    messages_count=("message_id", "count"),
                    avg_engagement=("engagement_score", "mean"),
                )
                .reset_index()
            )
            channel_eng["avg_engagement"] = channel_eng["avg_engagement"].round(1)

            chart_msgs = (
                alt.Chart(channel_eng)
                .mark_circle(size=180)
                .encode(
                    x=alt.X("messages_count:Q", title="Messages Sent"),
                    y=alt.Y("avg_engagement:Q", title="Avg Engagement Score"),
                    color=alt.Color("channel:N", title="Channel"),
                    tooltip=["channel", "messages_count", "avg_engagement"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_msgs, use_container_width=True)
        else:
            st.info("No engagement score data available.")

    st.markdown("---")
    st.caption(
        "When the checkbox is off, the dashboard shows all data. "
        "When it is on, the charts and KPIs respond to the selected filters."
    )