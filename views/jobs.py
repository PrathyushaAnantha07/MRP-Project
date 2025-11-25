# views/jobs.py

import streamlit as st
import pandas as pd
import altair as alt
import os

# 👇 adjust this path for your machine if needed
BASE_PATH = "/Users/saisrivatsat/Downloads/UDownloads/Hruthik #SLU/MRP/Synthetic_Alumni_Data"
DATA_PATH = os.path.join(BASE_PATH, "jobs_applications.csv")


def _save_jobs(df: pd.DataFrame):
    """Save job applications back to CSV."""
    df.to_csv(DATA_PATH, index=False)
    st.success("✅ Changes saved to jobs_applications.csv")


def render(jobs_df: pd.DataFrame):
    st.title("💼 Job Applications")

    # keep editable copy in session_state
    if "jobs_df" not in st.session_state:
        st.session_state["jobs_df"] = jobs_df.copy()

    df = st.session_state["jobs_df"]

    # ensure hired is boolean-ish
    hired_series = df["hired"]
    if hired_series.dtype != bool:
        hired_bool = hired_series.astype(str).str.lower() == "true"
    else:
        hired_bool = hired_series

    base_total_apps = len(df)

    # ---------- SEARCH + FILTER ----------
    st.subheader("Browse & Filter Applications")

    filtered_df = df.copy()

    with st.expander("Search and filter job applications", expanded=True):
        search_text = st.text_input(
            "Search by company, job title, or location",
            placeholder="e.g., Data Analyst, Google, St. Louis…",
        )

        f1, f2, f3 = st.columns(3)
        with f1:
            status_values = sorted(df["status"].dropna().unique().tolist())
            status_filter = st.multiselect(
                "Application Status",
                options=status_values,
                default=[],  # no default → user chooses
            )
        with f2:
            hired_only = st.checkbox("Show hired only", value=False)
        with f3:
            job_types = sorted(df["job_type"].dropna().unique().tolist())
            job_type_filter = st.multiselect(
                "Job Type",
                options=job_types,
                default=job_types,
            )

        # text search
        if search_text:
            s = search_text.lower()
            mask = (
                df["company"].astype(str).str.lower().str.contains(s, na=False)
                | df["job_title"].astype(str).str.lower().str.contains(s, na=False)
                | df["location_city"].astype(str).str.lower().str.contains(s, na=False)
                | df["location_country"].astype(str).str.lower().str.contains(s, na=False)
            )
            filtered_df = filtered_df[mask]

        # status filter (multi-select)
        if status_filter:
            filtered_df = filtered_df[filtered_df["status"].isin(status_filter)]

        # hired only filter
        if hired_only:
            hired_mask = filtered_df["hired"].astype(str).str.lower() == "true"
            filtered_df = filtered_df[hired_mask]

        # job type multi-select
        if job_type_filter:
            filtered_df = filtered_df[filtered_df["job_type"].isin(job_type_filter)]

    # ---------- KPI CARDS (BASED ON FILTERED RESULTS) ----------
    # Recompute hired bool based on filtered_df
    filt_hired_series = filtered_df["hired"]
    if filt_hired_series.dtype != bool:
        filt_hired_bool = filt_hired_series.astype(str).str.lower() == "true"
    else:
        filt_hired_bool = filt_hired_series

    total_apps = len(filtered_df)
    total_hired = filt_hired_bool.sum()
    hire_rate = (total_hired / total_apps * 100) if total_apps else 0

    if "application_score" in filtered_df.columns:
        avg_score = filtered_df["application_score"].dropna().mean()
    else:
        avg_score = None

    st.markdown("### Key Metrics (Filtered View)")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric(
            "Applications (current filters)",
            f"{total_apps:,}",
            help=f"Out of {base_total_apps} total applications in the dataset.",
        )
    with c2:
        st.metric("Hires (filtered)", f"{total_hired:,}", f"{hire_rate:.1f}%")
    with c3:
        if avg_score is not None and not pd.isna(avg_score):
            st.metric("Avg Application Score", f"{avg_score:.1f}")
        else:
            st.metric("Avg Application Score", "N/A")

    st.write(f"Showing **{len(filtered_df)}** of **{base_total_apps}** applications.")
    st.dataframe(filtered_df.head(100), use_container_width=True)

    st.markdown("---")

    # ---------- CHARTS (DRIVEN BY FILTERED_DF) ----------
    ch1, ch2 = st.columns(2)

    # 1) Status distribution (interactive)
    with ch1:
        st.subheader("Status Breakdown (Interactive)")

        if not filtered_df.empty:
            status_counts = (
                filtered_df["status"]
                .value_counts()
                .reset_index()
            )
            status_counts.columns = ["status", "count"]

            status_select = alt.selection_point(fields=["status"])

            chart_status = (
                alt.Chart(status_counts)
                .mark_bar()
                .encode(
                    x=alt.X("status:N", title="Status"),
                    y=alt.Y("count:Q", title="Number of Applications"),
                    color=alt.Color("status:N", legend=None),
                    tooltip=["status", "count"],
                    opacity=alt.condition(status_select, alt.value(1), alt.value(0.4)),
                )
                .add_params(status_select)
                .properties(height=280)
            )
            st.altair_chart(chart_status, use_container_width=True)
        else:
            st.info("No applications match the current filters to show status breakdown.")

    # 2) Salary expectations vs offers (linked to status selection)
    with ch2:
        st.subheader("Salary Expectation vs Offer")

        if (
            "salary_expectation" in filtered_df.columns
            and "salary_offer" in filtered_df.columns
        ):
            salary_df = filtered_df.dropna(
                subset=["salary_expectation", "salary_offer"]
            ).copy()

            if not salary_df.empty:
                # Use the same selection if it exists in the Altair chart namespace
                status_select = alt.selection_point(fields=["status"])

                chart_salary = (
                    alt.Chart(salary_df)
                    .mark_circle(size=80)
                    .encode(
                        x=alt.X("salary_expectation:Q", title="Salary Expectation"),
                        y=alt.Y("salary_offer:Q", title="Salary Offer"),
                        color=alt.Color(
                            "status:N",
                            title="Status",
                            scale=alt.Scale(
                                range=["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
                            ),
                        ),
                        tooltip=[
                            "company",
                            "job_title",
                            "salary_expectation",
                            "salary_offer",
                            "status",
                        ],
                        opacity=alt.condition(status_select, alt.value(1), alt.value(0.4)),
                    )
                    .add_params(status_select)
                    .properties(height=280)
                )
                st.altair_chart(chart_salary, use_container_width=True)
            else:
                st.info("No salary data available to plot for the current filters.")
        else:
            st.info("Salary fields not found in dataset.")

    st.markdown("---")

    # ---------- CRUD LAYOUT ----------
    col_left, col_right = st.columns(2)

    # ===== LEFT: EDIT / DELETE APPLICATION =====
    with col_left:
        st.subheader("Edit or Delete Application")

        if df.empty:
            st.info("No job application records found.")
        else:
            app_ids = df["application_id"].tolist()
            selected_app = st.selectbox(
                "Select Application ID",
                options=app_ids,
                format_func=lambda x: f"Application #{x}",
            )

            row = df[df["application_id"] == selected_app].iloc[0]

            with st.form("edit_job_form"):
                alumni_id = st.number_input(
                    "Alumni ID",
                    min_value=1,
                    value=int(row["alumni_id"]),
                    step=1,
                )
                job_id = st.number_input(
                    "Job ID",
                    min_value=1,
                    value=int(row["job_id"]),
                    step=1,
                )
                company = st.text_input("Company", value=row["company"])
                job_title = st.text_input("Job Title", value=row["job_title"])
                job_type = st.text_input("Job Type", value=row["job_type"])
                location_city = st.text_input(
                    "Location City", value=row["location_city"]
                )
                location_country = st.text_input(
                    "Location Country", value=row["location_country"]
                )
                posting_date = st.text_input(
                    "Posting Date", value=str(row["posting_date"])
                )
                application_date = st.text_input(
                    "Application Date", value=str(row["application_date"])
                )
                status = st.text_input("Status", value=row["status"])
                interview_date = st.text_input(
                    "Interview Date", value=str(row["interview_date"])
                )
                offer_date = st.text_input(
                    "Offer Date", value=str(row["offer_date"])
                )
                hired_val = st.checkbox(
                    "Hired?",
                    value=str(row["hired"]).lower() == "true",
                )
                source = st.text_input("Source", value=row["source"])
                resume_version = st.text_input(
                    "Resume Version", value=row["resume_version"]
                )
                salary_expectation = st.number_input(
                    "Salary Expectation",
                    min_value=0,
                    value=int(row["salary_expectation"])
                    if pd.notna(row["salary_expectation"])
                    else 0,
                    step=1000,
                )
                salary_offer = st.number_input(
                    "Salary Offer",
                    min_value=0,
                    value=int(row["salary_offer"])
                    if pd.notna(row["salary_offer"])
                    else 0,
                    step=1000,
                )
                application_score = st.number_input(
                    "Application Score (0–100)",
                    min_value=0,
                    max_value=100,
                    value=int(row["application_score"])
                    if pd.notna(row["application_score"])
                    else 50,
                    step=1,
                )

                c_upd, c_del = st.columns(2)
                update_btn = c_upd.form_submit_button("💾 Save changes")
                delete_btn = c_del.form_submit_button(
                    "🗑️ Delete application", type="secondary"
                )

            if update_btn:
                idx = df.index[df["application_id"] == selected_app][0]

                df.loc[idx, "alumni_id"] = int(alumni_id)
                df.loc[idx, "job_id"] = int(job_id)
                df.loc[idx, "company"] = company
                df.loc[idx, "job_title"] = job_title
                df.loc[idx, "job_type"] = job_type
                df.loc[idx, "location_city"] = location_city
                df.loc[idx, "location_country"] = location_country
                df.loc[idx, "posting_date"] = posting_date
                df.loc[idx, "application_date"] = application_date
                df.loc[idx, "status"] = status
                df.loc[idx, "interview_date"] = interview_date
                df.loc[idx, "offer_date"] = offer_date
                df.loc[idx, "hired"] = bool(hired_val)
                df.loc[idx, "source"] = source
                df.loc[idx, "resume_version"] = resume_version
                df.loc[idx, "salary_expectation"] = int(salary_expectation)
                df.loc[idx, "salary_offer"] = int(salary_offer)
                df.loc[idx, "application_score"] = int(application_score)

                st.session_state["jobs_df"] = df
                _save_jobs(df)

            if delete_btn:
                df = df[df["application_id"] != selected_app].reset_index(drop=True)
                st.session_state["jobs_df"] = df
                _save_jobs(df)
                st.warning(f"🗑️ Application ID {selected_app} deleted.")
                st.experimental_rerun()

    # ===== RIGHT: CREATE NEW APPLICATION =====
    with col_right:
        st.subheader("Add New Application")

        with st.form("create_job_form"):
            next_id = int(df["application_id"].max()) + 1 if not df.empty else 1
            st.text(f"Next Application ID: {next_id}")

            new_alumni_id = st.number_input(
                "Alumni ID", min_value=1, value=100, step=1
            )
            new_job_id = st.number_input(
                "Job ID", min_value=1, value=1, step=1
            )
            new_company = st.text_input("Company", value="New Company")
            new_job_title = st.text_input("Job Title", value="New Role")
            new_job_type = st.text_input("Job Type", value="Full-time")
            new_location_city = st.text_input("Location City", value="St. Louis")
            new_location_country = st.text_input(
                "Location Country", value="USA"
            )
            new_posting_date = st.text_input(
                "Posting Date", value="2025-01-01"
            )
            new_application_date = st.text_input(
                "Application Date", value="2025-01-10"
            )
            new_status = st.text_input("Status", value="Applied")
            new_interview_date = st.text_input(
                "Interview Date", value=""
            )
            new_offer_date = st.text_input("Offer Date", value="")
            new_hired = st.checkbox("Hired?", value=False)
            new_source = st.text_input("Source", value="Portal")
            new_resume_version = st.text_input(
                "Resume Version", value="v1"
            )
            new_salary_expectation = st.number_input(
                "Salary Expectation",
                min_value=0,
                value=60000,
                step=1000,
            )
            new_salary_offer = st.number_input(
                "Salary Offer",
                min_value=0,
                value=0,
                step=1000,
            )
            new_application_score = st.number_input(
                "Application Score (0–100)",
                min_value=0,
                max_value=100,
                value=70,
                step=1,
            )

            create_btn = st.form_submit_button("➕ Add application")

        if create_btn:
            new_row = {
                "application_id": next_id,
                "alumni_id": int(new_alumni_id),
                "job_id": int(new_job_id),
                "company": new_company,
                "job_title": new_job_title,
                "job_type": new_job_type,
                "location_city": new_location_city,
                "location_country": new_location_country,
                "posting_date": new_posting_date,
                "application_date": new_application_date,
                "status": new_status,
                "interview_date": new_interview_date,
                "offer_date": new_offer_date,
                "hired": bool(new_hired),
                "source": new_source,
                "resume_version": new_resume_version,
                "salary_expectation": int(new_salary_expectation),
                "salary_offer": int(new_salary_offer),
                "application_score": int(new_application_score),
            }

            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            st.session_state["jobs_df"] = df
            _save_jobs(df)
            st.success(f"✅ New application created with ID {next_id}.")