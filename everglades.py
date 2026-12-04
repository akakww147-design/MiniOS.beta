#!/usr/bin/env python3
"""MiniOS 4 — Everglades beta desktop preview.

Kernel Browser uses tkinterweb for in-window HTML rendering when installed;
otherwise it safely opens web pages in the computer's default browser.
"""
from __future__ import annotations

import ast
import operator
import posixpath
import shlex
import subprocess
import sys
import tkinter as tk
import webbrowser
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk
from urllib.parse import urlparse

APP_NAME = "MiniOS 4 — Everglades"


class Everglades:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title(APP_NAME)
        root.geometry("1100x700")
        root.minsize(760, 520)
        self.started_at = datetime.now()
        self.menu_open = False
        self.open_windows: dict[str, tk.Toplevel] = {}
        self.cwd = "/home/guest"
        self.reset_files()
        self.theme = ("#172b43", "#e59668", "#17383b", "#183638")
        self.browser_view = None

        self.canvas = tk.Canvas(root, highlightthickness=0, bd=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        # Lower the widget using Tk's window-stacking command (Canvas.lower is
        # a different API and requires a canvas item id/tag).
        root.tk.call("lower", self.canvas._w)
        self.canvas.bind("<Configure>", self.draw_wallpaper)

        style = ttk.Style(root)
        style.configure("Dock.TFrame", background="#e8efe8")
        style.configure("Dock.TButton", font=("Segoe UI", 10, "bold"), padding=(8, 5))
        style.configure("Menu.TFrame", background="#182d34")
        style.configure("Menu.TButton", background="#182d34", foreground="#f1f3ed",
                        font=("Segoe UI", 10), anchor="w", padding=7)
        style.map("Menu.TButton", background=[("active", "#31504d")])

        apps = (("▤  Files", self.open_files), ("✎  Notes", self.open_notes),
                ("＋  Calculator", self.open_calculator), ("⌘  Terminal", self.open_terminal),
                ("▦  Settings", self.open_settings), ("🌐  Kernel Browser", self.open_browser))
        self.shortcuts = tk.Frame(root, bg="#203a3b")
        self.shortcuts.place(x=20, y=70)
        for label, callback in apps:
            tk.Button(self.shortcuts, text=label, command=callback, bg="#203a3b", fg="white",
                      activebackground="#31504d", activeforeground="white", relief="flat",
                      width=18, pady=7, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(pady=2)

        self.dock = ttk.Frame(root, style="Dock.TFrame", padding=(8, 6))
        self.dock.place(relx=.5, rely=1.0, anchor="s", y=-12)
        ttk.Button(self.dock, text="⊞ Start", style="Dock.TButton", command=self.toggle_menu).pack(side="left", padx=2)
        for label, callback in (("Files", self.open_files), ("Notes", self.open_notes),
                                ("Terminal", self.open_terminal), ("Browser", self.open_browser)):
            ttk.Button(self.dock, text=label, style="Dock.TButton", command=callback).pack(side="left", padx=2)
        self.clock = ttk.Label(self.dock, text="", background="#e8efe8", foreground="#183e42",
                               font=("Segoe UI", 10, "bold"), padding=(10, 5))
        self.clock.pack(side="left")

        self.start_menu = ttk.Frame(root, style="Menu.TFrame", padding=12)
        ttk.Label(self.start_menu, text="EVERGLADES  ·  MINIOS 4", background="#182d34",
                  foreground="#fff3dd", font=("Segoe UI", 13, "bold")).pack(fill="x", pady=(2, 4))
        self.menu_datetime = ttk.Label(self.start_menu, text="", background="#182d34",
                                       foreground="#c4d5ca", font=("Segoe UI", 10))
        self.menu_datetime.pack(anchor="w", pady=(0, 9))
        ttk.Label(self.start_menu, text="APPS", background="#182d34", foreground="#91b3a5",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 3))
        app_grid = ttk.Frame(self.start_menu, style="Menu.TFrame")
        app_grid.pack(fill="x")
        for i, (label, callback) in enumerate(apps):
            ttk.Button(app_grid, text=label, style="Menu.TButton",
                       command=lambda cb=callback: self.menu_launch(cb)).grid(
                           row=i//2, column=i%2, sticky="ew", padx=2, pady=2)
        app_grid.columnconfigure(0, weight=1)
        app_grid.columnconfigure(1, weight=1)
        ttk.Separator(self.start_menu).pack(fill="x", pady=8)
        ttk.Label(self.start_menu, text="POWER", background="#182d34", foreground="#91b3a5",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 3))
        actions = ttk.Frame(self.start_menu, style="Menu.TFrame")
        actions.pack(fill="x")
        for i, (label, callback) in enumerate((
                ("⏻  Shut down preview", self.exit_preview),
                ("⏻  Shut down computer…", self.shutdown_computer),
                ("☾  Sleep preview", self.sleep_preview),
                ("↻  Restart preview", self.restart_preview))):
            ttk.Button(actions, text=label, style="Menu.TButton",
                       command=lambda cb=callback: self.menu_launch(cb)).grid(
                           row=i//2, column=i%2, sticky="ew", padx=2, pady=2)
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        ttk.Button(self.start_menu, text="About MiniOS 4", style="Menu.TButton",
                   command=lambda: self.menu_launch(self.show_about)).pack(fill="x", pady=(6, 0))
        self.start_menu.place_forget()

        root.bind("<Escape>", lambda _event: self.close_menu())
        self.update_clock()

    @staticmethod
    def mix(a: str, b: str, amount: float) -> str:
        first = tuple(int(a[i:i+2], 16) for i in (1, 3, 5))
        second = tuple(int(b[i:i+2], 16) for i in (1, 3, 5))
        return "#" + "".join(f"{round(x+(y-x)*amount):02x}" for x, y in zip(first, second))

    def draw_wallpaper(self, _event=None) -> None:
        c = self.canvas
        w, h = max(c.winfo_width(), 1), max(c.winfo_height(), 1)
        c.delete("wallpaper")
        top, bottom, water, tree = self.theme
        horizon = int(h*.62)
        for y in range(horizon):
            c.create_line(0, y, w, y, fill=self.mix(top, bottom, y/max(horizon, 1)), tags="wallpaper")
        sx, sy = int(w*.77), int(h*.42)
        for radius, color in ((92, "#e8a878"), (72, "#f0b887"), (50, "#f6c99a"), (26, "#ffe3ad")):
            c.create_oval(sx-radius, sy-radius, sx+radius, sy+radius, fill=color, outline="", tags="wallpaper")
        c.create_rectangle(0, horizon, w, h, fill=water, outline="", tags="wallpaper")
        c.create_polygon(0, horizon+12, w*.12, horizon-4, w*.25, horizon+13,
                         w*.39, horizon-12, w*.53, horizon+10, w*.71, horizon-7,
                         w*.86, horizon+8, w, horizon-5, w, horizon+48, 0, horizon+48,
                         fill="#183b3d", outline="", tags="wallpaper")
        for xf, scale in ((.08, .85), (.24, 1.0), (.48, .72), (.91, .95)):
            x, base = int(w*xf), horizon+72
            trunk_h, trunk_w = int(h*.30*scale), max(5, int(12*scale))
            c.create_polygon(x-trunk_w, base, x-trunk_w//2, base-trunk_h,
                             x+trunk_w//2, base-trunk_h, x+trunk_w, base,
                             fill="#162f31", outline="", tags="wallpaper")
            for k in range(5):
                cy, radius = base-trunk_h+int(k*trunk_h*.12), int((42-k*4)*scale)
                c.create_oval(x-radius, cy-radius//2, x+radius, cy+radius//2,
                              fill=tree, outline="", tags="wallpaper")
        c.create_rectangle(0, 0, w, 52, fill="#13242a", outline="", tags="wallpaper")
        c.create_text(24, 26, anchor="w", text="EVERGLADES", fill="#f4f4ed",
                      font=("Segoe UI", 13, "bold"), tags="wallpaper")
        c.create_text(w-22, 26, anchor="e", text="MINIOS 4  ·  BETA", fill="#e6ece5",
                      font=("Segoe UI", 10, "bold"), tags="wallpaper")
        c.tag_lower("wallpaper")

    def update_clock(self) -> None:
        now = datetime.now()
        self.clock.configure(text=now.strftime("%a  %H:%M"))
        self.menu_datetime.configure(text=now.strftime("%A, %B %d  ·  %I:%M:%S %p"))
        self.root.after(1000, self.update_clock)

    def toggle_menu(self) -> None:
        if self.menu_open:
            self.close_menu()
        else:
            self.menu_open = True
            self.start_menu.place(relx=.02, rely=1.0, anchor="sw", y=-70, width=350)
            self.start_menu.lift()

    def close_menu(self) -> None:
        self.menu_open = False
        self.start_menu.place_forget()

    def menu_launch(self, callback) -> None:
        self.close_menu()
        callback()

    def open_window(self, key: str, title: str, size: str = "650x430") -> tk.Toplevel:
        existing = self.open_windows.get(key)
        if existing and existing.winfo_exists():
            existing.deiconify(); existing.lift(); existing.focus_force()
            return existing
        window = tk.Toplevel(self.root)
        window.title(title); window.geometry(size); window.minsize(420, 280)
        self.open_windows[key] = window
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window(key))
        return window

    def close_window(self, key: str) -> None:
        window = self.open_windows.pop(key, None)
        if window and window.winfo_exists():
            window.destroy()

    def reset_files(self) -> None:
        self.directories = {"/", "/home", "/home/guest", "/documents"}
        self.files = {"/home/guest/welcome.txt": "Welcome to Everglades! Type help in Terminal.\n",
                      "/documents/readme.txt": "Virtual files reset when this preview closes.\n"}
        self.cwd = "/home/guest"

    def resolve_path(self, value: str) -> str:
        if not value: return self.cwd
        return posixpath.normpath(value if value.startswith("/") else posixpath.join(self.cwd, value))

    def open_terminal(self) -> None:
        win = self.open_window("terminal", "Everglades Terminal", "720x470")
        if getattr(win, "terminal_ready", False): return
        win.terminal_ready = True
        frame = ttk.Frame(win, padding=8); frame.pack(fill="both", expand=True)
        output = tk.Text(frame, bg="#0b1117", fg="#d7e3ea", insertbackground="white",
                         font=("Consolas", 10), wrap="word", state="disabled")
        output.pack(fill="both", expand=True)
        row = ttk.Frame(frame); row.pack(fill="x", pady=(8, 0))
        prompt = ttk.Label(row, text=f"guest@everglades:{self.cwd}$"); prompt.pack(side="left", padx=(0, 6))
        entry = ttk.Entry(row, font=("Consolas", 10)); entry.pack(side="left", fill="x", expand=True)

        def write(value=""):
            output.configure(state="normal"); output.insert("end", value+"\n")
            output.see("end"); output.configure(state="disabled")

        def run_command(_event=None):
            line = entry.get().strip(); entry.delete(0, "end")
            if not line: return "break"
            write(prompt.cget("text")+" "+line)
            try: parts = shlex.split(line)
            except ValueError as exc: write("parse error: "+str(exc)); return "break"
            cmd, args = parts[0].lower(), parts[1:]
            if cmd in ("help", "?"): write("Commands: help, clear, echo, date, time, pwd, ls, browser, apps, exit")
            elif cmd in ("clear", "cls"):
                output.configure(state="normal"); output.delete("1.0", "end"); output.configure(state="disabled")
            elif cmd == "echo": write(" ".join(args))
            elif cmd == "date": write(datetime.now().strftime("%Y-%m-%d"))
            elif cmd == "time": write(datetime.now().strftime("%H:%M:%S"))
            elif cmd == "pwd": write(self.cwd)
            elif cmd in ("ls", "dir"):
                prefix = "/" if self.cwd == "/" else self.cwd+"/"
                names = {p[len(prefix):].split("/")[0]+("/" if p in self.directories else "")
                         for p in list(self.directories)+list(self.files)
                         if p != self.cwd and p.startswith(prefix) and p[len(prefix):]}
                write("  ".join(sorted(names)) if names else "(empty)")
            elif cmd == "browser": self.open_browser()
            elif cmd == "apps": write("Files  Notes  Calculator  Settings  Terminal  Kernel Browser")
            elif cmd == "exit": self.close_window("terminal")
            else: write(cmd+": command not found. Type help.")
            prompt.configure(text=f"guest@everglades:{self.cwd}$"); entry.focus_set()
            return "break"
        entry.bind("<Return>", run_command)
        ttk.Button(row, text="Run", command=run_command).pack(side="left", padx=(6, 0))
        write("Everglades Terminal — simulated commands only."); write('Type "help" to get started.')
        entry.focus_set()

    def open_files(self) -> None:
        win = self.open_window("files", "Everglades Files", "620x440")
        if getattr(win, "files_ready", False): self.refresh_file_list(win); return
        win.files_ready = True
        bar = ttk.Frame(win, padding=8); bar.pack(fill="x")
        ttk.Button(bar, text="New folder", command=lambda: self.create_item(win, True)).pack(side="left", padx=3)
        ttk.Button(bar, text="New file", command=lambda: self.create_item(win, False)).pack(side="left", padx=3)
        ttk.Button(bar, text="Open / edit", command=lambda: self.edit_selected(win)).pack(side="left", padx=3)
        ttk.Button(bar, text="Delete", command=lambda: self.delete_selected(win)).pack(side="left", padx=3)
        win.location = ttk.Label(win, text=self.cwd, padding=(10, 0)); win.location.pack(anchor="w")
        frame = ttk.Frame(win, padding=8); frame.pack(fill="both", expand=True)
        win.listbox = tk.Listbox(frame, font=("Segoe UI", 11))
        scroll = ttk.Scrollbar(frame, orient="vertical", command=win.listbox.yview)
        win.listbox.configure(yscrollcommand=scroll.set)
        win.listbox.pack(side="left", fill="both", expand=True); scroll.pack(side="right", fill="y")
        win.listbox.bind("<Double-Button-1>", lambda _e: self.edit_selected(win))
        self.refresh_file_list(win)

    def refresh_file_list(self, win) -> None:
        win.location.configure(text=self.cwd); win.listbox.delete(0, "end")
        prefix = "/" if self.cwd == "/" else self.cwd+"/"
        entries = []
        for folder in self.directories:
            if folder != self.cwd and folder.startswith(prefix):
                rest = folder[len(prefix):]
                if rest and "/" not in rest: entries.append((rest+"/", True))
        for file in self.files:
            if file.startswith(prefix):
                rest = file[len(prefix):]
                if rest and "/" not in rest: entries.append((rest, False))
        for name, folder in sorted(entries, key=lambda x: (not x[1], x[0].lower())): win.listbox.insert("end", name)

    def selected_file(self, win):
        selection = win.listbox.curselection()
        if not selection: return None
        name = win.listbox.get(selection[0]); folder = name.endswith("/")
        return self.resolve_path(name[:-1] if folder else name), folder

    def create_item(self, win, folder: bool) -> None:
        name = simpledialog.askstring("Create", "Folder name:" if folder else "File name:", parent=win)
        if not name: return
        name = name.strip(); target = self.resolve_path(name)
        if not name or "/" in name or target in self.directories or target in self.files:
            messagebox.showerror("Create", "Use a new name without slashes.", parent=win); return
        if folder: self.directories.add(target)
        else: self.files[target] = ""
        self.refresh_file_list(win)
        if not folder: self.open_notes(target)

    def edit_selected(self, win) -> None:
        selected = self.selected_file(win)
        if not selected: return
        path, folder = selected
        if folder: self.cwd = path; self.refresh_file_list(win)
        else: self.open_notes(path)

    def delete_selected(self, win) -> None:
        selected = self.selected_file(win)
        if not selected: return
        path, folder = selected
        if folder: messagebox.showinfo("Delete", "Folder deletion is unavailable in this beta.", parent=win)
        elif messagebox.askyesno("Delete file", f"Delete {posixpath.basename(path)}?", parent=win):
            self.files.pop(path, None); self.refresh_file_list(win)

    def open_notes(self, path="/home/guest/notes.txt") -> None:
        path = self.resolve_path(path); self.files.setdefault(path, "")
        win = self.open_window("notes:"+path, "Everglades Notes — "+posixpath.basename(path), "620x440")
        if getattr(win, "notes_ready", False): return
        win.notes_ready = True
        bar = ttk.Frame(win, padding=8); bar.pack(fill="x")
        ttk.Label(bar, text=path).pack(side="left")
        editor = tk.Text(win, wrap="word", font=("Segoe UI", 11), undo=True)
        editor.pack(fill="both", expand=True, padx=8, pady=(0, 8)); editor.insert("1.0", self.files[path])
        ttk.Button(bar, text="Save", command=lambda: self.save_note(path, editor)).pack(side="right")

    def save_note(self, path, editor) -> None:
        self.files[path] = editor.get("1.0", "end-1c")
        messagebox.showinfo("Notes", "Saved to virtual storage for this session.")

    def open_calculator(self) -> None:
        win = self.open_window("calculator", "Everglades Calculator", "360x300")
        if getattr(win, "calculator_ready", False): return
        win.calculator_ready = True
        frame = ttk.Frame(win, padding=14); frame.pack(fill="both", expand=True)
        expression = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=expression, font=("Consolas", 18), justify="right")
        entry.pack(fill="x", pady=(0, 8)); result = ttk.Label(frame, text="Example: (12 + 8) * 3")
        result.pack(fill="x", pady=5)
        grid = ttk.Frame(frame); grid.pack(fill="both", expand=True)
        keys = ("7", "8", "9", "/", "4", "5", "6", "*", "1", "2", "3", "-", "0", ".", "C", "+")
        for i, key in enumerate(keys):
            ttk.Button(grid, text=key, command=lambda k=key: expression.set("" if k == "C" else expression.get()+k)).grid(row=i//4, column=i%4, sticky="nsew", padx=2, pady=2)
        ttk.Button(grid, text="=", command=lambda: self.calculate(expression, result)).grid(row=4, column=0, columnspan=4, sticky="nsew", padx=2, pady=2)
        for i in range(4): grid.columnconfigure(i, weight=1)
        for i in range(5): grid.rowconfigure(i, weight=1)
        entry.bind("<Return>", lambda _e: self.calculate(expression, result))

    @staticmethod
    def safe_calculate(text: str):
        ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
               ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos}
        def visit(node):
            if isinstance(node, ast.Expression): return visit(node.body)
            if isinstance(node, ast.Constant) and type(node.value) in (int, float): return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in ops: return ops[type(node.op)](visit(node.left), visit(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in ops: return ops[type(node.op)](visit(node.operand))
            raise ValueError("Only numbers and +, -, *, / are supported.")
        if len(text) > 100: raise ValueError("Expression too long")
        return visit(ast.parse(text, mode="eval"))

    def calculate(self, expression, result) -> None:
        try: answer = self.safe_calculate(expression.get())
        except (ValueError, ZeroDivisionError, SyntaxError, OverflowError) as exc: result.configure(text=f"Error: {exc}")
        else: expression.set(str(answer)); result.configure(text=f"= {answer}")

    def open_settings(self) -> None:
        win = self.open_window("settings", "Everglades Settings", "420x340")
        if getattr(win, "settings_ready", False): return
        win.settings_ready = True
        frame = ttk.Frame(win, padding=18); frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Personalization", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        themes = (("Everglades Sunset", ("#172b43", "#e59668", "#17383b", "#183638")),
                  ("Blue Hour", ("#10253d", "#6e91a1", "#12343f", "#183b3e")),
                  ("Marsh Morning", ("#415b58", "#c6b28a", "#34534c", "#23483b")))
        for name, colors in themes:
            ttk.Button(frame, text=name, command=lambda c=colors: self.set_theme(c)).pack(fill="x", pady=4)
        ttk.Label(frame, text="Browser uses tkinterweb when installed; otherwise it opens pages in your default browser.",
                  wraplength=360).pack(anchor="w", pady=12)

    def set_theme(self, values) -> None:
        self.theme = values
        self.draw_wallpaper()

    def open_browser(self) -> None:
        win = self.open_window("kernel-browser", "Kernel Browser", "950x650")
        if getattr(win, "browser_ready", False): return
        win.browser_ready = True
        try:
            from tkinterweb import HtmlFrame
            embedded = True
        except ImportError:
            HtmlFrame = None
            embedded = False

        toolbar = ttk.Frame(win, padding=8); toolbar.pack(fill="x")
        address = ttk.Entry(toolbar, font=("Segoe UI", 11)); address.pack(side="left", fill="x", expand=True, padx=4)
        status = ttk.Label(win, text="Kernel Browser · enter a web address", padding=(8, 5)); status.pack(fill="x", side="bottom")
        view = None
        if embedded:
            try:
                view = HtmlFrame(win, messages_enabled=False)
                view.pack(fill="both", expand=True, padx=8, pady=(0, 8))
                self.browser_view = view
            except Exception:
                view = None
                embedded = False
        if view is None:
            fallback = tk.Text(win, wrap="word", bg="#f7f8f5", fg="#172026", font=("Segoe UI", 11), height=12)
            fallback.pack(fill="both", expand=True, padx=12, pady=12)
            fallback.insert("1.0", "Kernel Browser\n\nPages open in your default web browser for full HTML, CSS, and JavaScript support.\n\nInstall tkinterweb for basic in-window HTML rendering:\npy -m pip install tkinterweb")
            fallback.configure(state="disabled")

        def navigate(_event=None):
            value = address.get().strip()
            if not value: return "break"
            if "://" not in value: value = "https://"+value
            parsed = urlparse(value)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                status.configure(text="Enter a valid http:// or https:// web address")
                return "break"
            address.delete(0, "end"); address.insert(0, value)
            status.configure(text="Loading "+value)
            if view is not None:
                try:
                    view.load_website(value)
                    status.configure(text="Loaded "+value+" · JavaScript support depends on tkinterweb")
                except Exception as exc:
                    status.configure(text="Embedded load failed: "+str(exc))
                    webbrowser.open(value)
            else:
                opened = webbrowser.open(value, new=2)
                status.configure(text="Opened in your default browser" if opened else "Could not open the default browser")
            return "break"

        def home():
            address.delete(0, "end"); address.insert(0, "https://www.wikipedia.org")
            navigate()

        ttk.Button(toolbar, text="←", width=3, command=lambda: self.browser_history("back", status)).pack(side="left")
        ttk.Button(toolbar, text="→", width=3, command=lambda: self.browser_history("forward", status)).pack(side="left")
        ttk.Button(toolbar, text="Home", command=home).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Go", command=navigate).pack(side="left")
        address.bind("<Return>", navigate)
        if view is None:
            status.configure(text="Full web browsing opens externally. Install tkinterweb for basic embedded HTML.")

    def browser_history(self, direction: str, status) -> None:
        view = self.browser_view
        if view is None:
            status.configure(text="Back/forward are available with tkinterweb installed.")
            return
        method = getattr(view, "go_back" if direction == "back" else "go_forward", None)
        if method:
            try: method()
            except Exception as exc: status.configure(text="Browser navigation error: "+str(exc))

    def sleep_preview(self) -> None:
        self.root.iconify()

    def restart_preview(self) -> None:
        if not messagebox.askyesno("Restart preview", "Restart Everglades and reset temporary virtual files?"):
            return
        self.reset_files()
        for key in list(self.open_windows): self.close_window(key)
        self.cwd = "/home/guest"
        messagebox.showinfo("Restarted", "Everglades preview restarted. Temporary files were reset.")

    def shutdown_computer(self) -> None:
        if not sys.platform.startswith("win"):
            messagebox.showinfo("Computer shutdown", "Computer shutdown is only configured for Windows.")
            return
        confirmed = messagebox.askyesno(
            "Shut down Windows?",
            "This will shut down the entire computer in 30 seconds. Save your work first.\n\n"
            "To cancel during the countdown, run: shutdown /a",
            icon="warning", parent=self.root)
        if not confirmed: return
        try:
            subprocess.Popen(["shutdown", "/s", "/t", "30"], shell=False,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            messagebox.showinfo("Shutdown scheduled", "Windows shutdown is scheduled in 30 seconds. Use 'shutdown /a' to cancel.")
        except OSError as exc:
            messagebox.showerror("Shutdown failed", str(exc))

    def show_about(self) -> None:
        messagebox.showinfo("About MiniOS 4", "MiniOS 4 — Everglades beta\n\nA Tkinter desktop preview, not a replacement for Windows.")

    def exit_preview(self) -> None:
        if messagebox.askyesno("Close preview", "Close Everglades?", parent=self.root): self.root.destroy()


def main() -> None:
    root = tk.Tk()
    Everglades(root)
    root.mainloop()


if __name__ == "__main__":
    main()
