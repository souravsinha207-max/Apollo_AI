import threading
import requests

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label

KV = r"""
<RootUI>:
    orientation: "vertical"
    padding: "18dp"
    spacing: "12dp"
    canvas.before:
        Color:
            rgba: 0.025, 0.04, 0.09, 1
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: "[b]APOLLO AI[/b]"
        markup: True
        font_size: "30sp"
        color: 0.25, 0.75, 1, 1
        size_hint_y: None
        height: "55dp"
    Label:
        text: root.status
        color: 0.8, 0.85, 0.95, 1
        size_hint_y: None
        height: "34dp"
    BoxLayout:
        id: auth_panel
        orientation: "vertical"
        spacing: "10dp"
        TextInput:
            id: username
            hint_text: "Username"
            multiline: False
            size_hint_y: None
            height: "48dp"
        TextInput:
            id: password
            hint_text: "Password"
            password: True
            multiline: False
            size_hint_y: None
            height: "48dp"
        BoxLayout:
            size_hint_y: None
            height: "48dp"
            spacing: "8dp"
            Button:
                text: "Create account"
                on_release: root.auth("signup")
            Button:
                text: "Login"
                on_release: root.auth("login")
    BoxLayout:
        id: chat_panel
        orientation: "vertical"
        spacing: "8dp"
        opacity: 1 if root.logged_in else 0
        disabled: not root.logged_in
        Label:
            text: "Signed in as " + root.username
            size_hint_y: None
            height: "30dp"
        ScrollView:
            do_scroll_x: False
            Label:
                id: conversation
                text: root.conversation
                markup: False
                size_hint_y: None
                text_size: self.width, None
                height: self.texture_size[1] + dp(20)
                valign: "top"
        TextInput:
            id: message
            hint_text: "Message Apollo AI..."
            multiline: True
            size_hint_y: None
            height: "80dp"
        BoxLayout:
            size_hint_y: None
            height: "48dp"
            spacing: "8dp"
            Button:
                text: "Send"
                on_release: root.send_message()
            Button:
                text: "Logout"
                on_release: root.logout()
"""

class RootUI(BoxLayout):
    status = StringProperty("Your AI assistant")
    username = StringProperty("")
    conversation = StringProperty("Welcome to Apollo AI. Log in to start chatting.")
    logged_in = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.http = requests.Session()
        self.history = []

    def api_url(self, path):
        # Replace this with your deployed HTTPS backend address.
        return App.get_running_app().backend_url.rstrip("/") + path

    def auth(self, action):
        username = self.ids.username.text.strip()
        password = self.ids.password.text
        if not username or not password:
            self.status = "Enter your username and password."
            return
        self.status = "Connecting..."
        threading.Thread(target=self._auth_worker, args=(action, username, password), daemon=True).start()

    def _auth_worker(self, action, username, password):
        try:
            r = self.http.post(self.api_url("/api/" + action),
                               json={"username": username, "password": password}, timeout=25)
            data = r.json()
            if r.ok and action == "login":
                Clock.schedule_once(lambda dt: self._login_ok(data), 0)
            elif r.ok:
                Clock.schedule_once(lambda dt: setattr(self, "status", "Account created. Now tap Login."), 0)
            else:
                Clock.schedule_once(lambda dt: setattr(self, "status", data.get("error", "Request failed.")), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self, "status", "Connection failed. Check backend URL and internet."), 0)

    def _login_ok(self, data):
        self.logged_in = True
        self.username = data.get("username", "")
        self.status = "Connected to Apollo AI"
        self.conversation = "You are now chatting with Apollo AI.\n"
        self.history = []

    def send_message(self):
        msg = self.ids.message.text.strip()
        if not msg:
            return
        self.ids.message.text = ""
        self.conversation += "\nYou: " + msg + "\nApollo AI: Thinking...\n"
        self.status = "Sending message..."
        threading.Thread(target=self._chat_worker, args=(msg,), daemon=True).start()

    def _chat_worker(self, msg):
        try:
            r = self.http.post(self.api_url("/api/chat"),
                               json={"message": msg, "history": self.history[-10:]}, timeout=90)
            data = r.json()
            if r.ok:
                reply = data.get("reply", "No response received.")
                self.history.extend([{"role": "user", "content": msg},
                                     {"role": "assistant", "content": reply}])
                Clock.schedule_once(lambda dt: self._show_reply(reply), 0)
            else:
                err = data.get("error", "Chat request failed.")
                Clock.schedule_once(lambda dt: self._show_error(err), 0)
        except Exception:
            Clock.schedule_once(lambda dt: self._show_error("Could not reach Apollo AI server."), 0)

    def _show_reply(self, reply):
        self.conversation = self.conversation.replace("Apollo AI: Thinking...", "Apollo AI: " + reply)
        self.status = "Ready"

    def _show_error(self, err):
        self.conversation = self.conversation.replace("Apollo AI: Thinking...", "Apollo AI error: " + err)
        self.status = "Check connection"

    def logout(self):
        try:
            self.http.post(self.api_url("/api/logout"), timeout=10)
        except Exception:
            pass
        self.http = requests.Session()
        self.logged_in = False
        self.username = ""
        self.status = "Logged out"
        self.conversation = "Welcome to Apollo AI. Log in to start chatting."

class ApolloApp(App):
    # IMPORTANT: Change this to your live HTTPS Flask backend URL before building.
    backend_url = "https://YOUR-APOLLO-BACKEND.example.com"

    def build(self):
        Builder.load_string(KV)
        return RootUI()

if __name__ == "__main__":
    ApolloApp().run()
