import os
import logging
from supabase import create_client, Client
from dotenv import load_dotenv

# Load env variables from .env
load_dotenv()

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

url: str = os.environ.get("SUPABASE_URL", "")
key: str = os.environ.get("SUPABASE_SECRET_KEY", "")

# Initialize Supabase client
if url and key:
    supabase: Client = create_client(url, key)
else:
    logger.warning("Supabase URL or Key not found in environment variables.")
    supabase = None

def get_db():
    """Returns the initialized supabase client."""
    if not supabase:
        logger.error("Database connection not initialized.")
        raise Exception("Database connection not initialized.")
    return supabase
