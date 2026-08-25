import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if present
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Config:
    DATABASE_PATH = BASE_DIR / "data" / "deal_radar.db"
    EXPORTS_DIR = BASE_DIR / "data" / "exports"
    PRODUCTS_FILE = BASE_DIR / "products.json"
    
    # Webhooks
    DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
    
    # Browser Settings
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
    USER_AGENT = os.getenv(
        "USER_AGENT",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    )
    REQUEST_TIMEOUT_SEC = int(os.getenv("REQUEST_TIMEOUT_SEC", "30"))
    
    # Rate Limiting & Delays (Seconds)
    MIN_DELAY = float(os.getenv("MIN_DELAY", "2.0"))
    MAX_DELAY = float(os.getenv("MAX_DELAY", "5.0"))

Config.EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
