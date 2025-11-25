import streamlit as st
import time
from data_loader import load_data
from views import dashboard, alumni_profiles, mentorship, events, jobs, messages, skills

# ---------- BASIC CONFIG ----------
st.set_page_config(
    page_title="Alumni Engagement Platform",
    page_icon="🎓",
    layout="wide",
)

# ---------- GLOBAL STYLE ----------
st.markdown(
    """
    <style>
    /* Sidebar base styling */
    [data-testid="stSidebar"] {
        background-color: #f9f9f9;
        border-right: 1px solid #ddd;
        padding-top: 0.5rem !important;
        padding-bottom: 0.5rem !important;
    }

    /* Reduce extra spacing inside the sidebar container */
    [data-testid="stSidebar"] > div:first-child {
        padding-top: 0.25rem;
        padding-bottom: 0.25rem;
    }

    /* Sidebar buttons */
    [data-testid="stSidebar"] button {
        border-radius: 8px !important;
        margin-bottom: 0.35rem !important;
        transition: all 0.15s ease-in-out;
        font-weight: 500;
        background-color: #f0f2f6;
        color: #111827;
    }

    /* Hover effect for sidebar buttons */
    [data-testid="stSidebar"] button:hover {
        background-color: #e0e7ff !important;
        transform: translateY(-1px);
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.15);
    }

    /* Make header text in sidebar blue */
    [data-testid="stSidebar"] h2 {
        color: #1f77b4;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- NAV ITEMS ----------
NAV_ITEMS = [
    ("Dashboard", "🏠 Dashboard"),
    ("Alumni Profiles", "👥 Alumni Profiles"),
    ("Mentorship", "🤝 Mentorship"),
    ("Events", "📅 Events"),
    ("Job Applications", "💼 Job Applications"),
    ("Messages", "✉️ Messages"),
    ("Skills", "🧠 Skills"),
]


# ---------- DATA HANDLING ----------
def ensure_data():
    """
    Load all CSVs into session_state if they are missing
    or marked as stale.
    """
    if (
        "alumni_df" not in st.session_state
        or st.session_state.get("data_stale", False)
    ):
        alumni_df, skills_df, mentor_df, events_df, jobs_df, msgs_df = load_data()
        st.session_state["alumni_df"] = alumni_df
        st.session_state["skills_df"] = skills_df
        st.session_state["mentor_df"] = mentor_df
        st.session_state["events_df"] = events_df
        st.session_state["jobs_df"] = jobs_df
        st.session_state["msgs_df"] = msgs_df
        st.session_state["data_stale"] = False


# ---------- LOGIN PAGE ----------
def show_login():
    # Initialize flag
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    # Container styling
    st.markdown(
        """
        <style>
        /* Full-page background image */
        [data-testid="stAppViewContainer"] {
            background-image: url("https://miro.medium.com/v2/resize:fit:2000/1*r3fzgkCynPkCF0c_3LW3Dw.jpeg");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }

        /* Center the content a bit down the page */
        .main .block-container {
            max-width: 780px;
            margin: 10vh auto 4vh auto;
            text-align: center;
        }

        /* Card style for the login form */
        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.90);
            border-radius: 18px;
            padding: 28px 32px 22px 32px;
            box-shadow: 0 18px 40px rgba(0, 0, 0, 0.20);
            backdrop-filter: blur(6px);
        }

        /* Title + subtitle spacing */
        .login-title {
            font-size: 30px;
            font-weight: 700;
            margin-bottom: 4px;
            color: #111827;
            padding: 8px 16px;
            background: rgba(255, 255, 255, 0.7);
            border-radius: 10px;
            display: inline-block;
            text-align: center;
        }
        .login-subtitle {
            font-size: 14px;
            color: #111827;
            margin-bottom: 22px;
            padding: 6px 14px;
            background: rgba(255, 255, 255, 0.7);
            border-radius: 10px;
            display: inline-block;
            text-align: center;
        }
        .badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 11px;
            background: rgba(255, 255, 255, 0.7);
            color: #1f77b4;
            margin-bottom: 10px;
            text-align: center;
        }
        .login-label {
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 12px;
            color: white;
            background: rgba(0, 0, 0, 0.5);
            padding: 8px 14px;
            border-radius: 10px;
            text-align: center;
        }
        .login-caption {
            font-size: 13px;
            color: #555;
            margin-top: 14px;
            padding: 8px 12px;
            background: rgba(240, 240, 240, 0.8);
            border-radius: 8px;
            display: inline-block;
            text-align: center;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<span class="badge">Team 19 · Admin Access</span>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="login-title">🎓 VEDA Alumni Hub</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="login-subtitle">'
        'Sign in to explore recent alumni, mentorships, events, and career outcomes.'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="login-label">Admin Login</div>', unsafe_allow_html=True)

    # The actual login form (styled as a card via CSS above)
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="admin")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        submitted = st.form_submit_button("Sign in")

    if submitted:
        if username == "admin" and password == "veda123":
            st.session_state["logged_in"] = True

            # Confetti-style welcome
            st.balloons()
            msg = st.empty()
            msg.success(f"Welcome, {username}! Loading your dashboard…")
            time.sleep(2)
            msg.empty()

            st.experimental_rerun()
        else:
            st.error("Invalid username or password. Hint: admin / veda123 😉")

    st.markdown(
        '<div class="login-caption">Demo environment · Use <b>admin / veda123</b> to sign in.</div>',
        unsafe_allow_html=True,
    )


# ---------- SIDEBAR NAV ----------
def sidebar_menu():
    # Sidebar header + logo
    st.sidebar.markdown(
        """
        <div style="text-align:center; padding: 0.25rem 0 0.5rem 0;">
            <h2 style="margin-bottom:0; font-size:20px;">VEDA</h2>
            <p style="margin-top:2px; font-size:12px; color:#888;">
                Alumni Engagement Platform
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Logout button right under the header
    if st.sidebar.button("Logout", key="logout_btn", use_container_width=True):
        st.session_state.clear()
        st.experimental_rerun()

    st.sidebar.markdown("<hr>", unsafe_allow_html=True)

    # init default page
    if "page" not in st.session_state:
        st.session_state["page"] = "Dashboard"

    # Navigation buttons
    for key, label in NAV_ITEMS:
        if st.sidebar.button(label, key=key, use_container_width=True):
            st.session_state["page"] = key

    st.sidebar.markdown("<hr>", unsafe_allow_html=True)

    # Refresh data button
    if st.sidebar.button("🔄 Refresh data from CSV", key="refresh_btn", use_container_width=True):
        st.session_state["data_stale"] = True
        st.experimental_rerun()

    st.sidebar.caption("Team 19 · Recent Alumni Focus")


# ---------- MAIN APP ----------
def main():
    # If not logged in, show login page and stop
    if not st.session_state.get("logged_in", False):
        show_login()
        return

    # Make sure our data is loaded
    ensure_data()

    # Sidebar with logo, nav & logout
    sidebar_menu()
    page = st.session_state.get("page", "Dashboard")

    alumni_df = st.session_state["alumni_df"]
    skills_df = st.session_state["skills_df"]
    mentor_df = st.session_state["mentor_df"]
    events_df = st.session_state["events_df"]
    jobs_df = st.session_state["jobs_df"]
    msgs_df = st.session_state["msgs_df"]

    if page == "Dashboard":
        dashboard.render(alumni_df, skills_df, mentor_df, events_df, jobs_df, msgs_df)
    elif page == "Alumni Profiles":
        alumni_profiles.render(alumni_df)
    elif page == "Mentorship":
        mentorship.render(mentor_df)
    elif page == "Events":
        events.render(events_df)
    elif page == "Job Applications":
        jobs.render(jobs_df)
    elif page == "Messages":
        messages.render(msgs_df)
    elif page == "Skills":
        skills.render(skills_df)


if __name__ == "__main__":
    main()