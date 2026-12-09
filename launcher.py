import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import psutil
from config import BASE_DIR, MODEL, GAME_KEYWORDS

IS_WINDOWS = os.name == "nt"
agent_process = None

def get_agent_command() -> list[str]:
    # Check if running inside a compiled bundle (Windows .exe or Linux /opt/)
    exe_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else BASE_DIR
    if IS_WINDOWS:
        bundled_exe = os.path.join(exe_dir, "soldat-agent.exe")
        if os.path.exists(bundled_exe):
            return [bundled_exe]
        return [sys.executable, os.path.join(BASE_DIR, "agent.py")]
    else:
        if os.path.exists("/opt/soldat-ai-agent/soldat-agent"):
            agent_bin = '"/opt/soldat-ai-agent/soldat-agent"'
        else:
            agent_bin = f'"{sys.executable}" "{os.path.join(BASE_DIR, "agent.py")}"'
        cmd_str = f'{agent_bin}; echo ""; read -p "Agent exited. Press Enter to close..."'
        if shutil.which("gnome-terminal"):
            return ["gnome-terminal", "--wait", "--", "bash", "-c", cmd_str]
        return ["x-terminal-emulator", "-e", "bash", "-c", cmd_str]

def is_game_running() -> bool:
    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if proc.info["pid"] == os.getpid():
                continue
            name = (proc.info["name"] or "").lower()
            cmdline = " ".join(proc.info["cmdline"] or []).lower()
            if any(x in name or x in cmdline for x in ["launcher.py", "agent.py", "soldat-launcher", "soldat-agent"]):
                continue
            for kw in GAME_KEYWORDS:
                if kw in name or kw in cmdline:
                    return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False

def unload_ollama_model():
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
        cmd = get_agent_command()
        if IS_WINDOWS:
            agent_process = subprocess.Popen(cmd, creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            agent_process = subprocess.Popen(cmd, start_new_session=True)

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

