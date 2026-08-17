from __future__ import annotations

import tkinter as tk
from collections import Counter
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

from buffer_manager import EventBuffer
from storage import LogStorage


class KeyboardEventMonitorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Keyboard Event Monitoring System | Python")
        self.geometry("1180x760")
        self.minsize(1040, 680)

        self.buffer = EventBuffer(max_items=750)
        self.storage = LogStorage(Path("logs") / "keyboard_events.log")
        self.monitoring = False
        self.session_started = datetime.now()
        self.key_counts: Counter[str] = Counter()
        self.total_events = 0
        self.clock_job: str | None = None

        self._build_style()
        self._build_ui()
        self._bind_events()
        self._set_monitoring(False)
        self._update_clock()
        self._update_dashboard()

    def _build_style(self) -> None:
        self.configure(bg="#0b1020")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#0b1020")
        style.configure("Header.TFrame", background="#111827")
        style.configure("Card.TFrame", background="#111827")
        style.configure("Panel.TFrame", background="#0f172a")
        style.configure("TLabel", background="#0b1020", foreground="#e5e7eb", font=("Segoe UI", 10))
        style.configure("Card.TLabel", background="#111827", foreground="#e5e7eb", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 24, "bold"), foreground="#f8fafc", background="#111827")
        style.configure("SubTitle.TLabel", font=("Segoe UI", 10), foreground="#94a3b8", background="#111827")
        style.configure("Section.TLabel", font=("Segoe UI", 12, "bold"), foreground="#f8fafc", background="#111827")
        style.configure("MetricValue.TLabel", font=("Segoe UI", 22, "bold"), foreground="#f8fafc", background="#0f172a")
        style.configure("MetricName.TLabel", font=("Segoe UI", 10), foreground="#93c5fd", background="#0f172a")
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 9))
        style.configure("Secondary.TButton", font=("Segoe UI", 10), padding=(12, 8))
        style.map("Accent.TButton", background=[("active", "#2563eb")], foreground=[("active", "#ffffff")])

    def _build_ui(self) -> None:
        container = ttk.Frame(self, padding=18)
        container.pack(fill="both", expand=True)

        header = ttk.Frame(container, style="Header.TFrame", padding=18)
        header.pack(fill="x")

        ttk.Label(header, text="Keyboard Event Monitoring System", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="A polished, app-scoped event monitor with buffering, logging, and live analytics.",
            style="SubTitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        metrics = ttk.Frame(container)
        metrics.pack(fill="x", pady=(16, 14))

        self.metric_cards: dict[str, dict[str, ttk.Label]] = {}
        for index, (name, value, color) in enumerate(
            (
                ("Status", "OFF", "#3b82f6"),
                ("Buffered", "0", "#10b981"),
                ("Total Keys", "0", "#f59e0b"),
                ("Unique Keys", "0", "#8b5cf6"),
            )
        ):
            card = ttk.Frame(metrics, style="Panel.TFrame", padding=16)
            card.grid(row=0, column=index, sticky="nsew", padx=(0, 12 if index < 3 else 0))
            metrics.columnconfigure(index, weight=1)

            ttk.Label(card, text=name, style="MetricName.TLabel").pack(anchor="w")
            value_label = ttk.Label(card, text=value, style="MetricValue.TLabel")
            value_label.pack(anchor="w", pady=(4, 2))
            ttk.Label(card, text=f"• {color}", style="MetricName.TLabel").pack(anchor="w")
            self.metric_cards[name] = {"value": value_label}

        content = ttk.Frame(container)
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=2)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        left = ttk.Frame(content, style="Card.TFrame", padding=16)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        right = ttk.Frame(content, style="Card.TFrame", padding=16)
        right.grid(row=0, column=1, sticky="nsew")

        self._build_left_panel(left)
        self._build_right_panel(right)

        footer = ttk.Frame(container, style="Header.TFrame", padding=(16, 12))
        footer.pack(fill="x", pady=(12, 0))

        self.status_label = ttk.Label(footer, text="", style="SubTitle.TLabel")
        self.status_label.pack(anchor="w")

    def _build_left_panel(self, parent: ttk.Frame) -> None:
        controls = ttk.Frame(parent, style="Card.TFrame")
        controls.pack(fill="x")

        self.start_button = ttk.Button(
            controls,
            text="Start Monitoring",
            style="Accent.TButton",
            command=self.start_monitoring,
        )
        self.start_button.pack(side="left")

        self.stop_button = ttk.Button(controls, text="Stop", style="Secondary.TButton", command=self.stop_monitoring)
        self.stop_button.pack(side="left", padx=(10, 0))

        ttk.Button(controls, text="Save Buffer", style="Secondary.TButton", command=self.save_buffer).pack(side="left", padx=(10, 0))
        ttk.Button(controls, text="Clear Session", style="Secondary.TButton", command=self.clear_session).pack(side="left", padx=(10, 0))

        shortcuts = ttk.Label(
            parent,
            text="Shortcuts: F5 Start/Stop  •  Ctrl+S Save  •  Ctrl+L Clear  •  Ctrl+R Reset Session",
            style="SubTitle.TLabel",
        )
        shortcuts.pack(anchor="w", pady=(12, 10))

        input_label = ttk.Label(parent, text="Focused input area", style="Section.TLabel")
        input_label.pack(anchor="w", pady=(6, 6))

        self.input_box = tk.Text(
            parent,
            height=9,
            wrap="word",
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="#f8fafc",
            relief="flat",
            padx=14,
            pady=14,
            font=("Consolas", 11),
            highlightthickness=1,
            highlightbackground="#1f2937",
            highlightcolor="#2563eb",
        )
        self.input_box.pack(fill="x")
        self.input_box.insert("end", "Click here and type. Only this app window is monitored.\n")

        log_header = ttk.Frame(parent, style="Card.TFrame")
        log_header.pack(fill="x", pady=(14, 6))
        ttk.Label(log_header, text="Live event stream", style="Section.TLabel").pack(side="left")
        self.stream_label = ttk.Label(log_header, text="0 events", style="SubTitle.TLabel")
        self.stream_label.pack(side="right")

        log_frame = ttk.Frame(parent, style="Card.TFrame")
        log_frame.pack(fill="both", expand=True)

        self.log_view = tk.Text(
            log_frame,
            wrap="none",
            bg="#0b1220",
            fg="#cbd5e1",
            relief="flat",
            padx=12,
            pady=12,
            font=("Consolas", 10),
            highlightthickness=1,
            highlightbackground="#1f2937",
        )
        self.log_view.pack(fill="both", expand=True)
        self.log_view.configure(state="disabled")

    def _build_right_panel(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Summary", style="Section.TLabel").pack(anchor="w")
        ttk.Label(
            parent,
            text=(
                "A modular Python app that demonstrates event-driven programming, "
                "buffering, and file logging in a contained, consent-based environment."
            ),
            wraplength=310,
            justify="left",
            style="Card.TLabel",
        ).pack(anchor="w", pady=(8, 16))

        ttk.Label(parent, text="Top Keys", style="Section.TLabel").pack(anchor="w")
        self.top_keys_tree = ttk.Treeview(parent, columns=("key", "count"), show="headings", height=8)
        self.top_keys_tree.heading("key", text="Key")
        self.top_keys_tree.heading("count", text="Count")
        self.top_keys_tree.column("key", width=170, anchor="w")
        self.top_keys_tree.column("count", width=80, anchor="center")
        self.top_keys_tree.pack(fill="x", pady=(8, 16))

        ttk.Label(parent, text="Technologies Used", style="Section.TLabel").pack(anchor="w")
        tech_text = "Python\nTkinter\nEvent Handling\nFile Handling\nBuffer Management\nModular Programming"
        ttk.Label(parent, text=tech_text, justify="left", style="Card.TLabel").pack(anchor="w", pady=(8, 16))

        ttk.Label(parent, text="Safety Note", style="Section.TLabel").pack(anchor="w")
        ttk.Label(
            parent,
            text=(
                "This demo only records keystrokes while the app window is active. "
                "It does not monitor other programs or install system-wide hooks."
            ),
            wraplength=310,
            justify="left",
            style="Card.TLabel",
        ).pack(anchor="w", pady=(8, 0))

    def _bind_events(self) -> None:
        self.bind_all("<KeyPress>", self.on_keypress)
        self.bind("<F5>", lambda _event: self.toggle_monitoring())
        self.bind("<Control-s>", lambda _event: self.save_buffer())
        self.bind("<Control-l>", lambda _event: self.clear_session())
        self.bind("<Control-r>", lambda _event: self.reset_session())
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def start_monitoring(self) -> None:
        self._set_monitoring(True)
        self._append_log("Monitoring started.")

    def stop_monitoring(self) -> None:
        self._set_monitoring(False)
        self._append_log("Monitoring stopped.")

    def toggle_monitoring(self) -> None:
        if self.monitoring:
            self.stop_monitoring()
        else:
            self.start_monitoring()

    def on_keypress(self, event: tk.Event) -> None:
        if not self.monitoring or self.focus_get() is None:
            return

        key_name = self._format_key(event)
        self.buffer.add(key_name)
        self.key_counts[key_name] += 1
        self.total_events += 1
        self._append_log(f"Key pressed: {key_name}")
        self._update_dashboard()

    def _format_key(self, event: tk.Event) -> str:
        if event.keysym == "Return":
            return "<ENTER>"
        if event.keysym == "BackSpace":
            return "<BACKSPACE>"
        if event.keysym == "Tab":
            return "<TAB>"
        if event.keysym == "space":
            return "<SPACE>"
        if len(event.char or "") == 1:
            return event.char
        return f"<{event.keysym.upper()}>"

    def _append_log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}\n"
        self.log_view.configure(state="normal")
        self.log_view.insert("end", entry)
        self.log_view.see("end")
        self.log_view.configure(state="disabled")
        self.stream_label.configure(text=f"{self.total_events} events")

    def save_buffer(self) -> None:
        if len(self.buffer) == 0:
            messagebox.showinfo("Save Buffer", "Nothing to save yet.")
            return
        self.storage.append_lines(self.buffer.snapshot())
        self._append_log(f"Saved {len(self.buffer)} buffered event(s) to {self.storage.path}.")
        messagebox.showinfo("Save Buffer", f"Saved {len(self.buffer)} event(s) to:\n{self.storage.path}")

    def clear_session(self) -> None:
        self.buffer.clear()
        self.key_counts.clear()
        self.total_events = 0
        self.log_view.configure(state="normal")
        self.log_view.delete("1.0", "end")
        self.log_view.configure(state="disabled")
        self.storage.clear()
        self._append_log("Session cleared.")
        self._update_dashboard()

    def reset_session(self) -> None:
        self.session_started = datetime.now()
        self.clear_session()
        self._append_log("Session timer reset.")
        self._update_dashboard()

    def _set_monitoring(self, enabled: bool) -> None:
        self.monitoring = enabled
        state = "ON" if self.monitoring else "OFF"
        self.start_button.configure(state="disabled" if self.monitoring else "normal")
        self.stop_button.configure(state="normal" if self.monitoring else "disabled")
        self.status_label.configure(
            text=(
                f"Monitoring: {state} | Buffered: {len(self.buffer)} | "
                f"Total: {self.total_events} | Log File: {self.storage.path}"
            )
        )
        self.metric_cards["Status"]["value"].configure(text=state)
        self.metric_cards["Buffered"]["value"].configure(text=str(len(self.buffer)))
        self.metric_cards["Total Keys"]["value"].configure(text=str(self.total_events))
        self.metric_cards["Unique Keys"]["value"].configure(text=str(len(self.key_counts)))
        self._update_top_keys()

    def _update_dashboard(self) -> None:
        self.metric_cards["Status"]["value"].configure(text="ON" if self.monitoring else "OFF")
        self.metric_cards["Buffered"]["value"].configure(text=str(len(self.buffer)))
        self.metric_cards["Total Keys"]["value"].configure(text=str(self.total_events))
        self.metric_cards["Unique Keys"]["value"].configure(text=str(len(self.key_counts)))
        self._update_top_keys()
        self.status_label.configure(
            text=(
                f"Monitoring: {'ON' if self.monitoring else 'OFF'} | "
                f"Buffered: {len(self.buffer)} | Total: {self.total_events} | "
                f"Session started: {self.session_started.strftime('%H:%M:%S')}"
            )
        )

    def _update_top_keys(self) -> None:
        for row in self.top_keys_tree.get_children():
            self.top_keys_tree.delete(row)
        for key, count in self.key_counts.most_common(8):
            self.top_keys_tree.insert("", "end", values=(key, count))

    def _update_clock(self) -> None:
        self.title(f"Keyboard Event Monitoring System | Python | {datetime.now().strftime('%H:%M:%S')}")
        self.clock_job = self.after(1000, self._update_clock)

    def on_close(self) -> None:
        if self.buffer and messagebox.askyesno("Exit", "Save buffered events before closing?"):
            self.save_buffer()
        if self.clock_job is not None:
            self.after_cancel(self.clock_job)
        self.destroy()


if __name__ == "__main__":
    app = KeyboardEventMonitorApp()
    app.mainloop()
