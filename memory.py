import json
import os
from config import PROFILE_FILE

def load_profile() -> dict:
    if os.path.exists(PROFILE_FILE):
        try:
            with open(PROFILE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {
                    "user_name": data.get("user_name"),
                    "rank": data.get("rank"),
                }
        except Exception:
            pass
    return {"user_name": None, "rank": None}

def save_profile(profile: dict):
    with open(PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)

def ensure_profile(profile: dict, model_name: str) -> str:
    """Prompts for user name and agent rank on first startup, then returns 'Comrade <Name>'."""
    needs_setup = not profile.get("user_name") or not profile.get("rank")

    if needs_setup:
        print(f"Agent ready ({model_name}) | Unranked.\n")
        print("Agent: Reporting in. I currently have no rank.\n")

        if not profile.get("user_name"):
            while True:
                chosen_name = input("What name should I call you, Comrade?: ").strip()
                if chosen_name:
                    if chosen_name.lower().startswith("comrade "):
                        chosen_name = chosen_name[8:].strip()
                    profile["user_name"] = chosen_name
                    save_profile(profile)
                    break

        if not profile.get("rank"):
            while True:
                chosen_rank = input(f"What rank or title should I take, Comrade {profile['user_name']}?: ").strip()
                if chosen_rank:
                    profile["rank"] = chosen_rank
                    save_profile(profile)
                    break

        print(f"\nAgent: Understood, Comrade {profile['user_name']}. {profile['rank']} reporting in. How can I help?\n")
    else:
        print(f"Agent ready ({model_name}) | Current Rank: {profile['rank']}. Type 'exit' to quit.\n")
        print(f"Agent: {profile['rank']} reporting in, Comrade {profile['user_name']}. How can I help?\n")

    return f"Comrade {profile['user_name']}"

