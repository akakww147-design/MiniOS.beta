#!/usr/bin/env python3
"""MiniOS 4 — Everglades beta: an interactive desktop preview.

This is a Python/Tkinter simulation, not an operating system. Terminal and
Files operate on an in-memory virtual filesystem. No host shell or real PC
power commands are run.
"""
from __future__ import annotations

import ast
import operator
import posixpath
import shlex
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

APP_NAME = "MiniOS 4 — Everglades Beta"


class Everglades:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title(APP_NAME)
        root.geometry("1100x700")
        root.minsize(760, 520)
        self.started = datetime.now()
        self.cwd = "/home/guest"
        self.directories = {"/", "/home", "/home/guest", "/documents"}
        self.files = {
            "/home/guest/welcome.txt": "Welcome to Everglades! Type help in Terminal to explore.\n",
            "/documents/readme.txt": "Virtual files reset when this preview closes.\n",
        }
        self.windows: dict[str, tk.Toplevel] = {}
        self.menu_open = False
        self.theme = ("#172b43", "#e59668", "#17383b", "#183638")

        self.canvas = tk.Canvas(root, highlightthickness=0, bd=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        # Do not call canvas.lower(): on Tkinter Canvas that name means lower
        # a canvas item and requires a tag/id. Widgets created below naturally
        # stack above this background canvas.
        self.canvas.bind("<Configure>", self.draw_wallpaper)

        style = ttk.Style(root)
        style.configure("Dock.TFrame", background="#e8efe8")
        style.configure("Dock.TButton", font=("Segoe UI", 10, "bold"), padding=(8, 5))
        style.configure("Menu.TFrame", background="#182d34")
        style.configure("Menu.TButton", background="#182d34", foreground="#f1f3ed",
                        font=("Segoe UI", 10), anchor="w", padding=7)
        style.map("Menu.TButton", background=[("active", "#31504d")])

        self.shortcuts = tk.Frame(root, bg="#203a3b")
        self.shortcuts.place(x=20, y=70)
        for label, callback in (("Files", self.open_files), ("Notes", self.open_notes),
                                ("Calculator", self.open_calculator), ("Terminal", self.open_terminal),
                                ("Settings", self.open_settings)):
            tk.Button(self.shortcuts, text=label, command=callback, bg="#203a3b", fg="white",
                      activebackground="#31504d", activeforeground="white", relief="flat",
                      width=14, pady=8, font=("Segoe UI", 10, "bold"), cursor="hand2").pack(pady=3)

        self.dock = ttk.Frame(root, style="Dock.TFrame", padding=(8, 6))
        self.dock.place(relx=.5, rely=1.0, anchor="s", y=-12)
        ttk.Button(self.dock, text="⊞ Start", style="Dock.TButton", command=self.toggle_menu).pack(side="left", padx=2)
        for label, callback in (("Files", self.open_files), ("Notes", self.open_notes),
                                ("Terminal", self.open_terminal), ("Calculator", self.open_calculator)):
            ttk.Button(self.dock, text=label, style="Dock.TButton", command=callback).pack(side="left", padx=2)
        self.clock = ttk.Label(self.dock, text="", background="#e8efe8", foreground="#183e42",
                               font=("Segoe UI", 10, "bold"), padding=(10, 5))
        self.clock.pack(side="left")

        self.menu = ttk.Frame(root, style="Menu.TFrame", padding=10)
        ttk.Label(self.menu, text="Everglades · MiniOS 4", background="#182d34",
                  foreground="#fff3dd", font=("Segoe UI", 12, "bold")).pack(fill="x", pady=(2, 8))
        for label, callback in (("Files", self.open_files), ("Notes", self.open_notes),
                                ("Calculator", self.open_calculator), ("Settings", self.open_settings),
                                ("Terminal", self.open_terminal), ("About", self.about)):
            ttk.Button(self.menu, text=label, style="Menu.TButton",
                       command=lambda cb=callback: self.launch_from_menu(cb)).pack(fill="x")
        ttk.Separator(self.menu).pack(fill="x", pady=6)
        ttk.Button(self.menu, text="Close preview", style="Menu.TButton",
                   command=lambda: self.launch_from_menu(self.close_preview)).pack(fill="x")
        self.menu.place_forget()
        root.bind("<Escape>", lambda _event: self.close_menu())
        self.update_clock()

    @staticmethod
    def blend(a: str, b: str, t: float) -> str:
        ca = tuple(int(a[i:i+2], 16) for i in (1, 3, 5))
        cb = tuple(int(b[i:i+2], 16) for i in (1, 3, 5))
        return "#" + "".join(f"{round(x+(y-x)*t):02x}" for x, y in zip(ca, cb))

    def draw_wallpaper(self, _event=None) -> None:
        c = self.canvas
        w, h = max(1, c.winfo_width()), max(1, c.winfo_height())
        c.delete("wallpaper")
        top, bottom, water, tree = self.theme
        horizon = int(h*.62)
        for y in range(horizon):
            c.create_line(0, y, w, y, fill=self.blend(top, bottom, y/max(horizon, 1)), tags="wallpaper")
        sx, sy = int(w*.77), int(h*.42)
        for radius, color in ((92, "#e8a878"), (72, "#f0b887"), (50, "#f6c99a"), (26, "#ffe3ad")):
            c.create_oval(sx-radius, sy-radius, sx+radius, sy+radius, fill=color, outline="", tags="wallpaper")
        c.create_rectangle(0, horizon, w, h, fill=water, outline="", tags="wallpaper")
        c.create_polygon(0, horizon+12, w*.12, horizon-4, w*.25, horizon+13,
                         w*.39, horizon-12, w*.53, horizon+10, w*.71, horizon-7,
                         w*.86, horizon+8, w, horizon-5, w, horizon+48, 0, horizon+48,
                         fill="#183b3d", outline="", tags="wallpaper")
        for i in range(24):
            y = int(horizon+65+i*(h-horizon-75)/24)
            x = (i*137+43) % w
            c.create_line(x, y, min(w, x+20+(i%5)*11), y, fill="#52716a", tags="wallpaper")
        for xf, scale in ((.08, .85), (.24, 1), (.48, .72), (.91, .95)):
            x, base = int(w*xf), horizon+72
            th, tw = int(h*.30*scale), max(5, int(12*scale))
            c.create_polygon(x-tw, base, x-tw//2, base-th, x+tw//2, base-th,
                             x+tw, base, fill="#162f31", outline="", tags="wallpaper")
            for k in range(5):
                cy, r = base-th+int(k*th*.12), int((42-k*4)*scale)
                c.create_oval(x-r, cy-r//2, x+r, cy+r//2, fill=tree, outline="", tags="wallpaper")
            for dx in (-20, -8, 8, 20):
                c.create_line(x+dx*scale, base-th+15, x+dx*scale,
                              base-th+int(50*scale), fill="#355346", width=2, tags="wallpaper")
        for i in range(55):
            x, base = int(i*w/54), h-(i*17%30)
            c.create_line(x, base, x+(i%2*12-6), base-int(20+i*29%max(25, int(h*.1))),
                          fill="#102a2b", width=2, tags="wallpaper")
        c.create_rectangle(0, 0, w, 52, fill="#13242a", outline="", tags="wallpaper")
        c.create_text(24, 26, anchor="w", text="◉  EVERGLADES", fill="#f4f4ed",
                      font=("Segoe UI", 13, "bold"), tags="wallpaper")
        c.create_text(w-22, 26, anchor="e", text="MINIOS 4 · BETA", fill="#e6ece5",
                      font=("Segoe UI", 10, "bold"), tags="wallpaper")
        # Canvas item stacking API is tag_lower(tagOrId), not widget.lower().
        c.tag_lower("wallpaper")

    def update_clock(self) -> None:
        self.clock.configure(text=datetime.now().strftime("%a  %H:%M"))
        self.root.after(1000, self.update_clock)

    def toggle_menu(self) -> None:
        if self.menu_open:
            self.close_menu()
        else:
            self.menu_open = True
            self.menu.place(relx=.5, rely=1.0, anchor="s", y=-70, width=260)
            self.menu.lift()

    def close_menu(self) -> None:
        self.menu_open = False
        self.menu.place_forget()

    def launch_from_menu(self, callback) -> None:
        self.close_menu()
        callback()

    def get_window(self, key: str, title: str, geometry: str) -> tk.Toplevel:
        win = self.windows.get(key)
        if win and win.winfo_exists():
            win.deiconify(); win.lift(); win.focus_force()
            return win
        win = tk.Toplevel(self.root)
        win.title(title); win.geometry(geometry); win.minsize(400, 260)
        self.windows[key] = win
        win.protocol("WM_DELETE_WINDOW", lambda: self.close_window(key))
        return win

    def close_window(self, key: str) -> None:
        win = self.windows.pop(key, None)
        if win and win.winfo_exists():
            win.destroy()

    def path(self, value: str) -> str:
        if not value:
            return self.cwd
        return posixpath.normpath(value if value.startswith("/") else posixpath.join(self.cwd, value))

    def open_terminal(self) -> None:
        win = self.get_window("terminal", "Everglades Terminal", "720x470")
        if getattr(win, "ready", False): return
        win.ready = True
        frame = ttk.Frame(win, padding=8); frame.pack(fill="both", expand=True)
        output = tk.Text(frame, bg="#0b1117", fg="#d7e3ea", insertbackground="white",
                         font=("Consolas", 10), wrap="word", state="disabled")
        output.pack(fill="both", expand=True)
        row = ttk.Frame(frame); row.pack(fill="x", pady=(8, 0))
        prompt = ttk.Label(row, text=f"guest@everglades:{self.cwd}$"); prompt.pack(side="left", padx=(0, 6))
        entry = ttk.Entry(row, font=("Consolas", 10)); entry.pack(side="left", fill="x", expand=True)

        def write(text=""):
            output.configure(state="normal"); output.insert("end", text+"\n")
            output.see("end"); output.configure(state="disabled")

        def execute(_event=None):
            line = entry.get().strip(); entry.delete(0, "end")
            if not line: return "break"
            write(f"{prompt.cget('text')} {line}")
            try: parts = shlex.split(line)
            except ValueError as exc: write(f"parse error: {exc}"); return "break"
            cmd, args = parts[0].lower(), parts[1:]
            if cmd in ("help", "?"):
                for text in ("help, clear, echo <text>, date, time, uptime, version",
                             "pwd, ls, cd <dir>, mkdir <dir>, touch <file>",
                             'cat <file>, write <file> "text", rm <file>, apps',
                             "sleep, restart, exit, shutdown (simulated only)"):
                    write(text)
            elif cmd in ("clear", "cls"):
                output.configure(state="normal"); output.delete("1.0", "end"); output.configure(state="disabled")
            elif cmd == "echo": write(" ".join(args))
            elif cmd == "date": write(datetime.now().strftime("%Y-%m-%d"))
            elif cmd == "time": write(datetime.now().strftime("%H:%M:%S"))
            elif cmd in ("version", "ver"): write(APP_NAME)
            elif cmd == "uptime": write(str(datetime.now()-self.started).split(".")[0])
            elif cmd == "pwd": write(self.cwd)
            elif cmd in ("ls", "dir"): self.list_virtual(write)
            elif cmd == "cd":
                target = self.path(args[0] if args else "/home/guest")
                if target in self.directories: self.cwd = target
                else: write(f"cd: no such directory: {target}")
            elif cmd == "mkdir": self.mkdir(args, write)
            elif cmd == "touch": self.touch(args, write)
            elif cmd == "cat": self.cat(args, write)
            elif cmd == "write": self.write_file(args, write)
            elif cmd in ("rm", "del"): self.remove_file(args, write)
            elif cmd == "apps": write("Files  Notes  Calculator  Settings  Terminal")
            elif cmd == "sleep": write("Simulated sleep: minimizing the terminal."); win.after(200, win.iconify)
            elif cmd == "restart":
                if messagebox.askyesno("Restart preview", "Reset virtual files?", parent=win):
                    self.reset_virtual_files(); write("Virtual files reset.")
            elif cmd == "exit": self.close_window("terminal")
            elif cmd == "shutdown": write("Shutdown is simulated only. Windows will not be shut down.")
            else: write(f"{cmd}: command not found. Type help.")
            prompt.configure(text=f"guest@everglades:{self.cwd}$"); entry.focus_set()
            return "break"
        entry.bind("<Return>", execute)
        ttk.Button(row, text="Run", command=execute).pack(side="left", padx=(6, 0))
        write("Everglades Terminal — virtual commands only."); write('Type "help" to get started.')
        entry.focus_set()

    def list_virtual(self, write) -> None:
        prefix = "/" if self.cwd == "/" else self.cwd+"/"
        entries = set()
        for folder in self.directories:
            if folder != self.cwd and folder.startswith(prefix):
                rest = folder[len(prefix):]
                if rest and "/" not in rest: entries.add(rest+"/")
        for file in self.files:
            if file.startswith(prefix):
                rest = file[len(prefix):]
                if rest and "/" not in rest: entries.add(rest)
        write("  ".join(sorted(entries)) if entries else "(empty)")

    def mkdir(self, args, write) -> None:
        if len(args) != 1: write("usage: mkdir <folder>"); return
        target = self.path(args[0])
        if target in self.directories or target in self.files: write("already exists")
        elif posixpath.dirname(target) not in self.directories: write("parent folder does not exist")
        else: self.directories.add(target); write(f"created {target}")

    def touch(self, args, write) -> None:
        if len(args) != 1: write("usage: touch <file>"); return
        target = self.path(args[0])
        if target in self.directories: write("that path is a folder")
        elif posixpath.dirname(target) not in self.directories: write("parent folder does not exist")
        else: self.files.setdefault(target, ""); write(f"created {target}")

    def cat(self, args, write) -> None:
        if len(args) != 1: write("usage: cat <file>"); return
        target = self.path(args[0])
        if target not in self.files: write("file not found")
        else:
            for line in self.files[target].splitlines(): write(line)

    def write_file(self, args, write) -> None:
        if len(args) < 2: write('usage: write <file> "text"'); return
        target = self.path(args[0])
        if target in self.directories: write("that path is a folder")
        elif posixpath.dirname(target) not in self.directories: write("parent folder does not exist")
        else: self.files[target] = " ".join(args[1:])+"\n"; write(f"saved {target}")

    def remove_file(self, args, write) -> None:
        if len(args) != 1: write("usage: rm <file>"); return
        target = self.path(args[0])
        if target in self.files: del self.files[target]; write(f"removed {target}")
        else: write("file not found")

    def reset_virtual_files(self) -> None:
        self.cwd = "/home/guest"
        self.directories = {"/", "/home", "/home/guest", "/documents"}
        self.files = {
            "/home/guest/welcome.txt": "Welcome to Everglades! Type help in Terminal to explore.\n",
            "/documents/readme.txt": "Virtual files reset when this preview closes.\n",
        }

    def open_files(self) -> None:
        win = self.get_window("files", "Everglades Files", "620x440")
        if getattr(win, "ready", False): self.refresh_files(win); return
        win.ready = True
        bar = ttk.Frame(win, padding=8); bar.pack(fill="x")
        ttk.Button(bar, text="Up", command=lambda: self.file_up(win)).pack(side="left", padx=2)
        ttk.Button(bar, text="New folder", command=lambda: self.file_create(win, True)).pack(side="left", padx=2)
        ttk.Button(bar, text="New file", command=lambda: self.file_create(win, False)).pack(side="left", padx=2)
        ttk.Button(bar, text="Open / edit", command=lambda: self.file_open_selected(win)).pack(side="left", padx=2)
        ttk.Button(bar, text="Delete", command=lambda: self.file_delete(win)).pack(side="left", padx=2)
        win.location = ttk.Label(win, text=self.cwd, padding=(10, 0)); win.location.pack(anchor="w")
        frame = ttk.Frame(win, padding=8); frame.pack(fill="both", expand=True)
        win.listbox = tk.Listbox(frame, font=("Segoe UI", 11), activestyle="dotbox")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=win.listbox.yview)
        win.listbox.configure(yscrollcommand=scroll.set)
        win.listbox.pack(side="left", fill="both", expand=True); scroll.pack(side="right", fill="y")
        win.listbox.bind("<Double-Button-1>", lambda _e: self.file_open_selected(win))
        self.refresh_files(win)

    def refresh_files(self, win) -> None:
        if not win.winfo_exists(): return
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
        for name, is_folder in sorted(entries, key=lambda x: (not x[1], x[0].lower())):
            win.listbox.insert("end", name)

    def file_selection(self, win):
        sel = win.listbox.curselection()
        if not sel: return None
        name = win.listbox.get(sel[0]); folder = name.endswith("/")
        return self.path(name[:-1] if folder else name), folder

    def file_up(self, win) -> None:
        self.cwd = posixpath.dirname(self.cwd.rstrip("/")) or "/"
        self.refresh_files(win)

    def file_create(self, win, folder: bool) -> None:
        name = simpledialog.askstring("Create", "Name:", parent=win)
        if not name: return
        name = name.strip()
        if not name or "/" in name: messagebox.showerror("Create", "Use a name without slashes.", parent=win); return
        target = self.path(name)
        if target in self.files or target in self.directories: messagebox.showerror("Create", "That name already exists.", parent=win); return
        if folder: self.directories.add(target)
        else: self.files[target] = ""
        self.refresh_files(win)
        if not folder: self.open_notes(target)

    def file_open_selected(self, win) -> None:
        selected = self.file_selection(win)
        if not selected: return
        target, folder = selected
        if folder: self.cwd = target; self.refresh_files(win)
        else: self.open_notes(target)

    def file_delete(self, win) -> None:
        selected = self.file_selection(win)
        if not selected: return
        target, folder = selected
        if folder: messagebox.showinfo("Delete", "Folder deletion is not supported in this beta.", parent=win)
        elif messagebox.askyesno("Delete file", f"Delete {posixpath.basename(target)}?", parent=win):
            self.files.pop(target, None); self.refresh_files(win)

    def open_notes(self, path: str | None = None) -> None:
        path = self.path(path or "notes.txt")
        self.files.setdefault(path, "")
        key = "notes:"+path
        win = self.get_window(key, "Everglades Notes — "+posixpath.basename(path), "620x440")
        if getattr(win, "ready", False): return
        win.ready = True
        bar = ttk.Frame(win, padding=8); bar.pack(fill="x")
        ttk.Label(bar, text=path).pack(side="left")
        editor = tk.Text(win, wrap="word", font=("Segoe UI", 11), undo=True)
        editor.pack(fill="both", expand=True, padx=8, pady=(0, 8)); editor.insert("1.0", self.files[path])
        ttk.Button(bar, text="Save", command=lambda: self.save_note(path, editor)).pack(side="right")

    def save_note(self, path, editor) -> None:
        self.files[path] = editor.get("1.0", "end-1c")
        messagebox.showinfo("Notes", "Saved to virtual storage for this preview session.")

    def open_calculator(self) -> None:
        win = self.get_window("calculator", "Everglades Calculator", "360x300")
        if getattr(win, "ready", False): return
        win.ready = True
        frame = ttk.Frame(win, padding=12); frame.pack(fill="both", expand=True)
        expression = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=expression, font=("Consolas", 17), justify="right")
        entry.pack(fill="x", pady=(0, 8)); entry.focus_set()
        result = ttk.Label(frame, text="Use numbers and + − × ÷"); result.pack(fill="x", pady=4)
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
        operations = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
                      ast.Div: operator.truediv, ast.USub: operator.neg, ast.UAdd: operator.pos}
        def visit(node):
            if isinstance(node, ast.Expression): return visit(node.body)
            if isinstance(node, ast.Constant) and type(node.value) in (int, float): return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in operations: return operations[type(node.op)](visit(node.left), visit(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in operations: return operations[type(node.op)](visit(node.operand))
            raise ValueError("unsupported arithmetic")
        if len(text) > 100: raise ValueError("expression too long")
        return visit(ast.parse(text, mode="eval"))

    def calculate(self, expression, result) -> None:
        try: answer = self.safe_calculate(expression.get())
        except (ValueError, ZeroDivisionError, SyntaxError) as exc: result.configure(text=f"Error: {exc}")
        else: expression.set(str(answer)); result.configure(text=f"= {answer}")

    def open_settings(self) -> None:
        win = self.get_window("settings", "Everglades Settings", "420x320")
        if getattr(win, "ready", False): return
        win.ready = True
        frame = ttk.Frame(win, padding=18); frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Personalization", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 12))
        themes = (("Everglades Sunset", ("#172b43", "#e59668", "#17383b", "#183638")),
                  ("Blue Hour", ("#10253d", "#6e91a1", "#12343f", "#183b3e")),
                  ("Marsh Morning", ("#415b58", "#c6b28a", "#34534c", "#23483b")))
        for name, colors in themes:
            ttk.Button(frame, text=name, command=lambda c=colors: self.change_theme(c)).pack(fill="x", pady=4)
        ttk.Label(frame, text="Files and power commands are simulated; Windows is not modified.", wraplength=360).pack(anchor="w", pady=14)

    def change_theme(self, colors) -> None:
        self.theme = colors
        self.draw_wallpaper()

    def about(self) -> None:
        messagebox.showinfo("About", "MiniOS 4 — Everglades beta preview.\n\nA Tkinter desktop simulation, not a replacement for Windows.")

    def close_preview(self) -> None:
        if messagebox.askyesno("Close preview", "Close Everglades?"):
            self.root.destroy()


def main() -> None:
    root = tk.Tk()
    Everglades(root)
    root.mainloop()


if __name__ == "__main__":
    main()
