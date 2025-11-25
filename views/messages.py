# views/messages.py

import streamlit as st
import pandas as pd
import altair as alt


def render(msgs_df: pd.DataFrame) -> None:
    st.title("✉️ Messages & Engagement")

    # ---------- CLEANUP ----------
    df = msgs_df.copy()

    # Ensure types
    if "engagement_score" in df.columns:
        df["engagement_score"] = pd.to_numeric(df["engagement_score"], errors="coerce")
    if "responded" in df.columns:
        df["responded"] = df["responded"].astype(bool)
    if "response_type" in df.columns:
        df["response_type"] = df["response_type"].fillna("No Response")

    # ---------- KPIs ----------
    st.markdown("#### 📊 Engagement Summary")

    total_msgs = len(df)
    opened = df["opened_date"].notna().sum() if "opened_date" in df.columns else 0
    clicked = df["clicked_date"].notna().sum() if "clicked_date" in df.columns else 0
    responded = df["responded"].sum() if "responded" in df.columns else 0

    open_rate = (opened / total_msgs * 100) if total_msgs else 0
    click_rate = (clicked / total_msgs * 100) if total_msgs else 0
    response_rate = (responded / total_msgs * 100) if total_msgs else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Messages", f"{total_msgs:,}")
    c2.metric("Open Rate", f"{open_rate:.1f}%")
    c3.metric("Click Rate", f"{click_rate:.1f}%")
    c4.metric("Response Rate", f"{response_rate:.1f}%")

    st.markdown("---")

    # ---------- FILTERS ----------
    st.markdown("#### 🔍 Filters")

    col1, col2, col3, col4 = st.columns([1, 2, 1, 1])

    with col1:
        channel_options = ["All"] + sorted(df["channel"].dropna().unique().tolist())
        channel_filter = st.selectbox("Channel", channel_options)

    with col2:
        subject_search = st.text_input(
            "Search subject",
            value="",
            placeholder="e.g., Job Opportunity, Mentorship",
        )

    with col3:
        resp_options = ["All"] + sorted(df["response_type"].dropna().unique().tolist())
        resp_filter = st.selectbox("Response Type", resp_options)

    with col4:
        responded_only = st.checkbox("Show Responded Only", value=False)

    filtered = df.copy()
    if channel_filter != "All":
        filtered = filtered[filtered["channel"] == channel_filter]
    if subject_search.strip():
        filtered = filtered[
            filtered["subject"]
            .astype(str)
            .str.contains(subject_search.strip(), case=False, na=False)
        ]
    if resp_filter != "All":
        filtered = filtered[filtered["response_type"] == resp_filter]
    if responded_only:
        filtered = filtered[filtered["responded"]]

    # ---------- TABLE ----------
    st.markdown("#### 🧾 Message Records")

    preferred_order = [
        "message_id",
        "sent_date",
        "channel",
        "campaign_type",
        "subject",
        "opened_date",
        "clicked_date",
        "responded",
        "response_type",
        "response_time_hrs",
        "engagement_score",
        "alumni_id",
    ]
    cols = [c for c in preferred_order if c in filtered.columns]
    table_df = filtered[cols].rename(
        columns={
            "sent_date": "Sent",
            "opened_date": "Opened",
            "clicked_date": "Clicked",
            "response_time_hrs": "Response (hrs)",
            "engagement_score": "Engagement",
        }
    )

    st.dataframe(table_df, use_container_width=True, height=360)

    st.markdown("---")

    # ---------- CHARTS ----------
    st.markdown("#### 📈 Engagement Insights")
    colA, colB = st.columns(2)

    # --- Chart 1: Average engagement by channel (colorful columns) ---
    with colA:
        st.markdown("### 🌈 Avg Engagement by Channel")

        if "engagement_score" in df.columns and df["engagement_score"].notna().any():
            channel_summary = (
                df.groupby("channel")
                .agg(
                    messages_sent=("message_id", "count"),
                    avg_engagement=("engagement_score", "mean"),
                )
                .reset_index()
            )
            channel_summary["avg_engagement"] = channel_summary[
                "avg_engagement"
            ].round(1)

            chart_channel = (
                alt.Chart(channel_summary)
                .mark_bar(size=50, cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
                .encode(
                    x=alt.X("channel:N", title="Channel"),
                    y=alt.Y("avg_engagement:Q", title="Avg Engagement Score"),
                    color=alt.Color(
                        "channel:N",
                        scale=alt.Scale(
                            range=[
                                "#4C78A8",
                                "#F58518",
                                "#E45756",
                                "#72B7B2",
                                "#54A24B",
                                "#EECA3B",
                            ]
                        ),
                        legend=None,
                    ),
                    tooltip=["channel", "messages_sent", "avg_engagement"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_channel, use_container_width=True)
        else:
            st.info("No engagement scores available to chart.")

    # --- Chart 2: Response types by channel (stacked area chart) ---
    with colB:
        st.markdown("### 💬 Response Type Trends by Channel")

        if "response_type" in df.columns:
            resp_dist = (
                df.groupby(["channel", "response_type"])
                .size()
                .reset_index(name="count")
            )

            chart_resp = (
                alt.Chart(resp_dist)
                .mark_area(opacity=0.8)
                .encode(
                    x=alt.X("channel:N", title="Channel"),
                    y=alt.Y("count:Q", title="Responses"),
                    color=alt.Color(
                        "response_type:N",
                        title="Response Type",
                        scale=alt.Scale(
                            range=[
                                "#A05195",
                                "#D45087",
                                "#F95D6A",
                                "#FF7C43",
                                "#FFA600",
                            ]
                        ),
                    ),
                    tooltip=["channel", "response_type", "count"],
                )
                .properties(height=300)
            )
            st.altair_chart(chart_resp, use_container_width=True)
        else:
            st.info("No response_type column to visualize.")

    # --- Chart 3: Time series (optional, full width) ---
    st.markdown("### 🕒 Engagement Over Time")

    if "sent_date" in df.columns and "engagement_score" in df.columns:
        df["sent_date"] = pd.to_datetime(df["sent_date"], errors="coerce")
        daily = (
            df.groupby("sent_date")["engagement_score"].mean().reset_index()
        )

        chart_time = (
            alt.Chart(daily)
            .mark_line(point=True, color="#2E86AB")
            .encode(
                x=alt.X("sent_date:T", title="Date"),
                y=alt.Y("engagement_score:Q", title="Avg Engagement Score"),
                tooltip=["sent_date", "engagement_score"],
            )
            .properties(height=300)
        )
        st.altair_chart(chart_time, use_container_width=True)
    else:
        st.info("No time-based data available for trend visualization.")

    st.caption("Messages view powered by synthetic messages_engagement.csv data.")