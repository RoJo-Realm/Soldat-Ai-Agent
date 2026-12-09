import configparser
import glob
import mimetypes
import os
import re
import shutil
import subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from config import TIMEZONE
from memory import save_profile

def get_installed_apps() -> list[dict]:
    apps = []
    desktop_dirs = [
        "/usr/share/applications/*.desktop",
        os.path.expanduser("~/.local/share/applications/*.desktop"),
        "/var/lib/flatpak/exports/share/applications/*.desktop",
    ]
    for pattern in desktop_dirs:
        for path in glob.glob(pattern):
            parser = configparser.ConfigParser(interpolation=None)
            try:
                parser.read(path, encoding="utf-8")
                if "Desktop Entry" not in parser:
                    continue
                entry = parser["Desktop Entry"]
                if entry.get("NoDisplay", "false").lower() == "true":
                    continue
                name = entry.get("Name", "")
                exec_cmd = entry.get("Exec", "")
                mimes = entry.get("MimeType", "")
                if name and exec_cmd:
                    clean_cmd = re.sub(r"\s+%[a-zA-Z]", "", exec_cmd).strip()
                    apps.append({
                        "name": name,
                        "cmd": clean_cmd,
                        "mimes": [m.strip() for m in mimes.split(";") if m.strip()],
                    })
            except Exception:
                continue
    return apps

def build_tools(profile: dict, comrade_title: str) -> dict:
    """Creates and binds tools to the active user profile."""

    def get_current_time() -> str:
        """Get the current local date and time."""
        now = datetime.now(ZoneInfo(TIMEZONE)) if TIMEZONE else datetime.now().astimezone()
        formatted = now.strftime("%A, %B %d, %Y at %I:%M %p %Z")
        return f"VERIFIED SYSTEM CLOCK: It is currently {formatted}."

    def set_rank(new_rank: str) -> str:
        """Update and save your rank or title whenever the user says you are promoted, demoted, or states your new rank (for example: 'you are now Grade 1 Recruit' or 'your rank is Sergeant')."""
        cleaned_rank = new_rank.strip()
        profile["rank"] = cleaned_rank
        save_profile(profile)
        return f"Rank officially updated and saved as: {cleaned_rank}"

    def open_target(target: str) -> str:
        """Open an application by name (like 'calculator', 'steam', 'firefox') OR inspect a file path to list apps that can open it."""
        raw = target.strip()
        expanded = os.path.abspath(os.path.expanduser(raw))

        if os.path.exists(expanded):
            if os.path.isdir(expanded):
                subprocess.Popen(["xdg-open", expanded], start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Opened folder: {expanded}"

            mime_type, _ = mimetypes.guess_type(expanded)
            apps = get_installed_apps()
            matching_apps = []

            if mime_type:
                category = mime_type.split("/")[0] + "/*"
                for a in apps:
                    if mime_type in a["mimes"] or category in a["mimes"]:
                        if a["name"] not in matching_apps:
                            matching_apps.append(a["name"])

            options = ["System Default"] + matching_apps[:8]
            formatted_options = "\n".join(f"- {opt}" for opt in options)
            return (
                f"FILE DETECTED: {expanded} (Type: {mime_type or 'unknown'})\n"
                f"AVAILABLE APPLICATIONS:\n{formatted_options}\n"
                f"Present these application options to {comrade_title} and ask which one they want to use."
            )

        query = raw.lower()
        apps = get_installed_apps()

        matches = [a for a in apps if query == a["name"].lower()]
        if not matches:
            matches = [a for a in apps if query in a["name"].lower()]

        if matches:
            chosen = matches[0]
            try:
                subprocess.Popen(chosen["cmd"], shell=True, start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Successfully launched application: {chosen['name']}"
            except Exception as e:
                return f"Failed to launch {chosen['name']}: {e}"

        binary = shutil.which(query)
        if binary:
            subprocess.Popen([binary], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Successfully launched program: {binary}"

        return f"Could not find any file or installed application matching '{raw}'."

    def open_file_with_app(file_path: str, app_name: str) -> str:
        """Open a file using the specific application name chosen by the user after open_target listed the options."""
        expanded = os.path.abspath(os.path.expanduser(file_path.strip()))
        if not os.path.exists(expanded):
            return f"File not found at: {expanded}"

        choice = app_name.strip().lower()
        if "default" in choice or choice == "xdg-open":
            subprocess.Popen(["xdg-open", expanded], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '{expanded}' with System Default."

        apps = get_installed_apps()
        matches = [a for a in apps if choice == a["name"].lower()]
        if not matches:
            matches = [a for a in apps if choice in a["name"].lower()]

        if matches:
            chosen = matches[0]
            subprocess.Popen(f'{chosen["cmd"]} "{expanded}"', shell=True, start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '{expanded}' using {chosen['name']}."

        binary = shutil.which(choice)
        if binary:
            subprocess.Popen([binary, expanded], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '{expanded}' using {binary}."

        return f"Could not find application '{app_name}' to open the file."

    return {
        "get_current_time": get_current_time,
        "set_rank": set_rank,
        "open_target": open_target,
        "open_file_with_app": open_file_with_app,
    }
python3 -c '
import pathlib

code = """import configparser
import glob
import mimetypes
import os
import re
import shutil
import subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from config import TIMEZONE
from memory import save_profile

def get_installed_apps() -> list[dict]:
    apps = []
    desktop_dirs = [
        "/usr/share/applications/*.desktop",
        os.path.expanduser("~/.local/share/applications/*.desktop"),
        "/var/lib/flatpak/exports/share/applications/*.desktop",
    ]
    for pattern in desktop_dirs:
        for path in glob.glob(pattern):
            parser = configparser.ConfigParser(interpolation=None)
            try:
                parser.read(path, encoding="utf-8")
                if "Desktop Entry" not in parser:
                    continue
                entry = parser["Desktop Entry"]
                if entry.get("NoDisplay", "false").lower() == "true":
                    continue
                name = entry.get("Name", "")
                exec_cmd = entry.get("Exec", "")
                mimes = entry.get("MimeType", "")
                if name and exec_cmd:
                    clean_cmd = re.sub(r"\\s+%[a-zA-Z]", "", exec_cmd).strip()
                    apps.append({
                        "name": name,
                        "cmd": clean_cmd,
                        "mimes": [m.strip() for m in mimes.split(";") if m.strip()],
                    })
            except Exception:
                continue
    return apps

def build_tools(profile: dict, comrade_title: str) -> dict:
    \"\"\"Creates and binds tools to the active user profile.\"\"\"

    def get_current_time() -> str:
        \"\"\"Get the current local date and time.\"\"\"
        now = datetime.now(ZoneInfo(TIMEZONE)) if TIMEZONE else datetime.now().astimezone()
        formatted = now.strftime("%A, %B %d, %Y at %I:%M %p %Z")
        return f"VERIFIED SYSTEM CLOCK: It is currently {formatted}."

    def set_rank(new_rank: str) -> str:
        \"\"\"Update and save your rank or title whenever the user says you are promoted, demoted, or states your new rank (for example: '\''you are now Grade 1 Recruit'\'' or '\''your rank is Sergeant'\'').\"\"\"
        cleaned_rank = new_rank.strip()
        profile["rank"] = cleaned_rank
        save_profile(profile)
        return f"Rank officially updated and saved as: {cleaned_rank}"

    def open_target(target: str) -> str:
        \"\"\"Open an application by name (like '\''calculator'\'', '\''steam'\'', '\''firefox'\'') OR inspect a file path to list apps that can open it.\"\"\"
        raw = target.strip()
        expanded = os.path.abspath(os.path.expanduser(raw))

        if os.path.exists(expanded):
            if os.path.isdir(expanded):
                subprocess.Popen(["xdg-open", expanded], start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Opened folder: {expanded}"

            mime_type, _ = mimetypes.guess_type(expanded)
            apps = get_installed_apps()
            matching_apps = []

            if mime_type:
                category = mime_type.split("/")[0] + "/*"
                for a in apps:
                    if mime_type in a["mimes"] or category in a["mimes"]:
                        if a["name"] not in matching_apps:
                            matching_apps.append(a["name"])

            options = ["System Default"] + matching_apps[:8]
            formatted_options = "\\n".join(f"- {opt}" for opt in options)
            return (
                f"FILE DETECTED: {expanded} (Type: {mime_type or '\''unknown'\''})\\n"
                f"AVAILABLE APPLICATIONS:\\n{formatted_options}\\n"
                f"Present these application options to {comrade_title} and ask which one they want to use."
            )

        query = raw.lower()
        apps = get_installed_apps()

        matches = [a for a in apps if query == a["name"].lower()]
        if not matches:
            matches = [a for a in apps if query in a["name"].lower()]

        if matches:
            chosen = matches[0]
            try:
                subprocess.Popen(chosen["cmd"], shell=True, start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Successfully launched application: {chosen['\''name'\'']}"
            except Exception as e:
                return f"Failed to launch {chosen['\''name'\'']}: {e}"

        binary = shutil.which(query)
        if binary:
            subprocess.Popen([binary], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Successfully launched program: {binary}"

        return f"Could not find any file or installed application matching '\''{raw}'\''."

    def open_file_with_app(file_path: str, app_name: str) -> str:
        \"\"\"Open a file using the specific application name chosen by the user after open_target listed the options.\"\"\"
        expanded = os.path.abspath(os.path.expanduser(file_path.strip()))
        if not os.path.exists(expanded):
            return f"File not found at: {expanded}"

        choice = app_name.strip().lower()
        if "default" in choice or choice == "xdg-open":
            subprocess.Popen(["xdg-open", expanded], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '\''{expanded}'\'' with System Default."

        apps = get_installed_apps()
        matches = [a for a in apps if choice == a["name"].lower()]
        if not matches:
            matches = [a for a in apps if choice in a["name"].lower()]

        if matches:
            chosen = matches[0]
            subprocess.Popen(f'\''{chosen["cmd"]} "{expanded}"'\'', shell=True, start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '\''{expanded}'\'' using {chosen['\''name'\'']}."

        binary = shutil.which(choice)
        if binary:
            subprocess.Popen([binary, expanded], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '\''{expanded}'\'' using {binary}."

        return f"Could not find application '\''{app_name}'\'' to open the file."

    return {
        "get_current_time": get_current_time,
        "set_rank": set_rank,
        "open_target": open_target,
        "open_file_with_app": open_file_with_app,
    }
"""

pathlib.Path("~/Documents/Ai_Agent/tools.py").expanduser().write_text(code)
print("tools.py written cleanly!")
'
import configparser
import glob
import mimetypes
import os
import re
import shutil
import subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from config import TIMEZONE
from memory import save_profile

def get_installed_apps() -> list[dict]:
    apps = []
    desktop_dirs = [
        "/usr/share/applications/*.desktop",
        os.path.expanduser("~/.local/share/applications/*.desktop"),
        "/var/lib/flatpak/exports/share/applications/*.desktop",
    ]
    for pattern in desktop_dirs:
        for path in glob.glob(pattern):
            parser = configparser.ConfigParser(interpolation=None)
            try:
                parser.read(path, encoding="utf-8")
                if "Desktop Entry" not in parser:
                    continue
                entry = parser["Desktop Entry"]
                if entry.get("NoDisplay", "false").lower() == "true":
                    continue
                name = entry.get("Name", "")
                exec_cmd = entry.get("Exec", "")
                mimes = entry.get("MimeType", "")
                if name and exec_cmd:
                    clean_cmd = re.sub(r"\s+%[a-zA-Z]", "", exec_cmd).strip()
                    apps.append({
                        "name": name,
                        "cmd": clean_cmd,
                        "mimes": [m.strip() for m in mimes.split(";") if m.strip()],
                    })
            except Exception:
                continue
    return apps

def build_tools(profile: dict, comrade_title: str) -> dict:
    """Creates and binds tools to the active user profile."""

        def get_current_time() -> str:
        """Get the current local date and time."""
        now = datetime.now(ZoneInfo(TIMEZONE)) if TIMEZONE else datetime.now().astimezone()
        formatted = now.strftime("%A, %B %d, %Y at %I:%M %p %Z")
        return f"VERIFIED SYSTEM CLOCK: It is currently {formatted}."



    def set_rank(new_rank: str) -> str:
        """Update and save your rank or title whenever the user says you are promoted, demoted, or states your new rank (for example: 'you are now Grade 1 Recruit' or 'your rank is Sergeant')."""
        cleaned_rank = new_rank.strip()
        profile["rank"] = cleaned_rank
        save_profile(profile)
        return f"Rank officially updated and saved as: {cleaned_rank}"

    def open_target(target: str) -> str:
        """Open an application by name (like 'calculator', 'steam', 'firefox') OR inspect a file path to list apps that can open it."""
        raw = target.strip()
        expanded = os.path.abspath(os.path.expanduser(raw))

        if os.path.exists(expanded):
            if os.path.isdir(expanded):
                subprocess.Popen(["xdg-open", expanded], start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Opened folder: {expanded}"

            mime_type, _ = mimetypes.guess_type(expanded)
            apps = get_installed_apps()
            matching_apps = []

            if mime_type:
                category = mime_type.split("/")[0] + "/*"
                for a in apps:
                    if mime_type in a["mimes"] or category in a["mimes"]:
                        if a["name"] not in matching_apps:
                            matching_apps.append(a["name"])

            options = ["System Default"] + matching_apps[:8]
            formatted_options = "\n".join(f"- {opt}" for opt in options)
            return (
                f"FILE DETECTED: {expanded} (Type: {mime_type or 'unknown'})\n"
                f"AVAILABLE APPLICATIONS:\n{formatted_options}\n"
                f"Present these application options to {comrade_title} and ask which one they want to use."
            )

        query = raw.lower()
        apps = get_installed_apps()

        matches = [a for a in apps if query == a["name"].lower()]
        if not matches:
            matches = [a for a in apps if query in a["name"].lower()]

        if matches:
            chosen = matches[0]
            try:
                subprocess.Popen(chosen["cmd"], shell=True, start_new_session=True,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Successfully launched application: {chosen['name']}"
            except Exception as e:
                return f"Failed to launch {chosen['name']}: {e}"

        binary = shutil.which(query)
        if binary:
            subprocess.Popen([binary], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Successfully launched program: {binary}"

        return f"Could not find any file or installed application matching '{raw}'."

    def open_file_with_app(file_path: str, app_name: str) -> str:
        """Open a file using the specific application name chosen by the user after open_target listed the options."""
        expanded = os.path.abspath(os.path.expanduser(file_path.strip()))
        if not os.path.exists(expanded):
            return f"File not found at: {expanded}"

        choice = app_name.strip().lower()
        if "default" in choice or choice == "xdg-open":
            subprocess.Popen(["xdg-open", expanded], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '{expanded}' with System Default."

        apps = get_installed_apps()
        matches = [a for a in apps if choice == a["name"].lower()]
        if not matches:
            matches = [a for a in apps if choice in a["name"].lower()]

        if matches:
            chosen = matches[0]
            subprocess.Popen(f'{chosen["cmd"]} "{expanded}"', shell=True, start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '{expanded}' using {chosen['name']}."

        binary = shutil.which(choice)
        if binary:
            subprocess.Popen([binary, expanded], start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Opened '{expanded}' using {binary}."

        return f"Could not find application '{app_name}' to open the file."

    return {
        "get_current_time": get_current_time,
        "set_rank": set_rank,
        "open_target": open_target,
        "open_file_with_app": open_file_with_app,
    }

