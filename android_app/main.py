import json
import os
import threading
import urllib.request
from datetime import datetime
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

MODEL = "llama3.2:3b"

class SoldatMobileApp(App):
    def build(self):
        self.profile_path = os.path.join(self.user_data_dir, "profile.json")
        self.profile = self.load_profile()
        self.messages = []

        root = BoxLayout(orientation="vertical", padding=12, spacing=10)

        # Top Bar: Server URL & Rank Status
        top_bar = BoxLayout(size_hint_y=None, height=48, spacing=8)
        self.host_input = TextInput(
            text=self.profile.get("ollama_url", "http://192.168.1.100:11434"),
            hint_text="Ollama URL (e.g. http://192.168.1.X:11434)",
            multiline=False,
        )
        top_bar.add_widget(self.host_input)
        root.add_widget(top_bar)

        # Chat History Scroll Area
        self.scroll = ScrollView()
        self.chat_log = Label(
            text="",
            size_hint_y=None,
            markup=True,
            halign="left",
            valign="top",
        )
        self.chat_log.bind(texture_size=self._update_log_height)
        self.chat_log.bind(width=lambda *x: setattr(self.chat_log, "text_size", (self.chat_log.width - 20, None)))
        self.scroll.add_widget(self.chat_log)
        root.add_widget(self.scroll)

        # Bottom Input Bar
        bottom_bar = BoxLayout(size_hint_y=None, height=54, spacing=8)
        self.user_input = TextInput(hint_text="Message Soldat AI...", multiline=False)
        self.user_input.bind(on_text_validate=self.on_send)
        send_btn = Button(text="Send", size_hint_x=None, width=100)
        send_btn.bind(on_press=self.on_send)
        bottom_bar.add_widget(self.user_input)
        bottom_bar.add_widget(send_btn)
        root.add_widget(bottom_bar)

        self.start_session()
        return root

    def _update_log_height(self, instance, size):
        instance.height = size[1]
        self.scroll.scroll_y = 0

    def load_profile(self) -> dict:
        if os.path.exists(self.profile_path):
            try:
                with open(self.profile_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"user_name": None, "rank": None, "ollama_url": "http://192.168.1.100:11434"}

    def save_profile(self):
        self.profile["ollama_url"] = self.host_input.text.strip()
        with open(self.profile_path, "w", encoding="utf-8") as f:
            json.dump(self.profile, f, indent=2)

    def append_chat(self, speaker: str, text: str):
        self.chat_log.text += f"[b]{speaker}:[/b] {text}\n\n"

    def start_session(self):
        if not self.profile.get("user_name"):
            self.append_chat("Agent", "Reporting in. I currently have no rank. What name should I call you, Comrade?")
        elif not self.profile.get("rank"):
            self.append_chat("Agent", f"What rank or title should I take, Comrade {self.profile['user_name']}?")
        else:
            self.init_system_prompt()
            self.append_chat("Agent", f"{self.profile['rank']} reporting in, Comrade {self.profile['user_name']}. How can I help?")

    def init_system_prompt(self):
        comrade = f"Comrade {self.profile['user_name']}"
        rank = self.profile["rank"]
        now_str = datetime.now().astimezone().strftime("%A, %B %d, %Y at %I:%M %p %Z")
        self.messages = [{
            "role": "system",
            "content": (
                f"You answer questions clearly without overcomplicating them. Address the user as '{comrade}'. "
                f"Your current rank is '{rank}'. Current local device time is {now_str}. "
                "Use the metric system unless asked for imperial."
            ),
        }]

    def on_send(self, *args):
        text = self.user_input.text.strip()
        if not text:
            return
        self.user_input.text = ""
        self.append_chat("You", text)

        # Handle onboarding name & rank before calling Ollama
        if not self.profile.get("user_name"):
            name = text[8:].strip() if text.lower().startswith("comrade ") else text
            self.profile["user_name"] = name
            self.save_profile()
            self.append_chat("Agent", f"Understood, Comrade {name}. What rank or title should I take?")
            return

        if not self.profile.get("rank"):
            self.profile["rank"] = text
            self.save_profile()
            self.init_system_prompt()
            self.append_chat("Agent", f"Understood, Comrade {self.profile['user_name']}. {text} reporting in. How can I help?")
            return

        # Check for manual promotion phrases locally so rank always saves cleanly
        lower = text.lower()
        for trigger in ["promoted to ", "rank of ", "new title is ", "new rank is "]:
            if trigger in lower:
                new_rank = text[lower.index(trigger) + len(trigger):].strip(" .!")
                if new_rank:
                    self.profile["rank"] = new_rank
                    self.save_profile()
                    self.init_system_prompt()
                    self.append_chat("Agent", f"Rank updated and saved as {new_rank}, Comrade {self.profile['user_name']}.")
                    return

        self.save_profile()
        self.messages.append({"role": "user", "content": text})
        threading.Thread(target=self.query_ollama, daemon=True).start()

    def query_ollama(self):
        url = self.host_input.text.strip().rstrip("/") + "/api/chat"
        payload = json.dumps({
            "model": MODEL,
            "messages": self.messages,
            "stream": False,
        }).encode("utf-8")

        try:
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                reply = data["message"]["content"]
                self.messages.append({"role": "assistant", "content": reply})
                Clock.schedule_once(lambda dt: self.append_chat("Agent", reply))
        except Exception as e:
            Clock.schedule_once(lambda dt: self.append_chat("System Error", f"Could not reach Ollama at {url} ({e})"))

if __name__ == "__main__":
    SoldatMobileApp().run()

