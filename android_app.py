"""AURELORA AI v2.2 — Multi-Screen Kivy Android App (Chat, Tools, Memory, Inform)."""

from __future__ import annotations

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import NoTransition, Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from core.command_guide import search_commands
from core.controller import AureloraController

# Dark Cyber Palette
BG = (0.04, 0.06, 0.11, 1)
SURFACE = (0.08, 0.12, 0.20, 1)
CARD = (0.11, 0.16, 0.27, 1)
ACCENT = (0.22, 0.74, 0.97, 1)
ACCENT_BTN = (0.10, 0.48, 0.68, 1)
SUCCESS = (0.13, 0.60, 0.39, 1)
DANGER = (0.68, 0.22, 0.24, 1)
TEXT = (0.94, 0.96, 0.99, 1)
MUTED = (0.66, 0.74, 0.85, 1)


def make_btn(text: str, callback, bg=CARD, height=dp(42), font_size=dp(12), bold=False) -> Button:
    btn = Button(
        text=text,
        size_hint_y=None,
        height=height,
        background_normal="",
        background_color=bg,
        color=TEXT,
        font_size=font_size,
        bold=bold,
    )
    btn.bind(on_release=callback)
    return btn


class ChatScreen(Screen):
    """Primary conversational screen with voice, quick chips & confirmation popup."""

    def __init__(self, root_app: "AureloraMainShell", **kwargs):
        super().__init__(name="chat", **kwargs)
        self.shell = root_app
        layout = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(7))

        # Status header
        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(6))
        title = Label(text="[b]AURELORA AI[/b] [size=11]v2.2[/size]", markup=True, color=ACCENT, halign="left", valign="middle", size_hint_x=0.52)
        title.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.connect_btn = make_btn("Connect: OFF", self.shell.toggle_assistant, bg=SURFACE, height=dp(36), font_size=dp(11), bold=True)
        self.connect_btn.size_hint_x = 0.26
        self.net_btn = make_btn("Net: AUTO", self.shell.cycle_network, bg=SURFACE, height=dp(36), font_size=dp(11))
        self.net_btn.size_hint_x = 0.22
        top.add_widget(title)
        top.add_widget(self.connect_btn)
        top.add_widget(self.net_btn)
        layout.add_widget(top)

        # Quick action chips
        chips = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(34), spacing=dp(5))
        for label, cmd in (("Time", "/time"), ("Battery", "battery status"), ("Weather", "/weather Khulna"), ("Torch ON", "torch on"), ("Status", "/status")):
            chips.add_widget(make_btn(label, lambda _b, c=cmd: self.send_command(c), bg=CARD, height=dp(32), font_size=dp(11)))
        layout.add_widget(chips)

        # Chat transcript
        self.scroll = ScrollView(size_hint=(1, 1))
        self.chat_log = Label(text="", size_hint_y=None, halign="left", valign="top", markup=True, color=TEXT, font_size=dp(13))
        self.chat_log.bind(
            width=lambda instance, width: setattr(instance, "text_size", (width - dp(14), None)),
            texture_size=lambda instance, size: setattr(instance, "height", max(size[1] + dp(20), dp(100))),
        )
        self.scroll.add_widget(self.chat_log)
        layout.add_widget(self.scroll)

        # Bottom input bar
        bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(48), spacing=dp(6))
        mic_btn = make_btn("Mic", self.on_mic, bg=(0.14, 0.34, 0.50, 1), height=dp(46), font_size=dp(12), bold=True)
        mic_btn.size_hint_x = None
        mic_btn.width = dp(56)
        self.input_box = TextInput(
            hint_text="বাংলা / English / Banglish / 中文...",
            multiline=False,
            background_color=SURFACE,
            foreground_color=TEXT,
            cursor_color=ACCENT,
            padding=[dp(10), dp(12), dp(10), dp(12)],
        )
        self.input_box.bind(on_text_validate=lambda *_: self.on_send())
        send_btn = make_btn("Send", lambda *_: self.on_send(), bg=ACCENT_BTN, height=dp(46), font_size=dp(13), bold=True)
        send_btn.size_hint_x = None
        send_btn.width = dp(72)
        bar.add_widget(mic_btn)
        bar.add_widget(self.input_box)
        bar.add_widget(send_btn)
        layout.add_widget(bar)

        self.add_widget(layout)
        self.append_msg("AURELORA", self.shell.controller.chat.greeting("en"))

    def append_msg(self, sender: str, text: str) -> None:
        safe = str(text).replace("[", "(").replace("]", ")")
        color = "38BDF8" if sender.startswith("AURELORA") else "4ADE80"
        prefix = f"[b][color={color}]{sender}:[/color][/b] "
        self.chat_log.text = (self.chat_log.text + "\n\n" + prefix + safe) if self.chat_log.text else (prefix + safe)
        self.scroll.scroll_y = 0

    def on_mic(self, _instance) -> None:
        res = self.shell.controller.process_input("/listen")
        self.append_msg("AURELORA [voice]", res["response"])

    def on_send(self) -> None:
        msg = self.input_box.text.strip()
        if not msg:
            return
        self.input_box.text = ""
        self.send_command(msg)

    def send_command(self, msg: str) -> None:
        self.append_msg("You", msg)
        res = self.shell.controller.process_input(msg)
        self.append_msg(f"AURELORA [{res['epistemic_status']}]", res["response"])
        if res.get("needs_confirmation"):
            self._show_confirm(res["response"])

    def _show_confirm(self, prompt_text: str) -> None:
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        content.add_widget(Label(text=prompt_text, halign="center", color=TEXT))
        btns = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(10))
        popup = Popup(title="Confirm Action / অনুমতি দিন", content=content, size_hint=(0.90, 0.34), auto_dismiss=False)

        def _reply(ans: str) -> None:
            popup.dismiss()
            res = self.shell.controller.process_input(ans)
            self.append_msg(f"AURELORA [{res['epistemic_status']}]", res["response"])

        btns.add_widget(make_btn("Yes / হ্যাঁ", lambda *_: _reply("yes"), bg=SUCCESS, bold=True))
        btns.add_widget(make_btn("No / না", lambda *_: _reply("no"), bg=DANGER, bold=True))
        content.add_widget(btns)
        popup.open()


class ToolsScreen(Screen):
    """One-tap hub for every phone, voice, visual, network & diagnostic function."""

    def __init__(self, root_app: "AureloraMainShell", **kwargs):
        super().__init__(name="tools", **kwargs)
        self.shell = root_app
        outer = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        hdr = Label(text="[b]All Functions / সব ফিচার[/b]", markup=True, color=ACCENT, size_hint_y=None, height=dp(30), halign="left")
        hdr.bind(size=lambda w, s: setattr(w, "text_size", s))
        outer.add_widget(hdr)

        scroll = ScrollView(size_hint=(1, 1))
        grid_root = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(10), padding=[0, 0, 0, dp(12)])
        grid_root.bind(minimum_height=grid_root.setter("height"))

        groups = [
            ("Voice & Assistant", [
                ("Connect ON", "/assistant on"),
                ("Connect OFF", "/assistant off"),
                ("Voice ON", "/voice on"),
                ("Voice OFF", "/voice off"),
                ("Tone: calm", "/voice-profile calm"),
                ("Tone: normal", "/voice-profile normal"),
            ]),
            ("Phone Controls (Termux:API)", [
                ("Battery Status", "battery status"),
                ("Vibrate Phone", "vibrate"),
                ("Torch ON", "torch on"),
                ("Torch OFF", "torch off"),
                ("Read Clipboard", "read clipboard"),
                ("Read SMS", "read messages"),
            ]),
            ("Clock, Weather & Timer", [
                ("Current Time", "/time"),
                ("Today's Date", "/date"),
                ("Weather Khulna", "/weather Khulna"),
                ("Timer 10s", "/timer 10s"),
                ("Open Settings", "open settings"),
                ("Open YouTube", "open youtube"),
            ]),
            ("Offline Visual Generator", [
                ("SVG Card", "/card Hello Khulna | AURELORA AI"),
                ("SVG Bar Chart", "/chart Demo | A:12, B:28, C:19"),
                ("SVG Mandala", "/pattern mandala"),
                ("SVG Spiral", "/pattern spiral"),
                ("ASCII Banner", "/banner AURELORA"),
                ("Net Status", "/net"),
            ]),
            ("Network & Diagnostics", [
                ("Mode: AUTO", "/auto"),
                ("Mode: OFFLINE", "/offline"),
                ("Mode: ONLINE", "/online"),
                ("Self-Test", "/self-test"),
                ("System Status", "/status"),
                ("Clean Logs", "/cleanup-logs"),
            ]),
        ]

        for heading, items in groups:
            lbl = Label(text=f"[b]{heading}[/b]", markup=True, color=MUTED, size_hint_y=None, height=dp(24), halign="left")
            lbl.bind(size=lambda w, s: setattr(w, "text_size", s))
            grid_root.add_widget(lbl)

            g = GridLayout(cols=2, spacing=dp(6), size_hint_y=None)
            g.bind(minimum_height=g.setter("height"))
            for title, cmd in items:
                g.add_widget(make_btn(title, lambda _b, c=cmd: self.shell.run_from_tab(c), bg=CARD, height=dp(40), font_size=dp(12)))
            grid_root.add_widget(g)

        scroll.add_widget(grid_root)
        outer.add_widget(scroll)
        self.add_widget(outer)


class MemoryScreen(Screen):
    """Manage profile, long-term memory, contacts, reminders, backups & ML demos."""

    def __init__(self, root_app: "AureloraMainShell", **kwargs):
        super().__init__(name="memory", **kwargs)
        self.shell = root_app
        outer = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        hdr = Label(text="[b]Memory, Profile & AI Lab[/b]", markup=True, color=ACCENT, size_hint_y=None, height=dp(30), halign="left")
        hdr.bind(size=lambda w, s: setattr(w, "text_size", s))
        outer.add_widget(hdr)

        # Quick input row for Name / Remind / Teach
        form_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(6))
        self.quick_in = TextInput(hint_text="Type name, reminder, or Q = A...", multiline=False, background_color=SURFACE, foreground_color=TEXT)
        form_row.add_widget(self.quick_in)
        outer.add_widget(form_row)

        action_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38), spacing=dp(5))
        action_row.add_widget(make_btn("Save Name", lambda *_: self._submit("/set-name "), bg=ACCENT_BTN, height=dp(36), font_size=dp(11)))
        action_row.add_widget(make_btn("Add Remind", lambda *_: self._submit("/remind "), bg=CARD, height=dp(36), font_size=dp(11)))
        action_row.add_widget(make_btn("Teach Q=A", lambda *_: self._submit("/teach "), bg=CARD, height=dp(36), font_size=dp(11)))
        outer.add_widget(action_row)

        scroll = ScrollView(size_hint=(1, 1))
        g = GridLayout(cols=2, spacing=dp(6), size_hint_y=None, padding=[0, dp(4), 0, dp(12)])
        g.bind(minimum_height=g.setter("height"))
        for label, cmd in (
            ("View Profile", "/profile"),
            ("Long Memory", "/memory"),
            ("View Contacts", "/contacts"),
            ("View Reminders", "/reminders"),
            ("View Schedules", "/schedules"),
            ("Create Backup", "/backup"),
            ("List Backups", "/backups"),
            ("Export Chat", "/export"),
            ("Train Intent ML", "/train"),
            ("Train N-gram LM", "/lm-train"),
            ("XOR NN Demo", "/nn-demo"),
            ("Char LM Demo", "/char-lm-demo"),
        ):
            g.add_widget(make_btn(label, lambda _b, c=cmd: self.shell.run_from_tab(c), bg=CARD, height=dp(42)))
        scroll.add_widget(g)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def _submit(self, prefix: str) -> None:
        val = self.quick_in.text.strip()
        if not val:
            return
        self.quick_in.text = ""
        self.shell.run_from_tab(prefix + val)


class InformScreen(Screen):
    """Dedicated 'Inform' screen explaining every command and what it does, with live search."""

    def __init__(self, root_app: "AureloraMainShell", **kwargs):
        super().__init__(name="inform", **kwargs)
        self.shell = root_app
        outer = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        hdr = Label(text="[b]Inform — কোন কমান্ডে কী কাজ হয়[/b]", markup=True, color=ACCENT, size_hint_y=None, height=dp(30), halign="left")
        hdr.bind(size=lambda w, s: setattr(w, "text_size", s))
        outer.add_widget(hdr)

        self.search_box = TextInput(
            hint_text="Search command or feature (বাংলা / English)...",
            multiline=False,
            size_hint_y=None,
            height=dp(40),
            background_color=SURFACE,
            foreground_color=TEXT,
            cursor_color=ACCENT,
        )
        self.search_box.bind(text=lambda _inst, txt: self.populate(txt))
        outer.add_widget(self.search_box)

        self.scroll = ScrollView(size_hint=(1, 1))
        self.list_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6), padding=[0, 0, 0, dp(12)])
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.scroll.add_widget(self.list_box)
        outer.add_widget(self.scroll)
        self.add_widget(outer)
        self.populate("")

    def populate(self, query: str) -> None:
        self.list_box.clear_widgets()
        sections = search_commands(query)
        if not sections:
            self.list_box.add_widget(Label(text="No matching commands found.", size_hint_y=None, height=dp(36), color=MUTED))
            return

        for sec in sections:
            cat = Label(
                text=f"[b][color=38BDF8]{sec['bn_category']}  •  {sec['category']}[/color][/b]",
                markup=True,
                size_hint_y=None,
                height=dp(28),
                halign="left",
                valign="bottom",
            )
            cat.bind(size=lambda w, s: setattr(w, "text_size", s))
            self.list_box.add_widget(cat)

            for item in sec["items"]:  # type: ignore[index]
                cmd_text = str(item["cmd"])
                natural_text = str(item["natural"])
                desc_text = str(item["desc"])
                card = Button(
                    text=f"[b]{cmd_text}[/b]  [color=94A3B8]({natural_text})[/color]\n{desc_text}",
                    markup=True,
                    size_hint_y=None,
                    height=dp(62),
                    halign="left",
                    valign="middle",
                    background_normal="",
                    background_color=CARD,
                    color=TEXT,
                    font_size=dp(11),
                    padding=(dp(10), dp(6)),
                )
                card.bind(size=lambda w, s: setattr(w, "text_size", (s[0] - dp(20), s[1])))
                card.bind(on_release=lambda _b, c=cmd_text: self.shell.prefill_chat(c))
                self.list_box.add_widget(card)


class AureloraMainShell(BoxLayout):
    """Main shell hosting ScreenManager (Chat, Tools, Memory, Inform) and bottom nav bar."""

    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        Window.clearcolor = BG
        self.controller = AureloraController(base_dir=BASE_DIR)

        self.sm = ScreenManager(transition=NoTransition(), size_hint=(1, 1))
        self.chat_screen = ChatScreen(self)
        self.tools_screen = ToolsScreen(self)
        self.memory_screen = MemoryScreen(self)
        self.inform_screen = InformScreen(self)
        for scr in (self.chat_screen, self.tools_screen, self.memory_screen, self.inform_screen):
            self.sm.add_widget(scr)
        self.add_widget(self.sm)

        # Bottom Navigation Bar
        nav = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(50), spacing=dp(2), padding=[dp(4), dp(3), dp(4), dp(3)])
        self._nav_btns = {}
        for key, label in (("chat", "Chat"), ("tools", "Tools"), ("memory", "Memory"), ("inform", "Inform")):
            btn = make_btn(label, lambda _b, k=key: self.switch_tab(k), bg=SURFACE, height=dp(44), font_size=dp(12), bold=True)
            self._nav_btns[key] = btn
            nav.add_widget(btn)
        self.add_widget(nav)
        self.switch_tab("chat")

    def switch_tab(self, name: str) -> None:
        self.sm.current = name
        for k, btn in self._nav_btns.items():
            btn.background_color = ACCENT_BTN if k == name else SURFACE

    def run_from_tab(self, cmd: str) -> None:
        self.switch_tab("chat")
        self.chat_screen.send_command(cmd)

    def prefill_chat(self, cmd: str) -> None:
        self.switch_tab("chat")
        self.chat_screen.input_box.text = cmd
        self.chat_screen.input_box.focus = True

    def toggle_assistant(self, _instance) -> None:
        cmd = "/assistant off" if self.controller.assistant_mode else "/assistant on"
        res = self.controller.process_input(cmd)
        self.chat_screen.connect_btn.text = "Connect: ON" if self.controller.assistant_mode else "Connect: OFF"
        self.chat_screen.append_msg("AURELORA", res["response"])

    def cycle_network(self, _instance) -> None:
        order = ("auto", "offline", "online")
        cur = self.controller.network.mode
        nxt = order[(order.index(cur) + 1) % len(order)] if cur in order else "auto"
        res = self.controller.process_input(f"/{nxt}")
        self.chat_screen.net_btn.text = f"Net: {nxt.upper()}"
        self.chat_screen.append_msg("AURELORA", res["response"])


class AureloraApp(App):
    def build(self):
        self.title = "AURELORA AI"
        return AureloraMainShell()


if __name__ == "__main__":
    AureloraApp().run()
