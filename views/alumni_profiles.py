# views/alumni_profiles.py

import streamlit as st
import pandas as pd
import os

# ✅ Absolute base path to your datasets
BASE_PATH = "/Users/saisrivatsat/Downloads/UDownloads/Hruthik #SLU/MRP/Synthetic_Alumni_Data"
DATA_PATH = os.path.join(BASE_PATH, "alumni_profiles.csv")


def _save_alumni(df: pd.DataFrame):
    """Save alumni dataframe back to CSV."""
    df.to_csv(DATA_PATH, index=False)
    st.success("✅ Changes saved successfully to alumni_profiles.csv")


def render(alumni_df: pd.DataFrame):
    st.title("👥 Alumni Profiles")

    # Keep a working copy in session_state so edits persist while app is running
    if "alumni_df" not in st.session_state:
        st.session_state["alumni_df"] = alumni_df.copy()

    df = st.session_state["alumni_df"]

    st.markdown(
        """
        This page lets an **admin** browse, search, filter, add, update,
        and delete alumni records. It behaves like a simple CRM for recent graduates.
        """
    )

    st.markdown("---")

    # ----------------- SEARCH & FILTER -----------------
    st.subheader("Browse & Search Alumni")

    # Default filtered_df is the whole df
    filtered_df = df.copy()

    with st.expander("Search and filter alumni records", expanded=True):
        # Text search
        search_text = st.text_input(
            "Search by name, email, city, or program",
            placeholder="Type part of a name, email, city, or program...",
        )

        # Filters
        fcol1, fcol2, fcol3 = st.columns(3)

        with fcol1:
            grad_years = sorted(df["grad_year"].unique().tolist())
            selected_years = st.multiselect(
                "Filter by graduation year", grad_years, default=[]
            )

        with fcol2:
            countries = sorted(df["country"].unique().tolist())
            selected_countries = st.multiselect(
                "Filter by country", countries, default=[]
            )

        with fcol3:
            emp_statuses = sorted(df["employment_status"].unique().tolist())
            selected_statuses = st.multiselect(
                "Filter by employment status", emp_statuses, default=[]
            )

        # Apply text search
        if search_text:
            s = search_text.lower()
            mask = (
                df["first_name"].str.lower().str.contains(s, na=False)
                | df["last_name"].str.lower().str.contains(s, na=False)
                | df["email"].str.lower().str.contains(s, na=False)
                | df["city"].str.lower().str.contains(s, na=False)
                | df["program"].str.lower().str.contains(s, na=False)
            )
            filtered_df = filtered_df[mask]

        # Apply grad year filter
        if selected_years:
            filtered_df = filtered_df[filtered_df["grad_year"].isin(selected_years)]

        # Apply country filter
        if selected_countries:
            filtered_df = filtered_df[filtered_df["country"].isin(selected_countries)]

        # Apply employment status filter
        if selected_statuses:
            filtered_df = filtered_df[filtered_df["employment_status"].isin(selected_statuses)]

    # Show filtered results
    st.write(
        f"Showing **{len(filtered_df)}** of **{len(df)}** alumni matching current filters."
    )
    st.dataframe(filtered_df.head(100), use_container_width=True)

    st.markdown("---")

    left_col, right_col = st.columns(2)

    # ----------------- UPDATE / DELETE -----------------
    with left_col:
        st.subheader("Edit or Delete Alumni")

        if df.empty:
            st.info("No alumni records found.")
        else:
            alumni_ids = df["alumni_id"].tolist()
            selected_id = st.selectbox(
                "Select Alumni ID to edit",
                options=alumni_ids,
                format_func=lambda x: f"ID {x}",
            )

            row = df[df["alumni_id"] == selected_id].iloc[0]

            with st.form("edit_alumni_form"):
                first_name = st.text_input("First name", row["first_name"])
                last_name = st.text_input("Last name", row["last_name"])
                email = st.text_input("Email", row["email"])
                grad_year = st.number_input(
                    "Graduation year",
                    min_value=1980,
                    max_value=2035,
                    value=int(row["grad_year"]),
                )
                program = st.text_input("Program", row["program"])
                city = st.text_input("City", row["city"])
                country = st.text_input("Country", row["country"])
                employment_status = st.selectbox(
                    "Employment status",
                    ["Employed", "Seeking", "Student", "Other"],
                    index=(
                        ["Employed", "Seeking", "Student", "Other"].index(
                            row["employment_status"]
                        )
                        if row["employment_status"]
                        in ["Employed", "Seeking", "Student", "Other"]
                        else 3
                    ),
                )
                experience_years = st.number_input(
                    "Years of experience",
                    min_value=0.0,
                    max_value=50.0,
                    value=float(row["experience_years"]),
                    step=0.5,
                )

                col_update, col_delete = st.columns(2)
                update_btn = col_update.form_submit_button("💾 Save changes")
                delete_btn = col_delete.form_submit_button(
                    "🗑️ Delete alumni", type="secondary"
                )

            if update_btn:
                idx = df.index[df["alumni_id"] == selected_id][0]
                df.loc[idx, "first_name"] = first_name
                df.loc[idx, "last_name"] = last_name
                df.loc[idx, "email"] = email
                df.loc[idx, "grad_year"] = int(grad_year)
                df.loc[idx, "program"] = program
                df.loc[idx, "city"] = city
                df.loc[idx, "country"] = country
                df.loc[idx, "employment_status"] = employment_status
                df.loc[idx, "experience_years"] = float(experience_years)

                st.session_state["alumni_df"] = df
                _save_alumni(df)

            if delete_btn:
                df = df[df["alumni_id"] != selected_id].reset_index(drop=True)
                st.session_state["alumni_df"] = df
                _save_alumni(df)
                st.warning(f"🗑️ Alumni ID {selected_id} deleted successfully.")
                st.experimental_rerun()

    # ----------------- CREATE NEW -----------------
    with right_col:
        st.subheader("Add New Alumni")

        with st.form("create_alumni_form"):
            next_id = int(df["alumni_id"].max()) + 1 if not df.empty else 1
            st.text(f"Next Alumni ID: {next_id}")

            new_first_name = st.text_input("First name")
            new_last_name = st.text_input("Last name")
            new_email = st.text_input("Email")
            new_grad_year = st.number_input(
                "Graduation year", min_value=1980, max_value=2035, value=2025
            )
            new_program = st.text_input("Program")
            new_city = st.text_input("City")
            new_country = st.text_input("Country")
            new_employment_status = st.selectbox(
                "Employment status", ["Employed", "Seeking", "Student", "Other"]
            )
            new_experience_years = st.number_input(
                "Years of experience",
                min_value=0.0,
                max_value=50.0,
                value=0.0,
                step=0.5,
            )

            create_btn = st.form_submit_button("➕ Add alumni")

        if create_btn:
            if not new_first_name or not new_last_name or not new_email:
                st.error("⚠️ First name, last name, and email are required.")
            else:
                new_row = {
                    "alumni_id": next_id,
                    "first_name": new_first_name,
                    "last_name": new_last_name,
                    "email": new_email,
                    "grad_year": int(new_grad_year),
                    "program": new_program,
                    "city": new_city,
                    "country": new_country,
                    "employment_status": new_employment_status,
                    "experience_years": float(new_experience_years),
                }
                df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                st.session_state["alumni_df"] = df
                _save_alumni(df)
                st.success(f"✅ New alumni added successfully with ID {next_id}.")