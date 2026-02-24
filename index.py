#!/usr/bin/env python3
"""
Responsive Whiteboard with Note Text Color and Narrow-screen UI toggle
- Features: pen, arrow, text, select, eraser, note
- New: Note text color picker; apply to new notes and selected notes
- New: Toggle Sidebar to maximize canvas on narrow screens
- Save/load boards as JSON in ./boards (note text color persisted)
- Optional Pillow for PNG export
Run: python whiteboard_responsive_notes_color.py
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

# Example edge tabs (kept for import feature)
edge_all_open_tabs = [
{"pageTitle":"<WebsiteContent_juiDw5rxZ8L9b7oUBikx9>GitHub</WebsiteContent_juiDw5rxZ8L9b7oUBikx9>","pageUrl":"<WebsiteContent_juiDw5rxZ8L9b7oUBikx9>https://github.com</WebsiteContent_juiDw5rxZ8L9b7oUBikx9>","tabId":1898465434,"isCurrent":True},
{"pageTitle":"<WebsiteContent_juiDw5rxZ8L9b7oUBikx9>Cloudflare Dashboard | Manage Your Account</WebsiteContent_juiDw5rxZ8L9b7oUBikx9>","pageUrl":"<WebsiteContent_juiDw5rxZ8L9b7oUBikx9>https://dash.cloudflare.com/...</WebsiteContent_juiDw5rxZ8L9b7oUBikx9>","tabId":1898464823,"isCurrent":False},
]

def list_boards():
    return sorted([f for f in os.listdir(BOARDS_DIR) if f.endswith(".json")])

def _strip_website_tags(s):
    return re.sub(r"<\/?WebsiteContent_[^>]+>", "", s or "")

class ResponsiveWhiteboardNotesColor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Responsive Whiteboard")
        self.geometry("1200x800")
        self.minsize(700, 500)

        # state
        self.tool = tk.StringVar(value="pen")
        self.color = "#1f2937"
        self.note_text_color = "#000000"   # new: default note text color
        self.width = tk.IntVar(value=3)
        self.font_family = tk.StringVar(value="Segoe UI")
        self.font_size = tk.IntVar(value=14)
        self.current_board = None
        self._drag_data = {"item": None, "x": 0, "y": 0}
        self._eraser_preview = None

        # canvas scaling state
        self._last_canvas_size = (1000, 700)
        self.item_meta = {}  # metadata per item

        self._setup_style()
        self._create_ui()
        self.populate_board_list()
        if list_boards():
            self.load_board(list_boards()[0])

    def _setup_style(self):
        style = ttk.Style(self)
        for theme in ("clam", "alt", "default"):
            try:
                style.theme_use(theme)
                break
            except Exception:
                pass
        style.configure("Tool.TButton", padding=6)
        style.configure("TFrame", background="#f7fafc")
        style.configure("Status.TLabel", background="#111827", foreground="#f9fafb", padding=6)
        self.configure(bg="#f7fafc")

    def _create_ui(self):
        # top toolbar
        self.toolbar = ttk.Frame(self, padding=(6, 6))
        self.toolbar.pack(side="top", fill="x")

        # tool buttons
        for sym, val, tip in [("🖊️","pen","Pen"),("➡️","arrow","Arrow"),("🅰️","text","Text"),
                              ("🔲","select","Select"),("🧽","eraser","Eraser"),("🗒️","note","Note")]:
            b = ttk.Radiobutton(self.toolbar, text=f"{sym} {tip}", value=val, variable=self.tool, style="Tool.TButton")
            b.pack(side="left", padx=3)

        ttk.Separator(self.toolbar, orient="vertical").pack(side="left", padx=6, fill="y")

        # color pickers
        self.color_btn = ttk.Button(self.toolbar, text="Color", command=self.choose_color, style="Tool.TButton")
        self.color_btn.pack(side="left", padx=3)
        self.color_preview = tk.Canvas(self.toolbar, width=22, height=18, bg=self.color, highlightthickness=1)
        self.color_preview.pack(side="left", padx=(0,8))

        # note text color picker (new)
        self.note_text_btn = ttk.Button(self.toolbar, text="Note Text Color", command=self.choose_note_text_color, style="Tool.TButton")
        self.note_text_btn.pack(side="left", padx=3)
        self.note_text_preview = tk.Canvas(self.toolbar, width=22, height=18, bg=self.note_text_color, highlightthickness=1)
        self.note_text_preview.pack(side="left", padx=(0,8))

        # apply note text color to selected note
        self.apply_note_text_btn = ttk.Button(self.toolbar, text="Apply Note Text Color", command=self.apply_note_text_color_to_selected)
        self.apply_note_text_btn.pack(side="left", padx=6)

        ttk.Separator(self.toolbar, orient="vertical").pack(side="left", padx=6, fill="y")

        # width and font
        ttk.Label(self.toolbar, text="Width").pack(side="left")
        self.width_spin = ttk.Spinbox(self.toolbar, from_=1, to=60, width=4, textvariable=self.width)
        self.width_spin.pack(side="left", padx=6)
        ttk.Label(self.toolbar, text="Font").pack(side="left", padx=(8,0))
        fonts = sorted(set(font.families()))
        self.font_combo = ttk.Combobox(self.toolbar, values=fonts, width=18, textvariable=self.font_family)
        self.font_combo.pack(side="left", padx=6)
        ttk.Label(self.toolbar, text="Size").pack(side="left")
        self.font_size_spin = ttk.Spinbox(self.toolbar, from_=8, to=48, width=4, textvariable=self.font_size)
        self.font_size_spin.pack(side="left", padx=6)

        # toggle sidebar for narrow screens (new)
        ttk.Separator(self.toolbar, orient="vertical").pack(side="left", padx=6, fill="y")
        self.toggle_sidebar_btn = ttk.Button(self.toolbar, text="Toggle Sidebar", command=self.toggle_sidebar)
        self.toggle_sidebar_btn.pack(side="left", padx=6)

        # board controls
        ttk.Button(self.toolbar, text="New", command=self.new_board).pack(side="right", padx=4)
        ttk.Button(self.toolbar, text="Save", command=self.save_board).pack(side="right", padx=4)
        ttk.Button(self.toolbar, text="Export PNG", command=self.export_png).pack(side="right", padx=4)

        # main paned window
        self.paned = ttk.Panedwindow(self, orient="horizontal")
        self.paned.pack(fill="both", expand=True, padx=8, pady=(6,8))

        # left sidebar (boards + notes)
        self.left_frame = ttk.Frame(self.paned, width=300)
        self.paned.add(self.left_frame, weight=0)

        ttk.Label(self.left_frame, text="Boards", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(4,2))
        self.board_list = tk.Listbox(self.left_frame, height=6)
        self.board_list.pack(fill="x", pady=4)
        self.board_list.bind("<<ListboxSelect>>", self.on_board_select)

        bframe = ttk.Frame(self.left_frame)
        bframe.pack(fill="x", pady=4)
        ttk.Button(bframe, text="Open", command=self.open_board).pack(side="left", padx=2)
        ttk.Button(bframe, text="Delete", command=self.delete_board).pack(side="left", padx=2)
        ttk.Button(bframe, text="Refresh", command=self.populate_board_list).pack(side="left", padx=2)

        ttk.Separator(self.left_frame).pack(fill="x", pady=6)
        ttk.Label(self.left_frame, text="Notes", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(4,2))
        self.notes_list = tk.Listbox(self.left_frame, height=12)
        self.notes_list.pack(fill="both", pady=4, expand=True)
        self.notes_list.bind("<<ListboxSelect>>", self.on_note_select)

        nbtns = ttk.Frame(self.left_frame)
        nbtns.pack(fill="x", pady=4)
        ttk.Button(nbtns, text="Add Note", command=self.add_note_via_list).pack(side="left", padx=2)
        ttk.Button(nbtns, text="Delete Note", command=self.delete_note_via_list).pack(side="left", padx=2)
        ttk.Button(nbtns, text="Import Tabs", command=self.import_tabs).pack(side="left", padx=2)

        # right: canvas
        self.right_frame = ttk.Frame(self.paned)
        self.paned.add(self.right_frame, weight=1)

        self.canvas = tk.Canvas(self.right_frame, bg="#ffffff", highlightthickness=0, cursor="cross")
        self.canvas.pack(fill="both", expand=True)
        self._draw_grid()
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        # canvas interactions
        self.canvas.bind("<ButtonPress-1>", self.on_down)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_up)
        self.canvas.bind("<Double-Button-1>", self.on_double_click)
        self.bind("<Delete>", self.delete_selected)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # status bar
        status = ttk.Frame(self, relief="flat")
        status.pack(side="bottom", fill="x")
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(status, textvariable=self.status_var, style="Status.TLabel").pack(fill="x")

        # disable Import Tabs if no data
        if not isinstance(edge_all_open_tabs, list) or not edge_all_open_tabs:
            for child in nbtns.winfo_children():
                if getattr(child, "cget", lambda k: "")("text") == "Import Tabs":
                    child.state(["disabled"])

    # ---------- responsive helpers ----------
    def toggle_sidebar(self):
        # hide/show left_frame in paned window
        panes = self.paned.panes()
        if str(self.left_frame) in panes:
            self.paned.forget(self.left_frame)
            self.status_var.set("Sidebar hidden")
        else:
            self.paned.insert(0, self.left_frame)
            self.status_var.set("Sidebar shown")

    def _on_canvas_configure(self, event):
        new_size = (max(1, event.width), max(1, event.height))
        old_size = self._last_canvas_size
        if old_size == new_size:
            return
        sx = new_size[0] / old_size[0]
        sy = new_size[1] / old_size[1]
        s = min(sx, sy)
        if s != 1.0:
            try:
                self.canvas.scale("all", 0, 0, s, s)
            except Exception:
                pass
            # update fonts and widths from metadata
            for cid, meta in list(self.item_meta.items()):
                if not self._item_exists(cid):
                    self.item_meta.pop(cid, None)
                    continue
                if meta["type"] == "line":
                    meta["orig_width"] *= s
                    try:
                        self.canvas.itemconfig(cid, width=meta["orig_width"])
                    except Exception:
                        pass
                elif meta["type"] == "text":
                    fam, fsize = meta["orig_font"]
                    new_size_font = max(6, int(round(fsize * s)))
                    meta["orig_font"] = (fam, new_size_font)
                    try:
                        self.canvas.itemconfig(cid, font=(fam, new_size_font))
                    except Exception:
                        pass
                elif meta["type"] == "note":
                    # update text part font
                    for part in meta.get("parts", []):
                        if not self._item_exists(part):
                            continue
                        if self.canvas.type(part) == "text":
                            fam, fsize = meta["orig_font"]
                            new_size_font = max(6, int(round(fsize * s)))
                            meta["orig_font"] = (fam, new_size_font)
                            try:
                                self.canvas.itemconfig(part, font=(fam, new_size_font))
                            except Exception:
                                pass
            self._last_canvas_size = new_size
            self._draw_grid()

    def _item_exists(self, cid):
        try:
            return cid in self.canvas.find_all()
        except Exception:
            return False

    def _draw_grid(self, spacing=24, color="#f3f4f6"):
        self.canvas.delete("gridline")
        w = self.canvas.winfo_width() or 1000
        h = self.canvas.winfo_height() or 600
        for x in range(0, w, spacing):
            self.canvas.create_line(x, 0, x, h, fill=color, tags=("gridline",), width=1)
        for y in range(0, h, spacing):
            self.canvas.create_line(0, y, w, y, fill=color, tags=("gridline",), width=1)
        self.canvas.tag_lower("gridline")

    # ---------- board file management ----------
    def populate_board_list(self):
        self.board_list.delete(0, "end")
        for f in list_boards():
            self.board_list.insert("end", f)

    def new_board(self):
        name = simpledialog.askstring("New board", "Board name:", parent=self)
        if not name:
            return
        fname = f"{int(time.time())}_{name.replace(' ', '_')}.json"
        path = os.path.join(BOARDS_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"items": []}, f)
        self.populate_board_list()
        self.load_board(fname)

    def open_board(self):
        sel = self.board_list.curselection()
        if not sel:
            return
        self.load_board(self.board_list.get(sel[0]))

    def on_board_select(self, _ev=None):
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
        self.item_meta.clear()
        self._draw_grid()
        for it in data.get("items", []):
            self._create_from_serial(it)
        self.current_board = fname
        self.title(f"Responsive Whiteboard — {fname}")
        self.status_var.set(f"Loaded {fname}")
        self._refresh_notes_list()

    def save_board(self):
        if not self.current_board:
            return self.save_board_as()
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

    def save_board_as(self):
        name = simpledialog.askstring("Save As", "Filename (without extension):", parent=self)
        if not name:
            return
        fname = f"{int(time.time())}_{name.replace(' ', '_')}.json"
        self.current_board = fname
        self.save_board()
        self.populate_board_list()

    def delete_board(self):
        if not self.current_board:
            return
        if not messagebox.askyesno("Delete", f"Delete {self.current_board}?"):
            return
        os.remove(os.path.join(BOARDS_DIR, self.current_board))
        self.current_board = None
        self.populate_board_list()
        self.canvas.delete("all")
        self.item_meta.clear()
        self._draw_grid()
        self.title("Responsive Whiteboard")
        self.status_var.set("Deleted board")
        self._refresh_notes_list()

    # ---------- canvas interactions ----------
    def on_down(self, event):
        tool = self.tool.get()
        w = self.width.get()
        color = self.color
        if tool == "pen":
            item = self.canvas.create_line(event.x, event.y, event.x + 1, event.y + 1,
                                           fill=color, width=w, capstyle="round", smooth=True)
            self.item_meta[item] = {"type": "line", "orig_width": float(w)}
            self._drag_data["item"] = item
        elif tool == "arrow":
            item = self.canvas.create_line(event.x, event.y, event.x, event.y,
                                           fill=color, width=w, arrow=tk.LAST)
            self.item_meta[item] = {"type": "line", "orig_width": float(w)}
            self._drag_data["item"] = item
        elif tool == "text":
            txt = simpledialog.askstring("Text", "Enter text:", parent=self)
            if txt is None:
                return
            fam = self.font_family.get()
            fsize = int(self.font_size.get())
            item = self.canvas.create_text(event.x, event.y, text=txt, anchor="nw",
                                           fill=color, font=(fam, fsize))
            self.item_meta[item] = {"type": "text", "orig_font": (fam, fsize)}
            self.canvas.itemconfig(item, tags=("draggable",))
            self.status_var.set("Text added")
            self._refresh_notes_list()
        elif tool == "note":
            txt = simpledialog.askstring("Note", "Note text:", parent=self)
            if txt is None:
                return
            rect = self._create_note(event.x, event.y, txt)
            self.status_var.set("Note added")
            self._refresh_notes_list()
        elif tool == "select":
            items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
            if items:
                top = items[-1]
                if "gridline" in self.canvas.gettags(top):
                    self._drag_data["item"] = None
                    return
                self._drag_data["item"] = top
                self._drag_data["x"] = event.x
                self._drag_data["y"] = event.y
                self._highlight_item(top, True)
                self.status_var.set("Item selected")
            else:
                self._drag_data["item"] = None
        elif tool == "eraser":
            r = max(6, w)
            self._eraser_preview = self.canvas.create_oval(event.x - r, event.y - r, event.x + r, event.y + r,
                                                           outline="#888", dash=(2, 2), tags=("eraser_preview",))
            self._erase_at(event.x, event.y, radius=r)

    def on_move(self, event):
        tool = self.tool.get()
        item = self._drag_data.get("item")
        if tool == "pen" and item:
            coords = self.canvas.coords(item)
            coords.extend([event.x, event.y])
            self.canvas.coords(item, *coords)
        elif tool == "arrow" and item:
            x0, y0 = self.canvas.coords(item)[:2]
            self.canvas.coords(item, x0, y0, event.x, event.y)
        elif tool == "select" and item:
            dx = event.x - self._drag_data["x"]
            dy = event.y - self._drag_data["y"]
            tags = self.canvas.gettags(item)
            if "note" in tags or "note_part" in tags:
                group = self._note_group_for(item)
                if group:
                    for cid in group:
                        self.canvas.move(cid, dx, dy)
            else:
                self.canvas.move(item, dx, dy)
            self._drag_data["x"] = event.x
            self._drag_data["y"] = event.y
        elif tool == "eraser":
            r = max(6, self.width.get())
            if self._eraser_preview:
                self.canvas.coords(self._eraser_preview, event.x - r, event.y - r, event.x + r, event.y + r)
            self._erase_at(event.x, event.y, radius=r)

    def on_up(self, event):
        item = self._drag_data.get("item")
        if item and self.tool.get() == "select":
            try:
                self._highlight_item(item, False)
            except Exception:
                pass
        if self._eraser_preview:
            try:
                self.canvas.delete(self._eraser_preview)
            except Exception:
                pass
            self._eraser_preview = None
        self._drag_data["item"] = None
        self._refresh_notes_list()

    def on_double_click(self, event):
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

    # ---------- notes helpers ----------
    def _create_note(self, x, y, text, w=220, h=140, fill="#fff59d"):
        fam = self.font_family.get()
        fsize = int(self.font_size.get())
        rect = self.canvas.create_rectangle(x, y, x + w, y + h, fill=fill, outline="#b59f00", width=2, tags=("note", "note_part"))
        txt = self.canvas.create_text(x + 8, y + 8, text=text, anchor="nw", width=w - 16,
                                      font=(fam, fsize), fill=self.note_text_color, tags=("note", "note_part"))
        # store metadata: note group parts and original font and text color
        self.item_meta[rect] = {"type": "note", "parts": [rect, txt], "orig_font": (fam, fsize), "text_color": self.note_text_color}
        self.item_meta[txt] = {"type": "note_part", "parent": rect}
        return rect

    def _note_group_for(self, cid):
        tags = self.canvas.gettags(cid)
        if "note" in tags or "note_part" in tags:
            for c in self.canvas.find_withtag("note"):
                if self.canvas.type(c) == "rectangle":
                    bx = self.canvas.bbox(c)
                    bx2 = self.canvas.bbox(cid)
                    if not bx or not bx2:
                        continue
                    if not (bx2[2] < bx[0] or bx2[0] > bx[2] or bx2[3] < bx[1] or bx2[1] > bx[3]):
                        parts = [p for p in self.canvas.find_overlapping(bx[0], bx[1], bx[2], bx[3]) if "note_part" in self.canvas.gettags(p)]
                        return parts
        return None

    def _highlight_item(self, cid, on=True):
        try:
            if on:
                self.canvas.itemconfig(cid, dash=(3, 3))
            else:
                self.canvas.itemconfig(cid, dash=())
        except Exception:
            pass

    def _refresh_notes_list(self):
        self.notes_list.delete(0, "end")
        notes = []
        for cid in self.canvas.find_all():
            if self.canvas.type(cid) == "rectangle" and "note" in self.canvas.gettags(cid):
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

    def on_note_select(self, _ev=None):
        sel = self.notes_list.curselection()
        if not sel:
            return
        entry = self.notes_list.get(sel[0])
        cid = int(entry.split(":", 1)[0])
        bbox = self.canvas.bbox(cid)
        if bbox:
            cx = (bbox[0] + bbox[2]) // 2
            cy = (bbox[1] + bbox[3]) // 2
            self.tool.set("select")
            self._drag_data["item"] = cid
            self._drag_data["x"] = cx
            self._drag_data["y"] = cy
            self._highlight_item(cid, True)

    def delete_note_via_list(self):
        sel = self.notes_list.curselection()
        if not sel:
            return
        entry = self.notes_list.get(sel[0])
        cid = int(entry.split(":", 1)[0])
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

    # ---------- eraser helper ----------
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
                self.status_var.set("Erased item")
            except Exception:
                pass
        self._refresh_notes_list()

    # ---------- serialization ----------
    def _serialize_item(self, cid):
        typ = self.canvas.type(cid)
        if typ == "line":
            coords = self.canvas.coords(cid)
            opts = {"type":"line","coords":coords,"fill":self.canvas.itemcget(cid,"fill"),
                    "width":float(self.canvas.itemcget(cid,"width") or self.width.get()),
                    "arrow":self.canvas.itemcget(cid,"arrow") or ""}
            return opts
        if typ == "text":
            tags = self.canvas.gettags(cid)
            if "note_part" in tags:
                return None
            opts = {"type":"text","coords":self.canvas.coords(cid),"text":self.canvas.itemcget(cid,"text"),
                    "fill":self.canvas.itemcget(cid,"fill"),"font":self.canvas.itemcget(cid,"font")}
            return opts
        if typ == "rectangle":
            tags = self.canvas.gettags(cid)
            if "note" in tags:
                bbox = self.canvas.bbox(cid) or [0,0,0,0]
                texts = [t for t in self.canvas.find_overlapping(*bbox) if self.canvas.type(t)=="text"]
                text = ""
                font_spec = f"{self.font_family.get()} {self.font_size.get()}"
                text_color = "#000000"
                if texts:
                    text = self.canvas.itemcget(texts[0],"text")
                    font_spec = self.canvas.itemcget(texts[0],"font")
                    text_color = self.canvas.itemcget(texts[0],"fill")
                opts = {"type":"note","coords":bbox,"text":text,"fill":self.canvas.itemcget(cid,"fill"),
                        "font":font_spec,"text_color":text_color}
                return opts
        return None

    def _create_from_serial(self, meta):
        if meta["type"] == "line":
            arrow = meta.get("arrow","")
            if arrow:
                item = self.canvas.create_line(*meta["coords"], fill=meta.get("fill","#000"),
                                              width=meta.get("width",2), arrow=tk.LAST)
            else:
                item = self.canvas.create_line(*meta["coords"], fill=meta.get("fill","#000"),
                                              width=meta.get("width",2))
            self.item_meta[item] = {"type":"line","orig_width":float(meta.get("width",2))}
        elif meta["type"] == "text":
            x,y = meta.get("coords",[10,10])
            font_spec = meta.get("font",(self.font_family.get(),self.font_size.get()))
            item = self.canvas.create_text(x,y,text=meta.get("text",""),anchor="nw",
                                           fill=meta.get("fill","#000"),font=font_spec)
            if isinstance(font_spec,str):
                parts = font_spec.split()
                try:
                    fam = " ".join(parts[:-1]); fsize = int(parts[-1])
                except Exception:
                    fam, fsize = self.font_family.get(), self.font_size.get()
            else:
                fam, fsize = font_spec
            self.item_meta[item] = {"type":"text","orig_font":(fam,int(fsize))}
        elif meta["type"] == "note":
            bbox = meta.get("coords",[10,10,230,150])
            x1,y1,x2,y2 = bbox
            w = x2 - x1; h = y2 - y1
            font_spec = meta.get("font",(self.font_family.get(),self.font_size.get()))
            rect = self.canvas.create_rectangle(x1,y1,x1+w,y1+h, fill=meta.get("fill","#fff59d"),
                                                outline="#b59f00", width=2, tags=("note","note_part"))
            txt = self.canvas.create_text(x1+8,y1+8, text=meta.get("text",""), anchor="nw", width=w-16,
                                          font=font_spec, fill=meta.get("text_color", "#000000"), tags=("note","note_part"))
            # store metadata
            if isinstance(font_spec,str):
                parts = font_spec.split()
                try:
                    fam = " ".join(parts[:-1]); fsize = int(parts[-1])
                except Exception:
                    fam, fsize = self.font_family.get(), self.font_size.get()
            else:
                fam, fsize = font_spec
            self.item_meta[rect] = {"type":"note","parts":[rect,txt],"orig_font":(fam,int(fsize)),"text_color":meta.get("text_color","#000000")}
            self.item_meta[txt] = {"type":"note_part","parent":rect}

    # ---------- utilities ----------
    def choose_color(self):
        c = colorchooser.askcolor(color=self.color, title="Choose color")
        if c and c[1]:
            self.color = c[1]
            self.color_preview.config(bg=self.color)
            self.status_var.set(f"Color set to {self.color}")

    def choose_note_text_color(self):
        c = colorchooser.askcolor(color=self.note_text_color, title="Choose note text color")
        if c and c[1]:
            self.note_text_color = c[1]
            self.note_text_preview.config(bg=self.note_text_color)
            self.status_var.set(f"Note text color set to {self.note_text_color}")

    def apply_note_text_color_to_selected(self):
        # apply current note_text_color to selected note (or note under cursor)
        sel = self.canvas.find_withtag("current")
        if not sel:
            messagebox.showinfo("Apply Note Text Color", "Hover over a note and click 'Apply Note Text Color' or select a note from the list.")
            return
        top = sel[-1]
        group = self._note_group_for(top) or []
        if not group:
            messagebox.showinfo("Apply Note Text Color", "No note found at cursor.")
            return
        # find text part(s) and update color and metadata
        for part in group:
            if self.canvas.type(part) == "text":
                try:
                    self.canvas.itemconfig(part, fill=self.note_text_color)
                    parent = self.item_meta.get(part, {}).get("parent")
                    if parent:
                        self.item_meta[parent]["text_color"] = self.note_text_color
                except Exception:
                    pass
        self.status_var.set("Applied note text color to selected note")
        self._refresh_notes_list()

    def export_png(self):
        if not HAS_PIL:
            messagebox.showwarning("Pillow missing", "Pillow is not installed. Install it to enable PNG export.")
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

    def delete_selected(self, _ev=None):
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
            messagebox.showinfo("Import Tabs", "No tab metadata available to import.")
            return
        x = 40; y = 40; gap = 30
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

    def on_close(self):
        if messagebox.askyesno("Quit", "Save current board before quitting?"):
            self.save_board()
        self.destroy()

if __name__ == "__main__":
    app = ResponsiveWhiteboardNotesColor()
    app.mainloop()
