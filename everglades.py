#!/usr/bin/env python3
"""MiniOS 4 - Everglades beta preview."""

import ast
import operator
import posixpath
import shlex
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

APP_NAME = "MiniOS 4 - Everglades"


class Everglades:
    def __init__(self, root):
        self.root = root
        root.title(APP_NAME)
        root.geometry("1100x700")
        root.minsize(760, 520)
        self.started_at = datetime.now()
        self.menu_open = False
        self.open_windows = {}
        self.cwd = "/home/guest"
        self.reset_files()
        self.theme = {
            "sky_top": "#172b43", "sky_bottom": "#e59668",
            "water": "#17383b", "tree": "#183638",
        }

        self.canvas = tk.Canvas(root, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.canvas.bind("<Configure>", self.draw_wallpaper)

        style = ttk.Style(root)
        style.configure("Dock.TFrame", background="#e8efe8")
        style.configure("Dock.TButton", font=("Segoe UI", 10, "bold"), padding=(8, 5))
        style.configure("Menu.TFrame", background="#182d34")
        style.configure("Menu.TButton", background="#182d34", foreground="#f1f3ed",
                        font=("Segoe UI", 10), anchor="w", padding=7)
        style.map("Menu.TButton", background=[("active", "#31504d")])

        shortcuts = (("Files", self.open_files), ("Notes", self.open_notes),
                     ("Calculator", self.open_calculator), ("Terminal", self.open_terminal),
                     ("Settings", self.open_settings), ("Kernel Browser", self.open_browser))
        self.shortcuts = tk.Frame(root, bg="#203a3b")
        self.shortcuts.place(x=20, y=70)
        for text, callback in shortcuts:
            tk.Button(self.shortcuts, text=text, command=callback, bg="#203a3b",
                      fg="white", activebackground="#31504d", activeforeground="white",
                      relief="flat", width=16, pady=8,
                      font=("Segoe UI", 10, "bold"), cursor="hand2").pack(pady=3)

        self.dock = ttk.Frame(root, style="Dock.TFrame", padding=(8, 6))
        self.dock.place(relx=.5, rely=1.0, anchor="s", y=-12)
        ttk.Button(self.dock, text="Start", style="Dock.TButton", command=self.toggle_menu).pack(side="left", padx=2)
        for text, callback in (("Files", self.open_files), ("Notes", self.open_notes),
                               ("Terminal", self.open_terminal), ("Kernel Browser", self.open_browser)):
            ttk.Button(self.dock, text=text, style="Dock.TButton", command=callback).pack(side="left", padx=2)
        self.clock = ttk.Label(self.dock, text="", background="#e8efe8", foreground="#183e42",
                               font=("Segoe UI", 10, "bold"), padding=(10, 5))
        self.clock.pack(side="left")

        self.start_menu = ttk.Frame(root, style="Menu.TFrame", padding=10)
        ttk.Label(self.start_menu, text="Everglades - MiniOS 4", background="#182d34",
                  foreground="#fff3dd", font=("Segoe UI", 12, "bold")).pack(fill="x", pady=(2, 8))
        for name, callback in (("Files", self.open_files), ("Notes", self.open_notes),
                               ("Calculator", self.open_calculator), ("Settings", self.open_settings),
                               ("Terminal", self.open_terminal), ("Kernel Browser", self.open_browser),
                               ("About MiniOS 4", self.show_about)):
            ttk.Button(self.start_menu, text=name, style="Menu.TButton",
                       command=lambda cb=callback: self.menu_launch(cb)).pack(fill="x")
        ttk.Separator(self.start_menu).pack(fill="x", pady=6)
        ttk.Button(self.start_menu, text="Close Everglades", style="Menu.TButton",
                   command=lambda: self.menu_launch(self.exit_preview)).pack(fill="x")

        root.bind("<Escape>", lambda _event: self.close_menu())
        self.update_clock()

    @staticmethod
    def mix(a, b, amount):
        first = tuple(int(a[i:i+2], 16) for i in (1, 3, 5))
        second = tuple(int(b[i:i+2], 16) for i in (1, 3, 5))
        return "#" + "".join(f"{round(x+(y-x)*amount):02x}" for x, y in zip(first, second))

    def draw_wallpaper(self, _event=None):
        c = self.canvas
        w = max(c.winfo_width(), 1)
        h = max(c.winfo_height(), 1)
        c.delete("wallpaper")
        horizon = int(h*.62)
        for y in range(horizon):
            c.create_line(0, y, w, y,
                          fill=self.mix(self.theme["sky_top"], self.theme["sky_bottom"], y/max(horizon, 1)),
                          tags="wallpaper")
        sx, sy = int(w*.77), int(h*.42)
        for radius, color in ((92, "#e8a878"), (72, "#f0b887"), (50, "#f6c99a"), (26, "#ffe3ad")):
            c.create_oval(sx-radius, sy-radius, sx+radius, sy+radius,
                          fill=color, outline="", tags="wallpaper")
        c.create_rectangle(0, horizon, w, h, fill=self.theme["water"], outline="", tags="wallpaper")
        c.create_polygon(0, horizon+12, w*.12, horizon-4, w*.25, horizon+13,
                         w*.39, horizon-12, w*.53, horizon+10, w*.71, horizon-7,
                         w*.86, horizon+8, w, horizon-5, w, horizon+48, 0, horizon+48,
                         fill="#183b3d", outline="", tags="wallpaper")
        for i in range(24):
            y = int(horizon+65+i*(h-horizon-75)/24)
            x = (i*137+43) % w
            c.create_line(x, y, min(w, x+20+(i%5)*11), y, fill="#52716a", tags="wallpaper")
        for xf, scale in ((.08, .85), (.24, 1), (.48, .72), (.91, .95)):
            x = int(w*xf)
            base = horizon+72
            th = int(h*.30*scale)
            tw = max(5, int(12*scale))
            c.create_polygon(x-tw, base, x-tw//2, base-th, x+tw//2, base-th,
                             x+tw, base, fill="#162f31", outline="", tags="wallpaper")
            for k in range(5):
                cy = base-th+int(k*th*.12)
                radius = int((42-k*4)*scale)
                c.create_oval(x-radius, cy-radius//2, x+radius, cy+radius//2,
                              fill=self.theme["tree"], outline="", tags="wallpaper")
        c.create_rectangle(0, 0, w, 52, fill="#13242a", outline="", tags="wallpaper")
        c.create_text(24, 26, anchor="w", text="EVERGLADES", fill="#f4f4ed",
                      font=("Segoe UI", 13, "bold"), tags="wallpaper")
        c.create_text(w-22, 26, anchor="e", text="MINIOS 4 - BETA", fill="#e6ece5",
                      font=("Segoe UI", 10, "bold"), tags="wallpaper")

    def update_clock(self):
        self.clock.configure(text=datetime.now().strftime("%a  %H:%M"))
        self.root.after(1000, self.update_clock)

    def toggle_menu(self):
        if self.menu_open:
            self.close_menu()
        else:
            self.menu_open = True
            self.start_menu.place(relx=.5, rely=1.0, anchor="s", y=-70, width=260)
            self.start_menu.lift()

    def close_menu(self):
        self.menu_open = False
        self.start_menu.place_forget()

    def menu_launch(self, callback):
        self.close_menu()
        callback()

    def open_window(self, key, title, size="650x430"):
        existing = self.open_windows.get(key)
        if existing and existing.winfo_exists():
            existing.deiconify(); existing.lift(); existing.focus_force()
            return existing
        window = tk.Toplevel(self.root)
        window.title(title)
        window.geometry(size)
        window.minsize(420, 280)
        self.open_windows[key] = window
        window.protocol("WM_DELETE_WINDOW", lambda: self.close_window(key))
        return window

    def close_window(self, key):
        window = self.open_windows.pop(key, None)
        if window and window.winfo_exists():
            window.destroy()

    def reset_files(self):
        self.directories = {"/", "/home", "/home/guest", "/documents"}
        self.files = {
            "/home/guest/welcome.txt": "Welcome to Everglades!\n",
            "/documents/readme.txt": "Virtual files reset when the preview closes.\n",
        }
        self.cwd = "/home/guest"

    def resolve_path(self, value):
        if not value:
            return self.cwd
        if value.startswith("/"):
            return posixpath.normpath(value)
        return posixpath.normpath(posixpath.join(self.cwd, value))

    def open_terminal(self):
        window = self.open_window("terminal", "Everglades Terminal", "720x470")
        if getattr(window, "terminal_ready", False):
            return
        window.terminal_ready = True
        frame = ttk.Frame(window, padding=8)
        frame.pack(fill="both", expand=True)
        output = tk.Text(frame, bg="#0b1117", fg="#d7e3ea", insertbackground="white",
                         font=("Consolas", 10), wrap="word", state="disabled")
        output.pack(fill="both", expand=True)
        row = ttk.Frame(frame)
        row.pack(fill="x", pady=(8, 0))
        prompt = ttk.Label(row, text=f"guest@everglades:{self.cwd}$")
        prompt.pack(side="left", padx=(0, 6))
        entry = ttk.Entry(row, font=("Consolas", 10))
        entry.pack(side="left", fill="x", expand=True)

        def write(text=""):
            output.configure(state="normal")
            output.insert("end", text+"\n")
            output.see("end")
            output.configure(state="disabled")

        def run_command(_event=None):
            line = entry.get().strip()
            entry.delete(0, "end")
            if not line:
                return "break"
            write(prompt.cget("text")+" "+line)
            try:
                pieces = shlex.split(line)
            except ValueError as error:
                write("parse error: "+str(error))
                return "break"
            command = pieces[0].lower()
            args = pieces[1:]
            if command in ("help", "?"):
                write("help  clear  echo  date  time  uptime  version")
                write("pwd  ls  cd  mkdir  touch  cat  write  rm")
                write("apps  browser  exit")
            elif command in ("clear", "cls"):
                output.configure(state="normal")
                output.delete("1.0", "end")
                output.configure(state="disabled")
            elif command == "echo": write(" ".join(args))
            elif command == "date": write(datetime.now().strftime("%Y-%m-%d"))
            elif command == "time": write(datetime.now().strftime("%H:%M:%S"))
            elif command in ("version", "ver"): write(APP_NAME)
            elif command == "uptime": write(str(datetime.now()-self.started_at).split(".")[0])
            elif command == "pwd": write(self.cwd)
            elif command in ("ls", "dir"):
                prefix = "/" if self.cwd == "/" else self.cwd+"/"
                names = set()
                for folder in self.directories:
                    if folder != self.cwd and folder.startswith(prefix):
                        rest = folder[len(prefix):]
                        if rest and "/" not in rest: names.add(rest+"/")
                for file in self.files:
                    if file.startswith(prefix):
                        rest = file[len(prefix):]
                        if rest and "/" not in rest: names.add(rest)
                write("  ".join(sorted(names)) if names else "(empty)")
            elif command == "browser": self.open_browser()
            else: write(command+": command not found. Type help.")
            prompt.configure(text=f"guest@everglades:{self.cwd}$")
            entry.focus_set()
            return "break"

        entry.bind("<Return>", run_command)
        ttk.Button(row, text="Run", command=run_command).pack(side="left", padx=(6, 0))
        write("Everglades Terminal - virtual commands only.")
        write('Type "help" to get started.')
        entry.focus_set()

    def open_files(self):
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
        window.listbox = tk.Listbox(frame, font=("Segoe UI", 11))
        scroll = ttk.Scrollbar(frame, orient="vertical", command=window.listbox.yview)
        window.listbox.configure(yscrollcommand=scroll.set)
        window.listbox.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        window.listbox.bind("<Double-Button-1>", lambda _e: self.edit_selected(window))
        self.refresh_file_list(window)

    def refresh_file_list(self, window):
        window.location.configure(text=self.cwd)
        window.listbox.delete(0, "end")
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
        for name, is_folder in sorted(entries, key=lambda x: (not x[1], x[0].lower())):
            window.listbox.insert("end", name)

    def selected_file(self, window):
        selection = window.listbox.curselection()
        if not selection: return None
        name = window.listbox.get(selection[0])
        folder = name.endswith("/")
        return self.resolve_path(name[:-1] if folder else name), folder

    def create_folder(self, window):
        name = simpledialog.askstring("New folder", "Folder name:", parent=window)
        if not name: return
        name = name.strip()
        target = self.resolve_path(name)
        if "/" in name or target in self.directories or target in self.files:
            messagebox.showerror("Create folder", "Enter a new folder name without a slash.", parent=window)
        else:
            self.directories.add(target)
            self.refresh_file_list(window)

    def create_file(self, window):
        name = simpledialog.askstring("New text file", "File name:", parent=window)
        if not name: return
        name = name.strip()
        target = self.resolve_path(name)
        if "/" in name or target in self.directories or target in self.files:
            messagebox.showerror("New text file", "Enter a new file name without a slash.", parent=window)
        else:
            self.files[target] = ""
            self.refresh_file_list(window)
            self.open_notes(target)

    def edit_selected(self, window):
        selected = self.selected_file(window)
        if not selected: return
        path, folder = selected
        if folder:
            self.cwd = path
            self.refresh_file_list(window)
        else:
            self.open_notes(path)

    def delete_selected(self, window):
        selected = self.selected_file(window)
        if not selected: return
        path, folder = selected
        if folder:
            messagebox.showinfo("Delete", "Folder deletion is not available in this beta.", parent=window)
        elif messagebox.askyesno("Delete file", "Delete "+posixpath.basename(path)+"?", parent=window):
            self.files.pop(path, None)
            self.refresh_file_list(window)

    def open_notes(self, path="/home/guest/notes.txt"):
        path = self.resolve_path(path)
        self.files.setdefault(path, "")
        window = self.open_window("notes:"+path, "Everglades Notes - "+posixpath.basename(path), "620x440")
        if getattr(window, "notes_ready", False): return
        window.notes_ready = True
        toolbar = ttk.Frame(window, padding=8)
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text=path).pack(side="left")
        editor = tk.Text(window, wrap="word", font=("Segoe UI", 11), undo=True)
        editor.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        editor.insert("1.0", self.files[path])
        ttk.Button(toolbar, text="Save", command=lambda: self.save_note(path, editor)).pack(side="right")

    def save_note(self, path, editor):
        self.files[path] = editor.get("1.0", "end-1c")
        messagebox.showinfo("Notes", "Saved in virtual storage.")

    def open_calculator(self):
        window = self.open_window("calculator", "Everglades Calculator", "360x300")
        if getattr(window, "calculator_ready", False): return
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
                       command=lambda value=key: expression.set("" if value == "C" else expression.get()+value)
                      ).grid(row=index//4, column=index%4, sticky="nsew", padx=2, pady=2)
        ttk.Button(buttons, text="=", command=lambda: self.calculate(expression, result)
                  ).grid(row=4, column=0, columnspan=4, sticky="nsew", padx=2, pady=2)
        for column in range(4): buttons.columnconfigure(column, weight=1)
        for row in range(5): buttons.rowconfigure(row, weight=1)
        entry.bind("<Return>", lambda _e: self.calculate(expression, result))

    def calculate(self, expression, result):
        try:
            answer = self.safe_calculate(expression.get())
        except (ValueError, ZeroDivisionError, OverflowError, SyntaxError) as error:
            result.configure(text="Error: "+str(error))
        else:
            expression.set(str(answer))
            result.configure(text="= "+str(answer))

    @staticmethod
    def safe_calculate(text):
        operations = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                      ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
                      ast.Mod: operator.mod, ast.Pow: operator.pow,
                      ast.USub: operator.neg, ast.UAdd: operator.pos}
        def visit(node):
            if isinstance(node, ast.Expression): return visit(node.body)
            if isinstance(node, ast.Constant) and type(node.value) in (int, float): return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in operations:
                return operations[type(node.op)](visit(node.left), visit(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in operations:
                return operations[type(node.op)](visit(node.operand))
            raise ValueError("use only numbers and arithmetic operators")
        if len(text) > 120: raise ValueError("expression too long")
        return visit(ast.parse(text, mode="eval"))

    def open_settings(self):
        window = self.open_window("settings", "Everglades Settings", "420x340")
        if getattr(window, "settings_ready", False): return
        window.settings_ready = True
        frame = ttk.Frame(window, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Personalization", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        themes = (("Everglades Sunset", ("#172b43", "#e59668", "#17383b", "#183638")),
                  ("Blue Hour", ("#10253d", "#6e91a1", "#12343f", "#183b3e")),
                  ("Marsh Morning", ("#415b58", "#c6b28a", "#34534c", "#23483b")))
        for name, values in themes:
            ttk.Button(frame, text=name,
                       command=lambda mood=values: self.set_theme(mood)).pack(fill="x", pady=4)

    def set_theme(self, values):
        keys = ("sky_top", "sky_bottom", "water", "tree")
        self.theme = dict(zip(keys, values))
        self.draw_wallpaper()

    def open_browser(self):
        import html
        import urllib.parse
        import urllib.request

        window = self.open_window("kernel-browser", "Kernel Browser", "900x620")
        if getattr(window, "browser_ready", False):
            return
        window.browser_ready = True

        toolbar = ttk.Frame(window, padding=8)
        toolbar.pack(fill="x")
        address = ttk.Entry(toolbar, font=("Segoe UI", 11))
        address.pack(side="left", fill="x", expand=True, padx=(0, 6))

        status = ttk.Label(window, text="Kernel Browser - enter an https:// or http:// address", padding=(8, 5))
        status.pack(fill="x", side="bottom")

        browser_frame = ttk.Frame(window)
        browser_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        text = tk.Text(browser_frame, wrap="word", font=("Segoe UI", 11), bg="#f7f8f5", fg="#172026")
        scrollbar = ttk.Scrollbar(browser_frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def show_start_page():
            address.delete(0, "end")
            address.insert(0, "kernel://start")
            text.configure(state="normal")
            text.delete("1.0", "end")
            text.insert("1.0", "Kernel Browser\n\nMiniOS 4 - Everglades Beta\n\n"
                        "Enter a full web address and select Go.\n\n"
                        "Suggested: https://www.wikipedia.org\n"
                        "https://example.com\n")
            text.configure(state="disabled")
            status.configure(text="Kernel Browser start page")

        def strip_html(page):
            page = page.replace("<br>", "\n").replace("<br/>", "\n").replace("<br />", "\n")
            page = page.replace("</p>", "\n\n").replace("</div>", "\n")
            page = page.replace("</li>", "\n")
            result = []
            inside_tag = False
            for char in page:
                if char == "<": inside_tag = True
                elif char == ">": inside_tag = False
                elif not inside_tag: result.append(char)
            value = html.unescape("".join(result))
            lines = [line.strip() for line in value.splitlines()]
            cleaned = []
            for line in lines:
                if line and (not cleaned or cleaned[-1] != line): cleaned.append(line)
            return "\n".join(cleaned)

        def go(_event=None):
            raw = address.get().strip()
            if not raw:
                return "break"
            if raw.startswith("kernel://"):
                show_start_page()
                return "break"
            if "://" not in raw:
                raw = "https://"+raw
            parsed = urllib.parse.urlparse(raw)
            if parsed.scheme not in ("http", "https"):
                status.configure(text="Kernel Browser: only http:// and https:// addresses are supported")
                return "break"
            status.configure(text="Loading...")
            window.update_idletasks()
            try:
                request = urllib.request.Request(raw, headers={"User-Agent": "KernelBrowser/1.0 MiniOS/4"})
                with urllib.request.urlopen(request, timeout=12) as response:
                    content_type = response.headers.get("Content-Type", "")
                    data = response.read(2_000_000)
                charset = "utf-8"
                if "charset=" in content_type:
                    charset = content_type.split("charset=", 1)[1].split(";", 1)[0].strip()
                page = data.decode(charset, errors="replace")
                if "text/html" in content_type:
                    page = strip_html(page)
                text.configure(state="normal")
                text.delete("1.0", "end")
                text.insert("1.0", page[:2_000_000])
                text.configure(state="disabled")
                address.delete(0, "end")
                address.insert(0, raw)
                status.configure(text="Loaded "+raw)
            except Exception as error:
                text.configure(state="normal")
                text.delete("1.0", "end")
                text.insert("1.0", "Kernel Browser could not load this page.\n\n"+str(error))
                text.configure(state="disabled")
                status.configure(text="Load failed")
            return "break"

        ttk.Button(toolbar, text="Go", command=go).pack(side="left")
        address.bind("<Return>", go)
        show_start_page()

    def show_about(self):
        messagebox.showinfo("About MiniOS 4", "MiniOS 4 - Everglades beta\n\nA virtual desktop preview.")

    def exit_preview(self):
        if messagebox.askyesno("Close preview", "Close MiniOS 4 Everglades?"):
            self.root.destroy()


def main():
    root = tk.Tk()
    Everglades(root)
    root.mainloop()


if __name__ == "__main__":
    main()
