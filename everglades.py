#!/usr/bin/env python3
"""MiniOS 4 — Everglades beta preview.

An interactive Tkinter desktop demo: Start menu, dock, terminal, virtual files,
Notes, Calculator, Settings, themes, and clock. It is a virtual preview and
does not run host shell commands or power off Windows.
"""

from __future__ import annotations

import ast
import operator
import posixpath
import shlex
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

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
        self.theme = {
            "sky_top": "#172b43",
            "sky_bottom": "#e59668",
            "water": "#17383b",
            "tree": "#183638",
        }

        self.canvas = tk.Canvas(root, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.canvas.lower()
        self.canvas.bind("<Configure>", self.draw_wallpaper)

        style = ttk.Style(root)
        style.configure("Dock.TFrame", background="#e8efe8")
        style.configure("Dock.TButton", font=("Segoe UI", 10, "bold"), padding=(8, 5))
        style.configure("Menu.TFrame", background="#182d34")
        style.configure("Menu.TButton", background="#182d34", foreground="#f1f3ed",
                        font=("Segoe UI", 10), anchor="w", padding=7)
        style.map("Menu.TButton", background=[("active", "#31504d")])

        shortcuts = (
            ("▤  Files", self.open_files),
            ("✎  Notes", self.open_notes),
            ("＋  Calculator", self.open_calculator),
            ("⌘  Terminal", self.open_terminal),
            ("▦  Settings", self.open_settings),
        )
        self.shortcuts = tk.Frame(root, bg="#203a3b")
        self.shortcuts.place(x=20, y=70)
        for text, callback in shortcuts:
            tk.Button(self.shortcuts, text=text, command=callback, bg="#203a3b",
                      fg="white", activebackground="#31504d", activeforeground="white",
                      relief="flat", width=16, pady=8,
                      font=("Segoe UI", 10, "bold"), cursor="hand2").pack(pady=3)

        self.dock = ttk.Frame(root, style="Dock.TFrame", padding=(8, 6))
        self.dock.place(relx=.5, rely=1.0, anchor="s", y=-12)
        ttk.Button(self.dock, text="⊞ Start", style="Dock.TButton", command=self.toggle_menu).pack(side="left", padx=2)
        ttk.Button(self.dock, text="Files", style="Dock.TButton", command=self.open_files).pack(side="left", padx=2)
        ttk.Button(self.dock, text="Notes", style="Dock.TButton", command=self.open_notes).pack(side="left", padx=2)
        ttk.Button(self.dock, text="Terminal", style="Dock.TButton", command=self.open_terminal).pack(side="left", padx=2)
        self.clock = ttk.Label(self.dock, text="", background="#e8efe8", foreground="#183e42",
                               font=("Segoe UI", 10, "bold"), padding=(10, 5))
        self.clock.pack(side="left")

        self.start_menu = ttk.Frame(root, style="Menu.TFrame", padding=10)
        ttk.Label(self.start_menu, text="Everglades · MiniOS 4", background="#182d34",
                  foreground="#fff3dd", font=("Segoe UI", 12, "bold")).pack(fill="x", pady=(2, 8))
        for name, callback in (
            ("Files", self.open_files), ("Notes", self.open_notes),
            ("Calculator", self.open_calculator), ("Settings", self.open_settings),
            ("Terminal", self.open_terminal), ("About MiniOS 4", self.show_about),
        ):
            ttk.Button(self.start_menu, text=name, style="Menu.TButton",
                       command=lambda cb=callback: self.menu_launch(cb)).pack(fill="x")
        ttk.Separator(self.start_menu).pack(fill="x", pady=6)
        ttk.Button(self.start_menu, text="Close Everglades", style="Menu.TButton",
                   command=lambda: self.menu_launch(self.exit_preview)).pack(fill="x")

        root.bind("<Escape>", lambda _event: self.close_menu())
        self.update_clock()

    @staticmethod
    def mix(a: str, b: str, amount: float) -> str:
        first = tuple(int(a[index:index + 2], 16) for index in (1, 3, 5))
        second = tuple(int(b[index:index + 2], 16) for index in (1, 3, 5))
        return "#" + "".join(f"{round(x + (y - x) * amount):02x}" for x, y in zip(first, second))

    def draw_wallpaper(self, _event: tk.Event | None = None) -> None:
        canvas = self.canvas
        width = max(canvas.winfo_width(), 1)
        height = max(canvas.winfo_height(), 1)
        canvas.delete("wallpaper")

        horizon = int(height * .62)
        for y in range(horizon):
            amount = y / max(horizon, 1)
            canvas.create_line(0, y, width, y,
                               fill=self.mix(self.theme["sky_top"], self.theme["sky_bottom"], amount),
                               tags="wallpaper")

        sun_x, sun_y = int(width * .77), int(height * .42)
        for radius, color in ((92, "#e8a878"), (72, "#f0b887"), (50, "#f6c99a"), (26, "#ffe3ad")):
            canvas.create_oval(sun_x-radius, sun_y-radius, sun_x+radius, sun_y+radius,
                               fill=color, outline="", tags="wallpaper")

        canvas.create_rectangle(0, horizon, width, height,
                                fill=self.theme["water"], outline="", tags="wallpaper")
        canvas.create_polygon(0, horizon+12, width*.12, horizon-4, width*.25, horizon+13,
                              width*.39, horizon-12, width*.53, horizon+10,
                              width*.71, horizon-7, width*.86, horizon+8,
                              width, horizon-5, width, horizon+48, 0, horizon+48,
                              fill="#183b3d", outline="", tags="wallpaper")

        for index in range(24):
            y = int(horizon + 65 + index * (height-horizon-75) / 24)
            x = (index * 137 + 43) % width
            canvas.create_line(x, y, min(width, x+20+(index%5)*11), y,
                               fill="#52716a", tags="wallpaper")

        for x_factor, scale in ((.08, .85), (.24, 1.0), (.48, .72), (.91, .95)):
            x = int(width*x_factor)
            base = horizon + 72
            trunk_height = int(height*.30*scale)
            trunk_width = max(5, int(12*scale))
            canvas.create_polygon(x-trunk_width, base, x-trunk_width//2, base-trunk_height,
                                  x+trunk_width//2, base-trunk_height, x+trunk_width, base,
                                  fill="#162f31", outline="", tags="wallpaper")
            for branch in range(5):
                branch_y = base-trunk_height+int(branch*trunk_height*.12)
                radius = int((42-branch*4)*scale)
                canvas.create_oval(x-radius, branch_y-radius//2, x+radius, branch_y+radius//2,
                                   fill=self.theme["tree"], outline="", tags="wallpaper")

            for dx in (-20, -8, 8, 20):
                canvas.create_line(x+dx*scale, base-trunk_height+15,
                                   x+dx*scale, base-trunk_height+int(50*scale),
                                   fill="#355346", width=2, tags="wallpaper")

        for index in range(55):
            x = int(index*width/54)
            base = height-(index*17%30)
            grass_height = int(20+(index*29%max(25, int(height*.1))))
            lean = (index%2)*12-6
            canvas.create_line(x, base, x+lean, base-grass_height,
                               fill="#102a2b", width=2, tags="wallpaper")

        canvas.create_rectangle(0, 0, width, 52, fill="#13242a", outline="", tags="wallpaper")
        canvas.create_text(24, 26, anchor="w", text="◉  EVERGLADES",
                           fill="#f4f4ed", font=("Segoe UI", 13, "bold"), tags="wallpaper")
        canvas.create_text(width-22, 26, anchor="e", text="MINIOS 4  ·  BETA",
                           fill="#e6ece5", font=("Segoe UI", 10, "bold"), tags="wallpaper")
        canvas.tag_lower("wallpaper")

    def update_clock(self) -> None:
        self.clock.configure(text=datetime.now().strftime("%a  %H:%M"))
        self.root.after(1000, self.update_clock)

    def toggle_menu(self) -> None:
        if self.menu_open:
            self.close_menu()
        else:
            self.menu_open = True
            self.start_menu.place(relx=.5, rely=1.0, anchor="s", y=-70, width=260)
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
            existing.deiconify()
            existing.lift()
            existing.focus_force()
            return existing
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry(size)
        window.minsize(420, 280)
        self.open_windows[key] = window
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window(key))
        return window

    def close_window(self, key: str) -> None:
        window = self.open_windows.pop(key, None)
        if window and window.winfo_exists():
            window.destroy()

    def reset_files(self) -> None:
        self.directories = {"/", "/home", "/home/guest", "/documents"}
        self.files = {
            "/home/guest/welcome.txt": "Welcome to Everglades! Type help in Terminal to explore.\n",
            "/documents/readme.txt": "This is a virtual file. Files reset when the preview closes.\n",
        }
        self.cwd = "/home/guest"

    def resolve_path(self, value: str) -> str:
        if not value:
            return self.cwd
        if value.startswith("/"):
            return posixpath.normpath(value)
        return posixpath.normpath(posixpath.join(self.cwd, value))

    def open_terminal(self) -> None:
        window = self.open_window("terminal", "Everglades Terminal", "720x470")
        if getattr(window, "terminal_ready", False):
            return
        window.terminal_ready = True

        frame = ttk.Frame(window, padding=8)
        frame.pack(fill="both", expand=True)
        output = tk.Text(frame, bg="#0b1117", fg="#d7e3ea", insertbackground="white",
                         font=("Consolas", 10), wrap="word", state="disabled")
        output.pack(fill="both", expand=True)

        input_row = ttk.Frame(frame)
        input_row.pack(fill="x", pady=(8, 0))
        prompt = ttk.Label(input_row, text=f"guest@everglades:{self.cwd}$")
        prompt.pack(side="left", padx=(0, 6))
        entry = ttk.Entry(input_row, font=("Consolas", 10))
        entry.pack(side="left", fill="x", expand=True)

        def write(text: str = "") -> None:
            output.configure(state="normal")
            output.insert("end", text + "\n")
            output.see("end")
            output.configure(state="disabled")

        def run_command(_event=None):
            line = entry.get().strip()
            entry.delete(0, "end")
            if not line:
                return "break"
            write(f"{prompt.cget('text')} {line}")

            try:
                pieces = shlex.split(line)
            except ValueError as error:
                write(f"parse error: {error}")
                return "break"

            command, arguments = pieces[0].lower(), pieces[1:]
            if command in ("help", "?"):
                write("help  clear  echo  date  time  uptime  version")
                write("pwd  ls  cd  mkdir  touch  cat  write  rm")
                write("apps  sleep  restart  exit  shutdown")
                write("Files are virtual. No host shell or power commands are run.")
            elif command in ("clear", "cls"):
                output.configure(state="normal")
                output.delete("1.0", "end")
                output.configure(state="disabled")
            elif command == "echo":
                write(" ".join(arguments))
            elif command == "date":
                write(datetime.now().strftime("%Y-%m-%d"))
            elif command == "time":
                write(datetime.now().strftime("%H:%M:%S"))
            elif command in ("version", "ver"):
                write(APP_NAME)
            elif command == "uptime":
                elapsed = datetime.now() - self.started_at
                write(str(elapsed).split(".")[0])
            elif command == "pwd":
                write(self.cwd)
            elif command in ("ls", "dir"):
                self.terminal_list(write)
            elif command == "cd":
                target = self.resolve_path(arguments[0] if arguments else "/home/guest")
                if target in self.directories:
                    self.cwd = target
                else:
                    write(f"cd: no such directory: {target}")
            elif command == "mkdir":
                self.terminal_mkdir(arguments, write)
            elif command == "touch":
                self.terminal_touch(arguments, write)
            elif command == "cat":
                self.terminal_cat(arguments, write)
            elif command == "write":
                self.terminal_write(arguments, write)
            elif command in ("rm", "del"):
                self.terminal_remove(arguments, write)
            elif command == "apps":
                write("Files  Notes  Calculator  Settings  Terminal")
            elif command == "sleep":
                write("Preview window minimized (simulated sleep).")
                window.after(250, window.iconify)
            elif command == "restart":
                if messagebox.askyesno("Restart preview", "Reset virtual files and restart this session?", parent=window):
                    self.reset_files()
                    write("Virtual session reset.")
            elif command == "exit":
                self.close_window("terminal")
            elif command == "shutdown":
                write("Shutdown is disabled in this preview. No Windows action was taken.")
            elif command == "wake":
                window.deiconify()
                write("Preview awake.")
            else:
                write(f"{command}: command not found. Type help.")

            prompt.configure(text=f"guest@everglades:{self.cwd}$")
            entry.focus_set()
            return "break"

        entry.bind("<Return>", run_command)
        ttk.Button(input_row, text="Run", command=run_command).pack(side="left", padx=(6, 0))
        write("Everglades Terminal — virtual commands only.")
        write('Type "help" to get started.')
        entry.focus_set()

    def terminal_list(self, write) -> None:
        prefix = "/" if self.cwd == "/" else self.cwd + "/"
        entries: set[str] = set()
        for directory in self.directories:
            if directory != self.cwd and directory.startswith(prefix):
                rest = directory[len(prefix):]
                if rest and "/" not in rest:
                    entries.add(rest + "/")
        for filename in self.files:
            if filename.startswith(prefix):
                rest = filename[len(prefix):]
                if rest and "/" not in rest:
                    entries.add(rest)
        write("  ".join(sorted(entries)) if entries else "(empty)")

    def terminal_mkdir(self, arguments, write) -> None:
        if len(arguments) != 1:
            write("usage: mkdir <folder>")
            return
        target = self.resolve_path(arguments[0])
        if target in self.directories or target in self.files:
            write("already exists")
        elif posixpath.dirname(target) not in self.directories:
            write("parent directory does not exist")
        else:
            self.directories.add(target)
            write(f"created {target}")

    def terminal_touch(self, arguments, write) -> None:
        if len(arguments) != 1:
            write("usage: touch <file>")
            return
        target = self.resolve_path(arguments[0])
        if posixpath.dirname(target) not in self.directories:
            write("parent directory does not exist")
        elif target in self.directories:
            write("that path is a directory")
        else:
            self.files.setdefault(target, "")
            write(f"created {target}")

    def terminal_cat(self, arguments, write) -> None:
        if len(arguments) != 1:
            write("usage: cat <file>")
            return
        target = self.resolve_path(arguments[0])
        if target not in self.files:
            write("file not found")
        else:
            for line in self.files[target].splitlines():
                write(line)

    def terminal_write(self, arguments, write) -> None:
        if len(arguments) < 2:
            write('usage: write <file> "text"')
            return
        target = self.resolve_path(arguments[0])
        if posixpath.dirname(target) not in self.directories:
            write("parent directory does not exist")
        elif target in self.directories:
            write("that path is a directory")
        else:
            self.files[target] = " ".join(arguments[1:]) + "\n"
            write(f"saved {target}")

    def terminal_remove(self, arguments, write) -> None:
        if len(arguments) != 1:
            write("usage: rm <file>")
            return
        target = self.resolve_path(arguments[0])
        if target in self.files:
            del self.files[target]
            write(f"removed {target}")
        else:
            write("file not found")

    def open_files(self) -> None:
        window = self.open_window("files", "Everglades Files", "620x440")
        if getattr(window, "files_ready", False):
            self.refresh_file_list(window)
            return
        window.files_ready = True

        toolbar = ttk.Frame(window, padding=8)
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="New folder", command=lambda: self.create_folder(window)).pack(side="left", padx=3)
        ttk.Button(toolbar, text="New text file", command=lambda: self.create_file(window)).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Open / edit", command=lambda: self.edit_selected(window)).pack(side="left", padx=3)
        ttk.Button(toolbar, text="Delete", command=lambda: self.delete_selected(window)).pack(side="left", padx=3)

        window.location = ttk.Label(window, text=self.cwd, padding=(10, 0))
        window.location.pack(anchor="w")
        frame = ttk.Frame(window, padding=8)
        frame.pack(fill="both", expand=True)
        window.listbox = tk.Listbox(frame, font=("Segoe UI", 11), activestyle="dotbox")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=window.listbox.yview)
        window.listbox.configure(yscrollcommand=scroll.set)
        window.listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        window.listbox.bind("<Double-Button-1>", lambda _event: self.edit_selected(window))
        self.refresh_file_list(window)

    def refresh_file_list(self, window) -> None:
        if not window.winfo_exists():
            return
        window.location.configure(text=self.cwd)
        window.listbox.delete(0, "end")
        prefix = "/" if self.cwd == "/" else self.cwd + "/"
        entries: list[tuple[str, bool]] = []
        for directory in self.directories:
            if directory != self.cwd and directory.startswith(prefix):
                rest = directory[len(prefix):]
                if rest and "/" not in rest:
                    entries.append((rest + "/", True))
        for filename in self.files:
            if filename.startswith(prefix):
                rest = filename[len(prefix):]
                if rest and "/" not in rest:
                    entries.append((rest, False))
        for name, is_directory in sorted(entries, key=lambda item: (not item[1], item[0].lower())):
            window.listbox.insert("end", name)

    def selected_file(self, window):
        selection = window.listbox.curselection()
        if not selection:
            return None
        name = window.listbox.get(selection[0])
        is_directory = name.endswith("/")
        path = self.resolve_path(name[:-1] if is_directory else name)
        return path, is_directory

    def create_folder(self, window) -> None:
        name = simpledialog.askstring("New folder", "Folder name:", parent=window)
        if not name:
            return
        name = name.strip()
        target = self.resolve_path(name)
        if "/" in name or target in self.directories or target in self.files:
            messagebox.showerror("Create folder", "Enter a new folder name without a slash.", parent=window)
        else:
            self.directories.add(target)
            self.refresh_file_list(window)

    def create_file(self, window) -> None:
        name = simpledialog.askstring("New text file", "File name:", parent=window)
        if not name:
            return
        name = name.strip()
        target = self.resolve_path(name)
        if "/" in name or target in self.directories or target in self.files:
            messagebox.showerror("New text file", "Enter a new file name without a slash.", parent=window)
        else:
            self.files[target] = ""
            self.refresh_file_list(window)
            self.open_notes(target)

    def edit_selected(self, window) -> None:
        selected = self.selected_file(window)
        if not selected:
            return
        path, is_directory = selected
        if is_directory:
            self.cwd = path
            self.refresh_file_list(window)
        else:
            self.open_notes(path)

    def delete_selected(self, window) -> None:
        selected = self.selected_file(window)
        if not selected:
            return
        path, is_directory = selected
        if is_directory:
            messagebox.showinfo("Delete", "Folder deletion is not available in this beta.", parent=window)
        elif messagebox.askyesno("Delete file", f"Delete {posixpath.basename(path)}?", parent=window):
            self.files.pop(path, None)
            self.refresh_file_list(window)

    def open_notes(self, path: str = "/home/guest/notes.txt") -> None:
        path = self.resolve_path(path)
        self.files.setdefault(path, "")
        window = self.open_window("notes:"+path, "Everglades Notes — "+posixpath.basename(path), "620x440")
        if getattr(window, "notes_ready", False):
            return
        window.notes_ready = True

        toolbar = ttk.Frame(window, padding=8)
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text=path).pack(side="left")
        editor = tk.Text(window, wrap="word", font=("Segoe UI", 11), undo=True)
        editor.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        editor.insert("1.0", self.files[path])
        ttk.Button(toolbar, text="Save", command=lambda: self.save_note(path, editor)).pack(side="right")

    def save_note(self, path: str, editor: tk.Text) -> None:
        self.files[path] = editor.get("1.0", "end-1c")
        messagebox.showinfo("Notes", "Saved in the virtual filesystem until the preview closes.")

    def open_calculator(self) -> None:
        window = self.open_window("calculator", "Everglades Calculator", "360x240")
        if getattr(window, "calculator_ready", False):
            return
        window.calculator_ready = True

        frame = ttk.Frame(window, padding=14)
        frame.pack(fill="both", expand=True)
        expression = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=expression, font=("Consolas", 18), justify="right")
        entry.pack(fill="x", pady=(0, 10))
        entry.focus_set()
        result = ttk.Label(frame, text="Example: (12 + 8) * 3")
        result.pack(fill="x", pady=5)

        buttons = ttk.Frame(frame)
        buttons.pack(fill="both", expand=True)
        keys = ("7", "8", "9", "/", "4", "5", "6", "*", "1", "2", "3", "-", "0", ".", "C", "+")
        for index, key in enumerate(keys):
            ttk.Button(buttons, text=key,
                       command=lambda value=key: expression.set("" if value == "C" else expression.get()+value)).grid(
                           row=index//4, column=index%4, sticky="nsew", padx=2, pady=2)
        ttk.Button(buttons, text="=", command=lambda: self.calculate(expression, result)).grid(
            row=4, column=0, columnspan=4, sticky="nsew", padx=2, pady=2)
        for column in range(4):
            buttons.columnconfigure(column, weight=1)
        for row in range(5):
            buttons.rowconfigure(row, weight=1)
        entry.bind("<Return>", lambda _event: self.calculate(expression, result))

    def calculate(self, expression, result) -> None:
        try:
            answer = self.safe_calculate(expression.get())
        except (ValueError, ZeroDivisionError, OverflowError) as error:
            result.configure(text=f"Error: {error}")
        else:
            expression.set(str(answer))
            result.configure(text=f"= {answer}")

    @classmethod
    def safe_calculate(cls, text: str):
        operations = {
            ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
            ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod, ast.Pow: operator.pow,
            ast.USub: operator.neg, ast.UAdd: operator.pos,
        }

        def visit(node):
            if isinstance(node, ast.Expression):
                return visit(node.body)
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in operations:
                left = visit(node.left)
                right = visit(node.right)
                if isinstance(node.op, ast.Pow) and abs(right) > 10:
                    raise ValueError("exponent too large")
                return operations[type(node.op)](left, right)
            if isinstance(node, ast.UnaryOp) and type(node.op) in operations:
                return operations[type(node.op)](visit(node.operand))
            raise ValueError("use numbers and + - * / // % ** only")

        if len(text) > 120:
            raise ValueError("expression too long")
        return visit(ast.parse(text, mode="eval"))

    def open_settings(self) -> None:
        window = self.open_window("settings", "Everglades Settings", "420x340")
        if getattr(window, "settings_ready", False):
            return
        window.settings_ready = True

        frame = ttk.Frame(window, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Personalization", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        themes = (
            ("Everglades Sunset", ("#172b43", "#e59668", "#17383b", "#183638")),
            ("Blue Hour", ("#10253d", "#6e91a1", "#12343f", "#183b3e")),
            ("Marsh Morning", ("#415b58", "#c6b28a", "#34534c", "#23483b")),
        )
        for name, values in themes:
            ttk.Button(frame, text=name, command=lambda mood=values: self.set_theme(mood)).pack(fill="x", pady=4)
        ttk.Label(frame, text="This preview uses virtual files and never executes host power commands.",
                  wraplength=360).pack(anchor="w", pady=14)

    def set_theme(self, values) -> None:
        self.theme = dict(zip(("sky_top", "sky_bottom", "water", "tree"), values))
        self.draw_wallpaper()

    def show_about(self) -> None:
        messagebox.showinfo("About MiniOS 4",
                            "MiniOS 4 — Everglades beta\n\nA virtual desktop preview for the future flagship release.")

    def exit_preview(self) -> None:
        if messagebox.askyesno("Close preview", "Close MiniOS 4 Everglades?"):
            self.root.destroy()


def main() -> None:
    root = tk.Tk()
    Everglades(root)
    root.mainloop()


if __name__ == "__main__":
    main()
