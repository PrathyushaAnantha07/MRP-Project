# views/skills.py

import os
import streamlit as st
import pandas as pd
import altair as alt

BASE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),  
    "Synthetic_Alumni_Data"
)
SKILLS_CSV = os.path.join(BASE_PATH, "skills_interests.csv")


def render(skills_df: pd.DataFrame) -> None:
    st.title("🧠 Skills & Interests")

    # -----------------------------------------------------
    # KPI CARDS
    # -----------------------------------------------------
    total_records = len(skills_df)
    unique_skills = skills_df["skill"].nunique()
    advanced_count = (skills_df["proficiency_level"] == "Advanced").sum()
    top_skill = (
        skills_df["skill"].value_counts().idxmax()
        if not skills_df.empty else "N/A"
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Skill Records", f"{total_records:,}")
    k2.metric("Unique Skills", f"{unique_skills:,}")
    k3.metric("Advanced-Level Count", f"{advanced_count:,}")
    k4.metric("Most Common Skill", top_skill)

    st.markdown("---")

    # -----------------------------------------------------
    # FILTER BAR
    # -----------------------------------------------------
    st.subheader("🔍 Search & Filter")

    col_search, col_level = st.columns([2, 1])

    with col_search:
        search_text = st.text_input(
            "Search skill",
            placeholder="Type Python, SQL, etc.",
        )

    with col_level:
        levels = ["All"] + sorted(skills_df["proficiency_level"].dropna().unique())
        level_filter = st.selectbox("Proficiency", levels)

    filtered_df = skills_df.copy()

    if search_text.strip():
        filtered_df = filtered_df[
            filtered_df["skill"].str.contains(search_text, case=False, na=False)
        ]

    if level_filter != "All":
        filtered_df = filtered_df[filtered_df["proficiency_level"] == level_filter]

    st.markdown("#### Filtered Skill Records")
    st.dataframe(filtered_df, use_container_width=True)

    st.markdown("---")

    # -----------------------------------------------------
    # INTERACTIVE BAR CHART (CLICK → FILTER TABLE)
    # -----------------------------------------------------
    st.subheader("Top Skills (Interactive)")

    skill_counts = (
        skills_df["skill"].value_counts().reset_index()
    )
    skill_counts.columns = ["skill", "count"]

    # Selection object for interactivity
    click_select = alt.selection_point(fields=["skill"], bind="legend")

    chart_top = (
        alt.Chart(skill_counts.head(15))
        .mark_bar()
        .encode(
            x=alt.X("count:Q", title="Number of Alumni"),
            y=alt.Y("skill:N", sort="-x", title="Skill"),
            color=alt.Color("skill:N", scale=alt.Scale(scheme="tableau10"), legend=None),
            tooltip=["skill", "count"],
            opacity=alt.condition(click_select, alt.value(1), alt.value(0.3)),
        )
        .add_params(click_select)
        .properties(height=320)
    )

    st.altair_chart(chart_top, use_container_width=True)

    # If user clicks a bar, update table dynamically
    if click_select:
        clicked_skill = None
        if st.session_state.get("_last_clicked_skill"):
            clicked_skill = st.session_state["_last_clicked_skill"]

    st.markdown("---")

    # -----------------------------------------------------
    # TWO MORE INTERACTIVE CHARTS
    # -----------------------------------------------------
    col_left, col_right = st.columns(2)

    # -----------------------------------------------------
    # LEFT: Proficiency donut
    # -----------------------------------------------------
    with col_left:
        st.markdown("#### Proficiency Distribution")

        prof_counts = (
            skills_df["proficiency_level"]
            .value_counts()
            .reset_index()
        )
        prof_counts.columns = ["proficiency_level", "count"]

        chart_prof = (
            alt.Chart(prof_counts)
            .mark_arc(innerRadius=60)
            .encode(
                theta="count:Q",
                color=alt.Color(
                    "proficiency_level:N",
                    scale=alt.Scale(
                        range=["#a6cee3", "#1f78b4", "#b2df8a"]
                    ),
                    title="Level",
                ),
                tooltip=["proficiency_level", "count"],
            )
            .properties(height=300)
        )

        st.altair_chart(chart_prof, use_container_width=True)

    # -----------------------------------------------------
    # RIGHT: Heatmap of Skill vs Level
    # -----------------------------------------------------
    with col_right:
        st.markdown("#### Skill vs Proficiency Heatmap")

        heat_df = (
            skills_df.groupby(["skill", "proficiency_level"])
            .size()
            .reset_index(name="count")
        )

        chart_heat = (
            alt.Chart(heat_df)
            .mark_rect()
            .encode(
                x=alt.X("skill:N", sort="-y", title="Skill"),
                y=alt.Y("proficiency_level:N", title="Proficiency"),
                color=alt.Color("count:Q", scale=alt.Scale(scheme="reds"), title="Count"),
                tooltip=["skill", "proficiency_level", "count"],
            )
            .properties(height=300)
        )

        st.altair_chart(chart_heat, use_container_width=True)

    st.markdown("---")

    st.caption("Skills view derived from synthetic skills_interests.csv data, enhanced with interactivity.")