import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import psutil
from config import BASE_DIR, MODEL, GAME_KEYWORDS

AGENT_SCRIPT = os.path.join(BASE_DIR, "agent.py")
agent_process = None

def is_game_running() -> bool:
    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            # Ignore our own launcher and agent processes
            if proc.info["pid"] == os.getpid():
                continue
            name = (proc.info["name"] or "").lower()
            cmdline = " ".join(proc.info["cmdline"] or []).lower()
            if "launcher.py" in cmdline or "agent.py" in cmdline:
                continue

            for kw in GAME_KEYWORDS:
                if kw in name or kw in cmdline:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False

def unload_ollama_model():
    """Forces Ollama to immediately free RAM and VRAM when a game launches."""
    try:
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps({"model": MODEL, "keep_alive": 0}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=2)
    except Exception:
        pass

def start_agent():
    global agent_process
    if agent_process is None or agent_process.poll() is not None:
        # Keep window open if agent.py ever exits with an error so you can read it
        cmd_str = f'"{sys.executable}" "{AGENT_SCRIPT}"; echo ""; read -p "Agent exited. Press Enter to close..."'

        if shutil.which("gnome-terminal"):
            term_cmd = ["gnome-terminal", "--wait", "--", "bash", "-c", cmd_str]
        elif shutil.which("xfce4-terminal"):
            term_cmd = ["xfce4-terminal", "--disable-server", "-e", f"bash -c '{cmd_str}'"]
        else:
            term_cmd = ["x-terminal-emulator", "-e", "bash", "-c", cmd_str]

        agent_process = subprocess.Popen(term_cmd, start_new_session=True)

def stop_agent():
    global agent_process
    if agent_process and agent_process.poll() is None:
        agent_process.terminate()
        try:
            agent_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            agent_process.kill()
        agent_process = None
    unload_ollama_model()

try:
    while True:
        if is_game_running():
            stop_agent()
        else:
            start_agent()
        time.sleep(3)
except KeyboardInterrupt:
    stop_agent()

