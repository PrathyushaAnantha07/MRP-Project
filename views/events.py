# views/events.py

import streamlit as st
import pandas as pd
import altair as alt
import os

# 👇 Adjust this to your folder path
BASE_PATH = "/Users/saisrivatsat/Downloads/UDownloads/Hruthik #SLU/MRP/Synthetic_Alumni_Data"
DATA_PATH = os.path.join(BASE_PATH, "events_registrations.csv")


def _save_events(df: pd.DataFrame):
    """Save events data back to CSV."""
    df.to_csv(DATA_PATH, index=False)
    st.success("✅ Changes saved to events_registrations.csv")


def render(events_df: pd.DataFrame):
    st.title("📅 Events & Registrations")

    # Keep editable copy in session_state
    if "events_df" not in st.session_state:
        st.session_state["events_df"] = events_df.copy()

    df = st.session_state["events_df"]
    base_total_regs = len(df)

    # ---------- SEARCH + FILTER ----------
    st.subheader("Browse & Filter Events")

    filtered_df = df.copy()

    with st.expander("Search and filter event registrations", expanded=True):
        search_text = st.text_input(
            "Search by event name, city, or channel",
            placeholder="e.g., Tech Talk, New York, Email…",
        )

        f1, f2, f3 = st.columns(3)
        with f1:
            rsvp_values = sorted(df["rsvp_status"].dropna().unique().tolist())
            rsvp_filter = st.selectbox(
                "RSVP Status", ["All"] + rsvp_values, index=0
            )
        with f2:
            attended_filter = st.radio(
                "Attended?",
                options=["All", "Yes", "No"],
                horizontal=True,
            )
        with f3:
            event_types = sorted(df["event_type"].dropna().unique().tolist())
            event_type_filter = st.multiselect(
                "Event Type",
                options=event_types,
                default=event_types,  # default = all types
            )

        # Text search
        if search_text:
            s = search_text.lower()
            mask = (
                df["event_name"].astype(str).str.lower().str.contains(s, na=False)
                | df["city"].astype(str).str.lower().str.contains(s, na=False)
                | df["channel"].astype(str).str.lower().str.contains(s, na=False)
            )
            filtered_df = filtered_df[mask]

        # RSVP filter
        if rsvp_filter != "All":
            filtered_df = filtered_df[filtered_df["rsvp_status"] == rsvp_filter]

        # Attended filter
        if attended_filter != "All":
            att_bool_filtered = (
                filtered_df["attended"].astype(str).str.lower() == "true"
            )
            if attended_filter == "Yes":
                filtered_df = filtered_df[att_bool_filtered]
            else:  # "No"
                filtered_df = filtered_df[~att_bool_filtered]

        # Event type multi-select
        if event_type_filter:
            filtered_df = filtered_df[filtered_df["event_type"].isin(event_type_filter)]

    # ---------- SUMMARY CARDS (BASED ON FILTERED DATA) ----------
    # Convert attended to bool for metrics / charts (filtered)
    if filtered_df.empty:
        attended_bool = pd.Series([], dtype=bool)
    else:
        attended_series = filtered_df["attended"]
        if attended_series.dtype != bool:
            attended_bool = attended_series.astype(str).str.lower() == "true"
        else:
            attended_bool = attended_series

    total_regs = len(filtered_df)
    total_attended = attended_bool.sum() if total_regs else 0
    attendance_rate = (total_attended / total_regs * 100) if total_regs else 0

    if "feedback_score" in filtered_df.columns and total_regs:
        avg_feedback = filtered_df["feedback_score"].dropna().mean()
    else:
        avg_feedback = None

    st.markdown("### Key Metrics (Filtered View)")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric(
            "Registrations (current filters)",
            f"{total_regs:,}",
            help=f"Out of {base_total_regs} total registrations in the dataset.",
        )
    with c2:
        st.metric("Attended (filtered)", f"{total_attended:,}", f"{attendance_rate:.1f}%")
    with c3:
        if avg_feedback is not None and not pd.isna(avg_feedback):
            st.metric("Avg Feedback (1–5)", f"{avg_feedback:.2f}")
        else:
            st.metric("Avg Feedback", "N/A")

    st.write(
        f"Showing **{len(filtered_df)}** of **{len(df)}** registrations."
    )
    st.dataframe(filtered_df.head(100), use_container_width=True)

    st.markdown("---")

    # ---------- CHARTS (DRIVEN BY FILTERED DATA) ----------
    ch1, ch2 = st.columns(2)

    # Use a chart source copy to add helper columns
    chart_source = filtered_df.copy()
    if not chart_source.empty:
        if chart_source["attended"].dtype != bool:
            chart_source["attended_bool"] = (
                chart_source["attended"].astype(str).str.lower() == "true"
            )
        else:
            chart_source["attended_bool"] = chart_source["attended"]

    # 1) Attendance by event type (filtered)
    with ch1:
        st.subheader("Attendance by Event Type")

        if not chart_source.empty:
            attendance_by_type = (
                chart_source.groupby("event_type")["attended_bool"]
                .sum()
                .reset_index()
                .rename(columns={"attended_bool": "attended_count"})
            )

            chart_att = (
                alt.Chart(attendance_by_type)
                .mark_bar(color="#1f77b4")
                .encode(
                    x=alt.X("event_type:N", title="Event Type"),
                    y=alt.Y("attended_count:Q", title="Total Check-ins"),
                    tooltip=["event_type", "attended_count"],
                )
                .properties(height=280)
            )
            st.altair_chart(chart_att, use_container_width=True)
        else:
            st.info("No events match the current filters to show attendance by type.")

    # 2) Registrations by RSVP status (filtered)
    with ch2:
        st.subheader("Registrations by RSVP Status")

        if not chart_source.empty:
            rsvp_counts = (
                chart_source["rsvp_status"]
                .value_counts()
                .reset_index()
            )
            rsvp_counts.columns = ["rsvp_status", "count"]

            chart_rsvp = (
                alt.Chart(rsvp_counts)
                .mark_bar(color="#ff7f0e")
                .encode(
                    x=alt.X("rsvp_status:N", title="RSVP Status"),
                    y=alt.Y("count:Q", title="Number of Registrations"),
                    tooltip=["rsvp_status", "count"],
                )
                .properties(height=280)
            )
            st.altair_chart(chart_rsvp, use_container_width=True)
        else:
            st.info("No registrations available for the current filters.")

    st.markdown("---")

    # ---------- CRUD LAYOUT ----------
    col_left, col_right = st.columns(2)

    # ===== LEFT: EDIT / DELETE REGISTRATION =====
    with col_left:
        st.subheader("Edit or Delete Registration")

        if df.empty:
            st.info("No registration records found.")
        else:
            reg_ids = df["registration_id"].tolist()
            selected_reg = st.selectbox(
                "Select Registration ID",
                options=reg_ids,
                format_func=lambda x: f"Registration #{x}",
            )

            row = df[df["registration_id"] == selected_reg].iloc[0]

            with st.form("edit_event_form"):
                event_id = st.number_input(
                    "Event ID",
                    min_value=1,
                    value=int(row["event_id"]),
                    step=1,
                )
                event_name = st.text_input(
                    "Event Name", value=row["event_name"]
                )
                event_type = st.text_input(
                    "Event Type", value=row["event_type"]
                )
                event_date = st.text_input(
                    "Event Date", value=str(row["event_date"]),
                    help="Stored as text (e.g., 2024-06-24).",
                )
                city = st.text_input("City", value=row["city"])
                alumni_id = st.number_input(
                    "Alumni ID",
                    min_value=1,
                    value=int(row["alumni_id"]),
                    step=1,
                )
                rsvp_status = st.text_input(
                    "RSVP Status", value=row["rsvp_status"]
                )
                invite_sent_date = st.text_input(
                    "Invite Sent Date", value=str(row["invite_sent_date"])
                )
                registration_date = st.text_input(
                    "Registration Date", value=str(row["registration_date"])
                )
                attended_val = st.checkbox(
                    "Attended?",
                    value=str(row["attended"]).lower() == "true",
                )
                check_in_time = st.text_input(
                    "Check-in Time", value=str(row["check_in_time"])
                )
                channel = st.text_input(
                    "Channel", value=row["channel"]
                )
                feedback_score = st.number_input(
                    "Feedback Score (1–5)",
                    min_value=1,
                    max_value=5,
                    value=int(row["feedback_score"])
                    if "feedback_score" in row and pd.notna(row["feedback_score"])
                    else 4,
                    step=1,
                )

                c_upd, c_del = st.columns(2)
                update_btn = c_upd.form_submit_button("💾 Save changes")
                delete_btn = c_del.form_submit_button("🗑️ Delete registration", type="secondary")

            if update_btn:
                idx = df.index[df["registration_id"] == selected_reg][0]

                df.loc[idx, "event_id"] = int(event_id)
                df.loc[idx, "event_name"] = event_name
                df.loc[idx, "event_type"] = event_type
                df.loc[idx, "event_date"] = event_date
                df.loc[idx, "city"] = city
                df.loc[idx, "alumni_id"] = int(alumni_id)
                df.loc[idx, "rsvp_status"] = rsvp_status
                df.loc[idx, "invite_sent_date"] = invite_sent_date
                df.loc[idx, "registration_date"] = registration_date
                df.loc[idx, "attended"] = bool(attended_val)
                df.loc[idx, "check_in_time"] = check_in_time
                df.loc[idx, "channel"] = channel
                df.loc[idx, "feedback_score"] = int(feedback_score)

                st.session_state["events_df"] = df
                _save_events(df)

            if delete_btn:
                df = df[df["registration_id"] != selected_reg].reset_index(drop=True)
                st.session_state["events_df"] = df
                _save_events(df)
                st.warning(f"🗑️ Registration ID {selected_reg} deleted.")
                st.experimental_rerun()

    # ===== RIGHT: CREATE NEW REGISTRATION =====
    with col_right:
        st.subheader("Add New Registration")

        with st.form("create_event_form"):
            next_id = int(df["registration_id"].max()) + 1 if not df.empty else 1
            st.text(f"Next Registration ID: {next_id}")

            new_event_id = st.number_input(
                "Event ID", min_value=1, value=1, step=1
            )
            new_event_name = st.text_input("Event Name", value="New Event")
            new_event_type = st.text_input("Event Type", value="Workshop")
            new_event_date = st.text_input(
                "Event Date", value="2025-01-01",
                help="Format as YYYY-MM-DD or MM/DD/YYYY.",
            )
            new_city = st.text_input("City", value="St. Louis")
            new_alumni_id = st.number_input(
                "Alumni ID", min_value=1, value=100, step=1
            )
            new_rsvp_status = st.text_input("RSVP Status", value="Going")
            new_invite_sent_date = st.text_input(
                "Invite Sent Date", value="2024-12-01"
            )
            new_registration_date = st.text_input(
                "Registration Date", value="2024-12-05"
            )
            new_attended = st.checkbox("Attended?", value=False)
            new_check_in_time = st.text_input("Check-in Time", value="")
            new_channel = st.text_input("Channel", value="Email")
            new_feedback_score = st.number_input(
                "Feedback Score (1–5)",
                min_value=1,
                max_value=5,
                value=4,
                step=1,
            )

            create_btn = st.form_submit_button("➕ Add registration")

        if create_btn:
            new_row = {
                "registration_id": next_id,
                "event_id": int(new_event_id),
                "event_name": new_event_name,
                "event_type": new_event_type,
                "event_date": new_event_date,
                "city": new_city,
                "alumni_id": int(new_alumni_id),
                "rsvp_status": new_rsvp_status,
                "invite_sent_date": new_invite_sent_date,
                "registration_date": new_registration_date,
                "attended": bool(new_attended),
                "check_in_time": new_check_in_time,
                "channel": new_channel,
                "feedback_score": int(new_feedback_score),
            }

            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            st.session_state["events_df"] = df
            _save_events(df)
            st.success(f"✅ New registration created with ID {next_id}.")