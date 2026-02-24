#!/usr/bin/env python3
"""
Responsive Minimal Whiteboard
- Select mode default
- Toolbar becomes a compact dropdown when window is narrow
- Clean, rounded UI accents (simulated rounded controls and rounded notes)
- Save/load boards in ./boards (JSON)
- Optional PNG export (Pillow)
- Correct Python-safe edge_all_open_tabs variable included
Run: python whiteboard_rounded_dropdown.py
"""

import json
import os
import re
import time
import tkinter as tk
from tkinter import ttk, simpledialog, filedialog, messagebox, colorchooser, font

# Optional Pillow for PNG export
try:
    from PIL import ImageGrab
    HAS_PIL = True
except Exception:
    HAS_PIL = False

BOARDS_DIR = "boards"
os.makedirs(BOARDS_DIR, exist_ok=True)

# User's Edge browser tabs metadata (Python booleans)
edge_all_open_tabs = [
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>aeito90/recall-app</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://github.com/aeito90/recall-app</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465434,"isCurrent":True},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>Cloudflare Dashboard | Manage Your Account</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://dash.cloudflare.com/03b3ddb0e614b301602943a0172fbdb6/aeito90.in.th/dns/records</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898464823,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>aeito90/BasicsUtil: BasicsUtil is a Datapack that will enhance the basics utilities in minecraft.</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://github.com/aeito90/BasicsUtil</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465071,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>Render · The Easiest Cloud For All Your Apps</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://dashboard.render.com/login?next=%2Fstatic%2Fsrv-d50mkchr0fns738uo4og%2Fdeploys%2Fdep-d611bqffte5s73birt1g</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898464824,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>127.0.0.1</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>http://127.0.0.1/public/my-project</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465065,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>เข้าสู่ระบบ : .th ให้ธุรกิจคุณได้มากกว่า - .th : Iconic of high potential business</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://thdomain.thnic.co.th/login</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898464825,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>www.kmitl.ac.th</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://www.kmitl.ac.th/article/... (truncated)</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465265,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>TCAS69 - ระบบการคัดเลือกบุคคลเข้าศึกษาต่อในระดับมหาวิทยาลัย ปีการศึกษา 2569</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://course.mytcas.com/programs/10160103702603A</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465268,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>www.facebook.com</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://www.facebook.com/CMIT.KMITL</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465271,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>Material Symbols & Icons - Google Fonts</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://fonts.google.com/icons</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465593,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>Inbox (1,134) - aeito4490@gmail.com - Gmail</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://mail.google.com/mail/u/0</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465598,"isCurrent":False},
    {"pageTitle":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>A design has been shared with you! - ep16410@pkw.ac.th - อีเมลของ Phuketwittayai School</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "pageUrl":"<WebsiteContent_yyEjoc96peVaYiCCCvojm>https://mail.google.com/mail/u/1</WebsiteContent_yyEjoc96peVaYiCCCvojm>",
     "tabId":1898465604,"isCurrent":False}
]

# helper to strip WebsiteContent wrappers
def _strip_website_tags(s):
    return re.sub(r"<\/?WebsiteContent_[^>]+>", "", s or "")

def list_boards():
    return sorted([f for f in os.listdir(BOARDS_DIR) if f.endswith(".json")])

# draw rounded rectangle by composing shapes (returns list of ids)
def create_rounded_rect(canvas, x1, y1, x2, y2, r=12, **kwargs):
    rect1 = canvas.create_rectangle(x1 + r, y1, x2 - r, y2, **kwargs)
    rect2 = canvas.create_rectangle(x1, y1 + r, x2, y2 - r, **kwargs)
    o1 = canvas.create_oval(x1, y1, x1 + 2 * r, y1 + 2 * r, **kwargs)
    o2 = canvas.create_oval(x2 - 2 * r, y1, x2, y1 + 2 * r, **kwargs)
    o3 = canvas.create_oval(x1, y2 - 2 * r, x1 + 2 * r, y2, **kwargs)
    o4 = canvas.create_oval(x2 - 2 * r, y2 - 2 * r, x2, y2, **kwargs)
    return [rect1, rect2, o1, o2, o3, o4]

class RoundedDropdownWhiteboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Rounded Whiteboard")
        self.geometry("1200x800")
        self.minsize(700, 480)

        # default tool: select
        self.tool = tk.StringVar(value="select")
        self.stroke_color = "#0b132b"
        self.note_text_color = "#0b132b"
        self.stroke_width = tk.IntVar(value=3)
        self.font_family = tk.StringVar(value="Segoe UI")
        self.font_size = tk.IntVar(value=14)

        self.current_board = None
        self._drag = {"item": None, "x": 0, "y": 0}
        self.item_meta = {}

        self._setup_style()
        self._build_ui()
        self.populate_board_list()
        self.bind("<Configure>", self._on_window_resize)
        if list_boards():
            self.load_board(list_boards()[0])

    def _setup_style(self):
        style = ttk.Style(self)
        for t in ("clam", "alt", "default"):
            try:
                style.theme_use(t)
                break
            except Exception:
                pass
        # minimal rounded-like button appearance using padding and flat relief
        style.configure("Rounded.TButton", relief="flat", padding=8, background="#ffffff")
        style.map("Rounded.TButton", background=[("active", "#f0f4ff")])
        style.configure("Status.TLabel", background="#0b132b", foreground="#ffffff", padding=6)
        self.configure(bg="#f6f8fb")

    def _build_ui(self):
        # top toolbar container (we will swap between full toolbar and compact dropdown)
        self.topbar = ttk.Frame(self, padding=(10, 8))
        self.topbar.pack(side="top", fill="x")

        # full toolbar (visible on wide screens)
        self.full_toolbar = ttk.Frame(self.topbar)
        self.full_toolbar.pack(side="left", anchor="w")

        # tool buttons (rounded look)
        self.tool_buttons = {}
        tools = [("Select", "select"), ("Pen", "pen"), ("Arrow", "arrow"), ("Text", "text"), ("Note", "note"), ("Eraser", "eraser")]
        for label, val in tools:
            b = ttk.Radiobutton(self.full_toolbar, text=label, variable=self.tool, value=val, style="Rounded.TButton")
            b.pack(side="left", padx=6)
            self.tool_buttons[val] = b

        # compact dropdown (hidden by default)
        self.compact_frame = ttk.Frame(self.topbar)
        self.compact_var = tk.StringVar(value="Tools")
        self.compact_menu = ttk.Menubutton(self.compact_frame, text="Tools ▾", style="Rounded.TButton")
        self.compact_menu.menu = tk.Menu(self.compact_menu, tearoff=0)
        self.compact_menu["menu"] = self.compact_menu.menu
        for label, val in tools:
            self.compact_menu.menu.add_radiobutton(label=label, variable=self.tool, value=val)
        self.compact_menu.pack(side="left", padx=4)
        self.compact_frame.pack_forget()  # start hidden

        # right side controls
        right_controls = ttk.Frame(self.topbar)
        right_controls.pack(side="right", anchor="e")

        # stroke color preview
        self.color_btn = ttk.Button(right_controls, text="Stroke", command=self._pick_stroke, style="Rounded.TButton")
        self.color_btn.pack(side="left", padx=6)
        self.color_preview = tk.Canvas(right_controls, width=22, height=18, bg=self.stroke_color, highlightthickness=0)
        self.color_preview.pack(side="left", padx=(0,8))

        # note text color
        self.note_btn = ttk.Button(right_controls, text="Note Text", command=self._pick_note_text, style="Rounded.TButton")
        self.note_btn.pack(side="left", padx=6)
        self.note_preview = tk.Canvas(right_controls, width=22, height=18, bg=self.note_text_color, highlightthickness=0)
        self.note_preview.pack(side="left", padx=(0,8))

        # width and font
        ttk.Label(right_controls, text="W").pack(side="left", padx=(6,0))
        self.width_spin = ttk.Spinbox(right_controls, from_=1, to=40, width=3, textvariable=self.stroke_width)
        self.width_spin.pack(side="left", padx=4)
        self.font_combo = ttk.Combobox(right_controls, values=sorted(set(font.families())), width=16, textvariable=self.font_family)
        self.font_combo.pack(side="left", padx=6)
        self.font_size_spin = ttk.Spinbox(right_controls, from_=8, to=48, width=3, textvariable=self.font_size)
        self.font_size_spin.pack(side="left", padx=4)

        # action buttons
        ttk.Button(right_controls, text="Save", command=self.save_board, style="Rounded.TButton").pack(side="left", padx=6)
        ttk.Button(right_controls, text="Export PNG", command=self.export_png, style="Rounded.TButton").pack(side="left", padx=6)
        ttk.Button(right_controls, text="Toggle Sidebar", command=self.toggle_sidebar, style="Rounded.TButton").pack(side="left", padx=6)

        # main paned layout
        self.paned = ttk.Panedwindow(self, orient="horizontal")
        self.paned.pack(fill="both", expand=True, padx=12, pady=(8,12))

        # left sidebar
        self.left = ttk.Frame(self.paned, width=300)
        self.paned.add(self.left, weight=0)

        ttk.Label(self.left, text="Boards", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(6,2))
        self.board_list = tk.Listbox(self.left, height=6, bd=0, highlightthickness=0)
        self.board_list.pack(fill="x", pady=4)
        self.board_list.bind("<<ListboxSelect>>", lambda e: self.open_board())

        bframe = ttk.Frame(self.left)
        bframe.pack(fill="x", pady=4)
        ttk.Button(bframe, text="New", command=self.new_board, style="Rounded.TButton").pack(side="left", padx=2)
        ttk.Button(bframe, text="Delete", command=self.delete_board, style="Rounded.TButton").pack(side="left", padx=2)
        ttk.Button(bframe, text="Refresh", command=self.populate_board_list, style="Rounded.TButton").pack(side="left", padx=2)

        ttk.Separator(self.left).pack(fill="x", pady=6)
        ttk.Label(self.left, text="Notes", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(6,2))
        self.notes_list = tk.Listbox(self.left, height=12, bd=0, highlightthickness=0)
        self.notes_list.pack(fill="both", pady=4, expand=True)
        self.notes_list.bind("<<ListboxSelect>>", lambda e: self.focus_note_from_list())

        nbtns = ttk.Frame(self.left)
        nbtns.pack(fill="x", pady=4)
        ttk.Button(nbtns, text="Add", command=self.add_note_via_list, style="Rounded.TButton").pack(side="left", padx=2)
        ttk.Button(nbtns, text="Del", command=self.delete_note_via_list, style="Rounded.TButton").pack(side="left", padx=2)
        ttk.Button(nbtns, text="Import Tabs", command=self.import_tabs, style="Rounded.TButton").pack(side="left", padx=2)

        # right canvas
        self.right = ttk.Frame(self.paned)
        self.paned.add(self.right, weight=1)

        self.canvas = tk.Canvas(self.right, bg="#ffffff", highlightthickness=0, cursor="cross")
        self.canvas.pack(fill="both", expand=True)
        self._draw_grid()
        self.canvas.bind("<Configure>", lambda e: self._draw_grid())

        # canvas bindings
        self.canvas.bind("<ButtonPress-1>", self.on_down)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_up)
        self.canvas.bind("<Double-Button-1>", self.on_double)
        self.bind("<Delete>", lambda e: self.delete_selected())

        # status bar
        status = ttk.Frame(self, relief="flat")
        status.pack(side="bottom", fill="x")
        self.status_var = tk.StringVar(value="Select mode")
        ttk.Label(status, textvariable=self.status_var, style="Status.TLabel").pack(fill="x")

        # disable Import Tabs if no data
        if not isinstance(edge_all_open_tabs, list) or not edge_all_open_tabs:
            for child in nbtns.winfo_children():
                if getattr(child, "cget", lambda k: "")("text") == "Import Tabs":
                    child.state(["disabled"])

    # responsive: switch toolbar to dropdown when narrow
    def _on_window_resize(self, event):
        try:
            width = self.winfo_width()
        except Exception:
            return
        threshold = 820
        if width < threshold:
            # hide full toolbar, show compact dropdown
            if self.full_toolbar.winfo_ismapped():
                self.full_toolbar.pack_forget()
                self.compact_frame.pack(side="left", anchor="w")
        else:
            # show full toolbar
            if not self.full_toolbar.winfo_ismapped():
                self.compact_frame.pack_forget()
                self.full_toolbar.pack(side="left", anchor="w")

    def toggle_sidebar(self):
        panes = self.paned.panes()
        if str(self.left) in panes:
            self.paned.forget(self.left)
            self.status_var.set("Sidebar hidden")
        else:
            self.paned.insert(0, self.left)
            self.status_var.set("Sidebar shown")

    def _draw_grid(self, spacing=28, color="#f3f4f6"):
        self.canvas.delete("gridline")
        w = self.canvas.winfo_width() or 800
        h = self.canvas.winfo_height() or 600
        for x in range(0, w, spacing):
            self.canvas.create_line(x, 0, x, h, fill=color, tags=("gridline",), width=1)
        for y in range(0, h, spacing):
            self.canvas.create_line(0, y, w, y, fill=color, tags=("gridline",), width=1)
        self.canvas.tag_lower("gridline")

    def _pick_stroke(self):
        c = colorchooser.askcolor(color=self.stroke_color, title="Stroke color")
        if c and c[1]:
            self.stroke_color = c[1]
            self.color_preview.config(bg=self.stroke_color)

    def _pick_note_text(self):
        c = colorchooser.askcolor(color=self.note_text_color, title="Note text color")
        if c and c[1]:
            self.note_text_color = c[1]
            self.note_preview.config(bg=self.note_text_color)

    # board management
    def populate_board_list(self):
        self.board_list.delete(0, "end")
        for f in list_boards():
            self.board_list.insert("end", f)

    def new_board(self):
        name = simpledialog.askstring("New board", "Board name:", parent=self)
        if not name:
            return
        fname = f"{int(time.time())}_{name.replace(' ', '_')}.json"
        with open(os.path.join(BOARDS_DIR, fname), "w", encoding="utf-8") as f:
            json.dump({"items": []}, f)
        self.populate_board_list()
        self.load_board(fname)

    def open_board(self):
        sel = self.board_list.curselection()
        if not sel:
            return
        self.load_board(self.board_list.get(sel[0]))

    def load_board(self, fname):
        path = os.path.join(BOARDS_DIR, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            messagebox.showerror("Load error", "Could not load board file.")
            return
        self.canvas.delete("all")
        self._draw_grid()
        self.item_meta.clear()
        for it in data.get("items", []):
            self._create_from_serial(it)
        self.current_board = fname
        self.title(f"Whiteboard — {fname}")
        self.status_var.set(f"Loaded {fname}")
        self._refresh_notes_list()

    def save_board(self):
        if not self.current_board:
            name = simpledialog.askstring("Save As", "Filename (without extension):", parent=self)
            if not name:
                return
            self.current_board = f"{int(time.time())}_{name.replace(' ', '_')}.json"
        path = os.path.join(BOARDS_DIR, self.current_board)
        data = {"items": []}
        for cid in self.canvas.find_all():
            if "gridline" in self.canvas.gettags(cid):
                continue
            meta = self._serialize_item(cid)
            if meta:
                data["items"].append(meta)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        self.populate_board_list()
        self.status_var.set(f"Saved {self.current_board}")

    def delete_board(self):
        if not self.current_board:
            return
        if not messagebox.askyesno("Delete", f"Delete {self.current_board}?"):
            return
        os.remove(os.path.join(BOARDS_DIR, self.current_board))
        self.current_board = None
        self.populate_board_list()
        self.canvas.delete("all")
        self._draw_grid()
        self.item_meta.clear()
        self.status_var.set("Board deleted")
        self._refresh_notes_list()

    # canvas interactions
    def on_down(self, event):
        tool = self.tool.get()
        w = int(self.stroke_width.get())
        c = self.stroke_color
        if tool == "pen":
            item = self.canvas.create_line(event.x, event.y, event.x + 1, event.y + 1,
                                           fill=c, width=w, capstyle="round", smooth=True, tags=("user",))
            self.item_meta[item] = {"type": "line", "width": w}
            self._drag["item"] = item
        elif tool == "arrow":
            item = self.canvas.create_line(event.x, event.y, event.x, event.y, fill=c, width=w, arrow=tk.LAST, tags=("user",))
            self.item_meta[item] = {"type": "line", "width": w}
            self._drag["item"] = item
        elif tool == "text":
            txt = simpledialog.askstring("Text", "Enter text:", parent=self)
            if txt is None:
                return
            fam = self.font_family.get()
            fsize = int(self.font_size.get())
            item = self.canvas.create_text(event.x, event.y, text=txt, anchor="nw", font=(fam, fsize), fill=c, tags=("user",))
            self.item_meta[item] = {"type": "text", "font": (fam, fsize)}
            self._drag["item"] = item
        elif tool == "note":
            txt = simpledialog.askstring("Note", "Note text:", parent=self)
            if txt is None:
                return
            rect_id = self._create_note(event.x, event.y, txt)
            self._drag["item"] = rect_id
            self.status_var.set("Note added")
            self._refresh_notes_list()
        elif tool == "eraser":
            r = max(6, w)
            self._eraser_preview = self.canvas.create_oval(event.x - r, event.y - r, event.x + r, event.y + r,
                                                           outline="#9ca3af", dash=(3,3), tags=("eraser_preview",))
            self._erase_at(event.x, event.y, radius=r)
        elif tool == "select":
            items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
            if items:
                top = items[-1]
                if "gridline" in self.canvas.gettags(top):
                    self._drag["item"] = None
                    return
                self._drag["item"] = top
                self._drag["x"] = event.x
                self._drag["y"] = event.y
                self.canvas.itemconfig(top, dash=(3,3))
                self.status_var.set("Item selected")
            else:
                self._drag["item"] = None

    def on_move(self, event):
        tool = self.tool.get()
        item = self._drag.get("item")
        if tool == "pen" and item:
            coords = self.canvas.coords(item)
            coords.extend([event.x, event.y])
            self.canvas.coords(item, *coords)
        elif tool == "arrow" and item:
            x0, y0 = self.canvas.coords(item)[:2]
            self.canvas.coords(item, x0, y0, event.x, event.y)
        elif tool == "select" and item:
            dx = event.x - self._drag["x"]
            dy = event.y - self._drag["y"]
            tags = self.canvas.gettags(item)
            if "note" in tags or "note_part" in tags:
                group = self._note_group_for(item)
                if group:
                    for cid in group:
                        self.canvas.move(cid, dx, dy)
            else:
                self.canvas.move(item, dx, dy)
            self._drag["x"] = event.x
            self._drag["y"] = event.y
        elif tool == "eraser":
            r = max(6, int(self.stroke_width.get()))
            if hasattr(self, "_eraser_preview") and self._eraser_preview:
                self.canvas.coords(self._eraser_preview, event.x - r, event.y - r, event.x + r, event.y + r)
            self._erase_at(event.x, event.y, radius=r)

    def on_up(self, event):
        item = self._drag.get("item")
        if item and self.tool.get() == "select":
            try:
                self.canvas.itemconfig(item, dash=())
            except Exception:
                pass
        if hasattr(self, "_eraser_preview") and self._eraser_preview:
            try:
                self.canvas.delete(self._eraser_preview)
            except Exception:
                pass
            self._eraser_preview = None
        self._drag["item"] = None
        self._refresh_notes_list()

    def on_double(self, event):
        items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
        if not items:
            return
        top = items[-1]
        if self.canvas.type(top) == "text":
            cur = self.canvas.itemcget(top, "text")
            new = simpledialog.askstring("Edit text", "Text:", initialvalue=cur, parent=self)
            if new is not None:
                self.canvas.itemconfig(top, text=new)
                self.status_var.set("Text edited")
                self._refresh_notes_list()

    # notes (rounded)
    def _create_note(self, x, y, text, w=220, h=140, fill="#fff7c2"):
        r = 14
        parts = create_rounded_rect(self.canvas, x, y, x + w, y + h, r=r, fill=fill, outline="#eab308", width=1, tags=("note", "note_part"))
        fam = self.font_family.get()
        fsize = int(self.font_size.get())
        txt_id = self.canvas.create_text(x + 14, y + 14, text=text, anchor="nw", width=w - 28,
                                         font=(fam, fsize), fill=self.note_text_color, tags=("note", "note_part"))
        rect_id = parts[0]
        self.item_meta[rect_id] = {"type": "note", "parts": parts + [txt_id], "font": (fam, fsize), "text_color": self.note_text_color, "fill": fill}
        self.item_meta[txt_id] = {"type": "note_part", "parent": rect_id}
        return rect_id

    def _note_group_for(self, cid):
        tags = self.canvas.gettags(cid)
        if "note" in tags or "note_part" in tags:
            for c in self.canvas.find_withtag("note"):
                if self.canvas.type(c) in ("rectangle", "oval"):
                    bx = self.canvas.bbox(c)
                    bx2 = self.canvas.bbox(cid)
                    if not bx or not bx2:
                        continue
                    if not (bx2[2] < bx[0] or bx2[0] > bx[2] or bx2[3] < bx[1] or bx2[1] > bx[3]):
                        parts = [p for p in self.canvas.find_overlapping(bx[0], bx[1], bx[2], bx[3]) if "note_part" in self.canvas.gettags(p)]
                        return parts
        return None

    def _refresh_notes_list(self):
        self.notes_list.delete(0, "end")
        notes = []
        for cid in self.canvas.find_all():
            if self.canvas.type(cid) in ("rectangle", "oval") and "note" in self.canvas.gettags(cid):
                bbox = self.canvas.bbox(cid) or (0,0,0,0)
                texts = [t for t in self.canvas.find_overlapping(*bbox) if self.canvas.type(t) == "text"]
                text = ""
                if texts:
                    text = self.canvas.itemcget(texts[0], "text")
                notes.append((cid, text))
        for cid, text in notes:
            display = f"{cid}: {text[:40].replace('\\n',' ')}"
            self.notes_list.insert("end", display)

    def add_note_via_list(self):
        w = self.canvas.winfo_width() // 2
        h = self.canvas.winfo_height() // 2
        txt = simpledialog.askstring("Note", "Note text:", parent=self)
        if txt is None:
            return
        self._create_note(w - 110, h - 70, txt)
        self._refresh_notes_list()

    def focus_note_from_list(self):
        sel = self.notes_list.curselection()
        if not sel:
            return
        entry = self.notes_list.get(sel[0])
        cid = int(entry.split(":",1)[0])
        bbox = self.canvas.bbox(cid)
        if bbox:
            cx = (bbox[0] + bbox[2]) // 2
            cy = (bbox[1] + bbox[3]) // 2
            self.tool.set("select")
            self._drag["item"] = cid
            self._drag["x"] = cx
            self._drag["y"] = cy
            self.canvas.itemconfig(cid, dash=(3,3))

    def delete_note_via_list(self):
        sel = self.notes_list.curselection()
        if not sel:
            return
        entry = self.notes_list.get(sel[0])
        cid = int(entry.split(":",1)[0])
        group = self._note_group_for(cid) or [cid]
        if messagebox.askyesno("Delete note", "Delete selected note?"):
            for it in group:
                try:
                    self.canvas.delete(it)
                    self.item_meta.pop(it, None)
                except Exception:
                    pass
            self._refresh_notes_list()
            self.status_var.set("Note deleted")

    # eraser
    def _erase_at(self, x, y, radius=10):
        bbox = (x - radius, y - radius, x + radius, y + radius)
        items = self.canvas.find_overlapping(*bbox)
        for it in items:
            if "gridline" in self.canvas.gettags(it):
                continue
            if "eraser_preview" in self.canvas.gettags(it):
                continue
            try:
                self.canvas.delete(it)
                self.item_meta.pop(it, None)
                self.status_var.set("Erased")
            except Exception:
                pass
        self._refresh_notes_list()

    # serialization
    def _serialize_item(self, cid):
        typ = self.canvas.type(cid)
        if typ == "line":
            coords = self.canvas.coords(cid)
            return {"type":"line","coords":coords,"fill":self.canvas.itemcget(cid,"fill"),"width":float(self.canvas.itemcget(cid,"width") or 1),"arrow":self.canvas.itemcget(cid,"arrow") or ""}
        if typ == "text":
            tags = self.canvas.gettags(cid)
            if "note_part" in tags:
                return None
            return {"type":"text","coords":self.canvas.coords(cid),"text":self.canvas.itemcget(cid,"text"),"fill":self.canvas.itemcget(cid,"fill"),"font":self.canvas.itemcget(cid,"font")}
        if typ in ("rectangle","oval"):
            tags = self.canvas.gettags(cid)
            if "note" in tags:
                bbox = self.canvas.bbox(cid) or [0,0,0,0]
                texts = [t for t in self.canvas.find_overlapping(*bbox) if self.canvas.type(t) == "text"]
                text = ""
                font_spec = f"{self.font_family.get()} {self.font_size.get()}"
                text_color = "#000000"
                if texts:
                    text = self.canvas.itemcget(texts[0],"text")
                    font_spec = self.canvas.itemcget(texts[0],"font")
                    text_color = self.canvas.itemcget(texts[0],"fill")
                return {"type":"note","coords":bbox,"text":text,"fill":self.canvas.itemcget(cid,"fill"),"font":font_spec,"text_color":text_color}
        return None

    def _create_from_serial(self, meta):
        if meta["type"] == "line":
            arrow = meta.get("arrow","")
            if arrow:
                item = self.canvas.create_line(*meta["coords"], fill=meta.get("fill","#000"), width=meta.get("width",2), arrow=tk.LAST, tags=("user",))
            else:
                item = self.canvas.create_line(*meta["coords"], fill=meta.get("fill","#000"), width=meta.get("width",2), tags=("user",))
            self.item_meta[item] = {"type":"line","width":meta.get("width",2)}
        elif meta["type"] == "text":
            x,y = meta.get("coords",[10,10])
            font_spec = meta.get("font",(self.font_family.get(),self.font_size.get()))
            item = self.canvas.create_text(x,y,text=meta.get("text",""),anchor="nw",fill=meta.get("fill","#000"),font=font_spec,tags=("user",))
            self.item_meta[item] = {"type":"text","font":font_spec}
        elif meta["type"] == "note":
            bbox = meta.get("coords",[10,10,230,150])
            x1,y1,x2,y2 = bbox
            w = x2 - x1; h = y2 - y1
            rect_id = create_rounded_rect(self.canvas, x1, y1, x1 + w, y1 + h, r=14, fill=meta.get("fill","#fff7c2"), outline="#eab308", width=1)
            rect = rect_id[0]
            txt = self.canvas.create_text(x1 + 14, y1 + 14, text=meta.get("text",""), anchor="nw", width=w - 28,
                                          font=meta.get("font",(self.font_family.get(),self.font_size.get())), fill=meta.get("text_color","#111827"), tags=("note","note_part"))
            self.item_meta[rect] = {"type":"note","parts":rect_id + [txt],"font":meta.get("font",(self.font_family.get(),self.font_size.get())),"text_color":meta.get("text_color","#111827")}
            self.item_meta[txt] = {"type":"note_part","parent":rect}

    # utilities
    def export_png(self):
        if not HAS_PIL:
            messagebox.showwarning("Pillow missing", "Pillow not installed. Install Pillow to enable PNG export.")
            return
        self.update()
        x = self.canvas.winfo_rootx()
        y = self.canvas.winfo_rooty()
        x1 = x + self.canvas.winfo_width()
        y1 = y + self.canvas.winfo_height()
        img = ImageGrab.grab(bbox=(x, y, x1, y1))
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG","*.png")])
        if not path:
            return
        img.save(path)
        self.status_var.set(f"Exported PNG to {os.path.basename(path)}")
        messagebox.showinfo("Exported", f"Saved PNG to {path}")

    def delete_selected(self):
        sel = self.canvas.find_withtag("current")
        if sel:
            top = sel[-1]
            if "note_part" in self.canvas.gettags(top) or "note" in self.canvas.gettags(top):
                group = self._note_group_for(top) or [top]
                for it in group:
                    try:
                        self.canvas.delete(it)
                        self.item_meta.pop(it, None)
                    except Exception:
                        pass
                self.status_var.set("Deleted note")
            else:
                try:
                    self.canvas.delete(top)
                    self.item_meta.pop(top, None)
                    self.status_var.set("Deleted item")
                except Exception:
                    pass
            self._refresh_notes_list()

    def import_tabs(self):
        if not isinstance(edge_all_open_tabs, list) or not edge_all_open_tabs:
            messagebox.showinfo("Import Tabs", "No tab metadata available.")
            return
        x = 40; y = 40; gap = 24
        for tab in edge_all_open_tabs:
            title = _strip_website_tags(tab.get("pageTitle","")) or _strip_website_tags(tab.get("pageUrl",""))
            if not title:
                continue
            url = _strip_website_tags(tab.get("pageUrl",""))
            text = title
            if url:
                text += "\n" + url
            self._create_note(x, y, text)
            y += 160 + gap
            if y > self.canvas.winfo_height() - 120:
                y = 40; x += 260 + gap
        self._refresh_notes_list()
        self.status_var.set("Imported tabs as notes")

if __name__ == "__main__":
    app = RoundedDropdownWhiteboard()
    app.mainloop()
