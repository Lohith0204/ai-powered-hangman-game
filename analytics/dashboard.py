import os
import sys
import streamlit as st
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Ensure analytics/ is on the path when running from repo root
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from queries import get_supabase, fetch_games_data, fetch_guesses_data
import charts

st.set_page_config(page_title="Hangman Analytics", page_icon="📈", layout="wide")

# -- Password Protection --
def check_password():
    """Returns True if the user had the correct password."""
    try:
        expected_password = st.secrets.get("DASHBOARD_PASSWORD", os.environ.get("DASHBOARD_PASSWORD"))
    except Exception:
        expected_password = os.environ.get("DASHBOARD_PASSWORD")
    if not expected_password:
        st.error("DASHBOARD_PASSWORD not configured in secrets or environment.")
        return False

    def password_entered():
        if st.session_state["password"] == expected_password:
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # don't store password
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("Password", type="password", on_change=password_entered, key="password")
        st.error("😕 Password incorrect")
        return False
    else:
        return True

if not check_password():
    st.stop()  # Do not continue if check_password is False.

# -- Main Dashboard --
st.title("📈 AI Hangman Business Analytics")

# Auto-refresh every 10 seconds (10000 milliseconds)
# Note: Requires `streamlit-autorefresh` package in requirements.
# If not available, we use standard logic or st.button.
try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=10000, limit=None, key="data_refresh")
except ImportError:
    st.info("Install 'streamlit-autorefresh' for auto-refresh, or refresh manually.")
    if st.button("Refresh Data"):
        st.rerun()

supabase = get_supabase()

with st.spinner("Fetching latest data..."):
    games_df = fetch_games_data(supabase)
    guesses_df = fetch_guesses_data(supabase)

# -- Overview Metrics --
if not games_df.empty:
    st.header("Overview Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    total_games = len(games_df)
    
    finished_games = games_df[games_df['result'].notna()]
    wins = len(finished_games[finished_games['result'] == 'win'])
    win_rate = (wins / len(finished_games) * 100) if len(finished_games) > 0 else 0
    
    avg_attempts = games_df['attempts_used'].mean()
    
    # Games today
    games_df['date'] = pd.to_datetime(games_df['started_at']).dt.date
    today = datetime.utcnow().date()
    games_today = len(games_df[games_df['date'] == today])
    
    col1.metric("Total Games Played", f"{total_games}")
    col2.metric("Aggregate Win Rate", f"{win_rate:.1f}%")
    col3.metric("Avg Attempts Used", f"{avg_attempts:.1f}")
    col4.metric("Games Today", f"{games_today}")

st.divider()

# -- Layout Charts --
if not games_df.empty:
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("Difficulty Analysis")
        charts.plot_win_rate_by_difficulty(games_df)
        charts.plot_attempts_distribution(games_df)
        
    with col_right:
        st.subheader("Player & Time Trends")
        charts.plot_games_over_time(games_df)
        
        st.subheader("Letter Behavior")
        charts.plot_letter_behavior(guesses_df)
else:
    st.info("Waiting for game data to render charts...")
