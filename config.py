import os

MODEL = "llama3.2:3b"
TIMEZONE = None
NUM_CTX = 3072

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.expanduser("~/.config/soldat-ai-agent")
os.makedirs(CONFIG_DIR, exist_ok=True)
PROFILE_FILE = os.path.join(CONFIG_DIR, "profile.json")

GAME_KEYWORDS = {
    "steamapps/common",
    "cs2",
    "eldenring.exe",
    "cyberpunk2077.exe",
    "valheim.x86_64",
    "rocketleague.exe",
    "minecraft",
}

