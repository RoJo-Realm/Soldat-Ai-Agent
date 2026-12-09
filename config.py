import os
from tzlocal import get_localzone_name  # Or simply use None for system local time

MODEL = "llama3.2:3b"
TIMEZONE = None  # None = automatically uses the user's local system clock
NUM_CTX = 3072

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_FILE = os.path.join(BASE_DIR, "profile.json")

GAME_KEYWORDS = {
    "steamapps/common",
    "cs2",
    "eldenring.exe",
    "cyberpunk2077.exe",
    "valheim.x86_64",
    "rocketleague.exe",
    "minecraft",
}

