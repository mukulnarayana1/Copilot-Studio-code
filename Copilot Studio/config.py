import os
from pathlib import Path
from dotenv import load_dotenv

# Enable Windows system certificate store (resolves corporate SSL inspection / Zscaler issues)
try:
    import truststore
    truststore.inject_into_ssl()
except Exception:
    pass

# Load .env file from project root
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

DIRECT_LINE_SECRET = os.getenv("DIRECT_LINE_SECRET", "").strip()
DIRECT_LINE_BASE_URL = os.getenv("DIRECT_LINE_BASE_URL", "https://directline.botframework.com").rstrip("/")
POLL_TIMEOUT_SECONDS = float(os.getenv("POLL_TIMEOUT_SECONDS", "15"))
POLL_INTERVAL_SECONDS = float(os.getenv("POLL_INTERVAL_SECONDS", "1.0"))

# SSL Verification option: True (default), False, or path to a custom CA bundle
ssl_verify_raw = os.getenv("SSL_VERIFY", "true").strip().lower()
if ssl_verify_raw in ("false", "0", "no", "off"):
    SSL_VERIFY: bool | str = False
elif ssl_verify_raw in ("true", "1", "yes", "on"):
    SSL_VERIFY = True
else:
    SSL_VERIFY = os.getenv("SSL_VERIFY", "true").strip()

def validate_config() -> None:
    if not DIRECT_LINE_SECRET or DIRECT_LINE_SECRET == "your_direct_line_secret_here":
        raise ValueError(
            "DIRECT_LINE_SECRET is not configured. "
            "Please add your Direct Line secret to the .env file."
        )
