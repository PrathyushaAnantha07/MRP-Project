# views/mentorship.py

import streamlit as st
import pandas as pd
import os

# ✅ Path to your CSV
BASE_PATH = "/Users/saisrivatsat/Downloads/UDownloads/Hruthik #SLU/MRP/Synthetic_Alumni_Data"
DATA_PATH = os.path.join(BASE_PATH, "mentorship.csv")


def _save_mentorship(df: pd.DataFrame):
    """Persist mentorship data back to CSV."""
    df.to_csv(DATA_PATH, index=False)
    st.success("✅ Changes saved to mentorship.csv")


def render(mentor_df: pd.DataFrame):
    st.title("🤝 Mentorship Matches")

    # Keep editable copy in session_state
    if "mentor_df" not in st.session_state:
        st.session_state["mentor_df"] = mentor_df.copy()

    df = st.session_state["mentor_df"]

    # ---------- SUMMARY CARDS ----------
    total_matches = len(df)
    active_matches = df[df["status"] == "Active"].shape[0]
    avg_satisfaction = df["satisfaction_score"].mean()

    s1, s2, s3 = st.columns(3)
    with s1:
        st.metric("Total Matches", f"{total_matches:,}")
    with s2:
        st.metric("Active", f"{active_matches:,}")
    with s3:
        st.metric("Avg Satisfaction", f"{avg_satisfaction:.2f}")

    st.markdown("---")

    # ---------- SEARCH + FILTER ----------
    st.subheader("Browse & Filter Mentorships")

    filtered_df = df.copy()

    with st.expander("Search and filter mentorship records", expanded=True):
        # search
        search_text = st.text_input(
            "Search by mentor/mentee ID, focus area, or match source",
            placeholder="e.g., 483, Python, Career Center…",
        )

        fcol1, fcol2, fcol3 = st.columns(3)
        with fcol1:
            focus_areas = sorted(df["focus_area"].dropna().unique().tolist())
            focus_filter = st.selectbox(
                "Focus Area", ["All"] + focus_areas, index=0
            )
        with fcol2:
            statuses = sorted(df["status"].dropna().unique().tolist())
            status_filter = st.selectbox(
                "Status", ["All"] + statuses, index=0
            )
        with fcol3:
            sources = sorted(df["match_source"].dropna().unique().tolist())
            source_filter = st.selectbox(
                "Match Source", ["All"] + sources, index=0
            )

        # Apply search
        if search_text:
            s = search_text.lower()
            mask = (
                df["mentor_id"].astype(str).str.contains(s, na=False)
                | df["mentee_id"].astype(str).str.contains(s, na=False)
                | df["focus_area"].astype(str).str.lower().str.contains(s, na=False)
                | df["match_source"].astype(str).str.lower().str.contains(s, na=False)
            )
            filtered_df = filtered_df[mask]

        # Apply filters
        if focus_filter != "All":
            filtered_df = filtered_df[filtered_df["focus_area"] == focus_filter]
        if status_filter != "All":
            filtered_df = filtered_df[filtered_df["status"] == status_filter]
        if source_filter != "All":
            filtered_df = filtered_df[filtered_df["match_source"] == source_filter]

    st.write(
        f"Showing **{len(filtered_df)}** of **{len(df)}** mentorship records."
    )
    st.dataframe(filtered_df.head(100), use_container_width=True)

    st.markdown("---")

    # ---------- CRUD LAYOUT ----------
    col_left, col_right = st.columns(2)

    # ===== LEFT: EDIT / DELETE =====
    with col_left:
        st.subheader("Edit or Delete Match")

        if df.empty:
            st.info("No mentorship records found.")
        else:
            mentorship_ids = df["mentorship_id"].tolist()
            selected_id = st.selectbox(
                "Select Mentorship ID to edit",
                options=mentorship_ids,
                format_func=lambda x: f"Match #{x}",
            )

            row = df[df["mentorship_id"] == selected_id].iloc[0]

            with st.form("edit_mentorship_form"):
                mentor_id = st.number_input(
                    "Mentor ID",
                    min_value=1,
                    value=int(row["mentor_id"]),
                    step=1,
                )
                mentee_id = st.number_input(
                    "Mentee ID",
                    min_value=1,
                    value=int(row["mentee_id"]),
                    step=1,
                )
                match_date = st.text_input(
                    "Match Date",
                    value=str(row["match_date"]),
                    help="Stored as text (e.g., 2025-01-24 or 01/24/2025).",
                )
                status = st.selectbox(
                    "Status",
                    ["Active", "Pending", "Declined", "Completed"],
                    index=(
                        ["Active", "Pending", "Declined", "Completed"].index(row["status"])
                        if row["status"] in ["Active", "Pending", "Declined", "Completed"]
                        else 0
                    ),
                )
                sessions_count = st.number_input(
                    "Sessions Count",
                    min_value=0,
                    value=int(row["sessions_count"]),
                    step=1,
                )
                last_session_date = st.text_input(
                    "Last Session Date",
                    value=str(row["last_session_date"]),
                    help="Leave blank if none.",
                )
                match_source = st.text_input(
                    "Match Source", value=row["match_source"]
                )
                focus_area = st.text_input(
                    "Focus Area", value=row["focus_area"]
                )
                satisfaction_score = st.number_input(
                    "Satisfaction Score (1–5)",
                    min_value=1,
                    max_value=5,
                    value=int(row["satisfaction_score"]),
                    step=1,
                )

                c_upd, c_del = st.columns(2)
                update_btn = c_upd.form_submit_button("💾 Save changes")
                delete_btn = c_del.form_submit_button(
                    "🗑️ Delete match", type="secondary"
                )

            if update_btn:
                idx = df.index[df["mentorship_id"] == selected_id][0]
                df.loc[idx, "mentor_id"] = int(mentor_id)
                df.loc[idx, "mentee_id"] = int(mentee_id)
                df.loc[idx, "match_date"] = match_date
                df.loc[idx, "status"] = status
                df.loc[idx, "sessions_count"] = int(sessions_count)
                df.loc[idx, "last_session_date"] = last_session_date
                df.loc[idx, "match_source"] = match_source
                df.loc[idx, "focus_area"] = focus_area
                df.loc[idx, "satisfaction_score"] = int(satisfaction_score)

                st.session_state["mentor_df"] = df
                _save_mentorship(df)

            if delete_btn:
                df = df[df["mentorship_id"] != selected_id].reset_index(drop=True)
                st.session_state["mentor_df"] = df
                _save_mentorship(df)
                st.warning(f"🗑️ Mentorship ID {selected_id} deleted.")
                st.experimental_rerun()

    # ===== RIGHT: CREATE NEW =====
    with col_right:
        st.subheader("Add New Match")

        with st.form("create_mentorship_form"):
            next_id = int(df["mentorship_id"].max()) + 1 if not df.empty else 1
            st.text(f"Next Mentorship ID: {next_id}")

            new_mentor_id = st.number_input(
                "Mentor ID", min_value=1, value=100, step=1
            )
            new_mentee_id = st.number_input(
                "Mentee ID", min_value=1, value=200, step=1
            )
            new_match_date = st.text_input(
                "Match Date",
                value="2025-01-01",
                help="Format as YYYY-MM-DD or MM/DD/YYYY.",
            )
            new_status = st.selectbox(
                "Status", ["Active", "Pending", "Declined", "Completed"], index=0
            )
            new_sessions_count = st.number_input(
                "Sessions Count", min_value=0, value=0, step=1
            )
            new_last_session_date = st.text_input(
                "Last Session Date",
                value="",
                help="Leave blank if not started.",
            )
            new_match_source = st.text_input(
                "Match Source", value="Career Center"
            )
            new_focus_area = st.text_input(
                "Focus Area", value="Python"
            )
            new_satisfaction_score = st.number_input(
                "Satisfaction Score (1–5)",
                min_value=1,
                max_value=5,
                value=4,
                step=1,
            )

            create_btn = st.form_submit_button("➕ Add match")

        if create_btn:
            new_row = {
                "mentorship_id": next_id,
                "mentor_id": int(new_mentor_id),
                "mentee_id": int(new_mentee_id),
                "match_date": new_match_date,
                "status": new_status,
                "sessions_count": int(new_sessions_count),
                "last_session_date": new_last_session_date,
                "match_source": new_match_source,
                "focus_area": new_focus_area,
                "satisfaction_score": int(new_satisfaction_score),
            }
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
            st.session_state["mentor_df"] = df
            _save_mentorship(df)
            st.success(f"✅ New mentorship created with ID {next_id}.")