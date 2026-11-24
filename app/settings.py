import os
from pathlib import Path

APP_VERSION = os.environ.get("APP_VERSION", "dev")
DOWNLOADS_DIR = Path(os.environ.get("DOWNLOADS_DIR", "/downloads"))
