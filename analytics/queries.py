import os
import pandas as pd
import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables for local testing
load_dotenv()

@st.cache_resource
def get_supabase() -> Client:
    try:
        url = st.secrets.get("SUPABASE_URL", os.environ.get("SUPABASE_URL"))
        key = st.secrets.get("SUPABASE_SECRET_KEY", os.environ.get("SUPABASE_SECRET_KEY"))
    except Exception:
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_SECRET_KEY")
        
    if not url or not key:
        st.error("Missing Supabase credentials in Streamlit secrets or env.")
        st.stop()
    return create_client(url, key)

def fetch_games_data(supabase: Client) -> pd.DataFrame:
    try:
        # In production, we might limit rows. For now, fetch all.
        res = supabase.table("games").select("*").execute()
        return pd.DataFrame(res.data)
    except Exception as e:
        st.error(f"Error fetching games data: {e}")
        return pd.DataFrame()

def fetch_guesses_data(supabase: Client) -> pd.DataFrame:
    try:
        res = supabase.table("guesses").select("*").execute()
        return pd.DataFrame(res.data)
    except Exception as e:
        st.error(f"Error fetching guesses data: {e}")
        return pd.DataFrame()
