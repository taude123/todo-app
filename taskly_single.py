import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3, os
from datetime import date, datetime

# ── DATABASE ──────────────────────────────────────────────
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "todo.db")

def query(sql, params=(), fetch=None):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.execute(sql, params)
    con.commit()
    result = cur.fetchall() if fetch == "all" else cur.fetchone() if fetch == "one" else None
    con.close()
    return [dict(r) for r in result] if result and fetch == "all" else dict(result) if result else None

def setup():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS todos(id INTEGER PRIMARY KEY, user_id INTEGER, date TEXT, text TEXT, priority TEXT, category TEXT, done INTEGER DEFAULT 0)")
    con.commit(); con.close()

# ── HELPERS ───────────────────────────────────────────────
CATS = ["Work", "Personal", "Health", "Learning", "Shopping", "Other"]
PRIS = ["High", "Medium", "Low"]
TODAY = str(date.today())

def greeting():
    h = datetime.now().hour
    return "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"

def fmt_date(d):
    return datetime.strptime(d, "%Y-%m-%d").strftime("%A, %B %d %Y")

# ── COLORS & FONTS ────────────────────────────────────────
BG, SURF, SIDE = "#1E1E2E", "#2A2A3E", "#16213E"
TX, TX2, TX3   = "#E8E8F0", "#A0A0B8", "#6B6B88"
ACC, ACC2      = "#7C3AED", "#A78BFA"
GRN, RED, YEL  = "#10B981", "#EF4444", "#F59E0B"
BDR            = "#3D3D5C"

FT = ("Helvetica", 12)
FTB = ("Helvetica", 12, "bold")
FTS = ("Helvetica", 10)
FTH = ("Georgia", 18, "bold")
FTL = ("Georgia", 30, "bold")

# ── REUSABLE WIDGETS ──────────────────────────────────────
def label(parent, text, font=FT, fg=TX, bg=None, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=bg or BG, **kw)

def button(parent, text, cmd, bg=ACC, fg=TX, **kw):
    return tk.Button(parent, text=text, command=cmd, font=FTB,
                     bg=bg, fg=fg, relief="flat", cursor="hand2", bd=0, **kw)

def entry(parent, var, show=""):
    e = tk.Entry(parent, textvariable=var, font=FT, bg=SURF,
                 fg=TX, insertbackground=ACC2, relief="flat", bd=0, show=show)
    return e

def combo(parent, var, values):
    cb = ttk.Combobox(parent, textvariable=var, values=values, state="readonly", font=FT, width=12)
    return cb

# ── MAIN APP ──────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Taskly"); self.geometry("960x660"); self.config(bg=BG)
        self.user = None
        setup()
        self._style_combobox()
        self.show("login")

    def _style_combobox(self):
        s = ttk.Style(); s.theme_use("clam")
        s.configure("TCombobox", fieldbackground=SURF, background=SURF,
                     foreground=TX, selectbackground=ACC, selectforeground=TX,
                     bordercolor=BDR, arrowcolor=ACC2)
        s.map("TCombobox", fieldbackground=[("readonly", SURF)], foreground=[("readonly", TX)])

    def show(self, page, user=None):
        if user: self.user = user
        for w in self.winfo_children(): w.destroy()
        pages = {"login": LoginPage, "dashboard": DashboardPage, "history": HistoryPage}
        pages[page](self).pack(fill="both", expand=True)

# ════════════════════════════════════════════════════════════
# PAGE 1 — LOGIN
# ════════════════════════════════════════════════════════════
class LoginPage(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=BG)
        self.app = app
        self._build()

    def _build(self):
        # Center everything
        box = tk.Frame(self, bg=BG)
        box.place(relx=0.5, rely=0.5, anchor="center")

        label(box, "✦", font=("Helvetica",28), fg=ACC2).pack()
        label(box, "Taskly", font=FTH, fg=TX).pack()
        label(box, "Your daily task companion", fg=TX3, font=FTS).pack(pady=(4,20))

        card = tk.Frame(box, bg=SURF)
        card.pack(ipadx=40, ipady=10)

        # Tabs
        tabs = tk.Frame(card, bg=SURF)
        tabs.pack(fill="x")
        self.mode = tk.StringVar(value="login")

        self.t1 = tk.Label(tabs, text="Sign In", font=FTB, bg=ACC, fg=TX,
                            pady=10, padx=30, cursor="hand2")
        self.t1.pack(side="left", expand=True, fill="x")
        self.t1.bind("<Button-1>", lambda e: self._tab("login"))

        self.t2 = tk.Label(tabs, text="Register", font=FTB, bg=SURF, fg=TX2,
                            pady=10, padx=30, cursor="hand2")
        self.t2.pack(side="left", expand=True, fill="x")
        self.t2.bind("<Button-1>", lambda e: self._tab("register"))

        # Form area
        self.form = tk.Frame(card, bg=SURF)
        self.form.pack(fill="x", padx=36, pady=20)
        self._draw_form()

    def _tab(self, mode):
        self.mode.set(mode)
        self.t1.config(bg=ACC if mode=="login" else SURF, fg=TX if mode=="login" else TX2)
        self.t2.config(bg=ACC if mode=="register" else SURF, fg=TX if mode=="register" else TX2)
        for w in self.form.winfo_children(): w.destroy()
        self._draw_form()

    def _field(self, parent, lbl, show=""):
        label(parent, lbl, font=FTS, fg=TX2, bg=SURF, anchor="w").pack(fill="x", pady=(10,3))
        v = tk.StringVar()
        e = entry(parent, v, show=show)
        e.pack(fill="x", ipady=9, ipadx=8)
        tk.Frame(parent, bg=ACC, height=2).pack(fill="x")
        return v, e

    def _draw_form(self):
        f = self.form
        mode = self.mode.get()
        self.u, ue = self._field(f, "USERNAME")
        self.p, pe = self._field(f, "PASSWORD", show="●")
        entries = [ue, pe]

        if mode == "register":
            self.p2, e2 = self._field(f, "CONFIRM PASSWORD", show="●")
            entries.append(e2)

        action = self._login if mode == "login" else self._register
        for e in entries: e.bind("<Return>", lambda ev: action())
        tk.Frame(f, bg=BG, height=6).pack()
        button(f, "Sign In  →" if mode=="login" else "Create Account  →",
               action).pack(fill="x", ipady=10, pady=(6,0))

    def _login(self):
        u, p = self.u.get().strip(), self.p.get()
        if not u or not p: return messagebox.showwarning("!", "Fill in all fields.")
        user = query("SELECT * FROM users WHERE username=? AND password=?", (u, p), fetch="one")
        if not user: return messagebox.showerror("!", "Wrong username or password.")
        self.app.show("dashboard", user)

    def _register(self):
        u, p, p2 = self.u.get().strip(), self.p.get(), self.p2.get()
        if not u or not p: return messagebox.showwarning("!", "Fill in all fields.")
        if len(p) < 4: return messagebox.showwarning("!", "Password too short (min 4 chars).")
        if p != p2: return messagebox.showerror("!", "Passwords don't match.")
        try:
            query("INSERT INTO users (username, password) VALUES (?,?)", (u, p))
        except: return messagebox.showerror("!", "Username already taken.")
        user = query("SELECT * FROM users WHERE username=?", (u,), fetch="one")
        self.app.show("dashboard", user)

# ════════════════════════════════════════════════════════════
# PAGE 2 — DASHBOARD
# ════════════════════════════════════════════════════════════
class DashboardPage(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=BG)
        self.app    = app
        self.user   = app.user
        self.filter = "All"
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *a: self._list())
        self._build()
        self._refresh()

    def _build(self):
        self.columnconfigure(1, weight=1); self.rowconfigure(0, weight=1)
        self._sidebar()
        self._main()

    # ── Sidebar ──────────────────────────────────────────
    def _sidebar(self):
        sb = tk.Frame(self, bg=SIDE, width=210)
        sb.grid(row=0, column=0, sticky="ns"); sb.grid_propagate(False)

        label(sb, "✦  Taskly", font=FTH, fg=TX, bg=SIDE).pack(anchor="w", padx=20, pady=(28,4))
        label(sb, "Task Manager", fg=TX3, bg=SIDE, font=FTS).pack(anchor="w", padx=20)
        tk.Frame(sb, bg=BDR, height=1).pack(fill="x", padx=16, pady=16)

        self._nav(sb, "◈  Today",   lambda: None,                     active=True)
        self._nav(sb, "◷  History", lambda: self.app.show("history"))

        bot = tk.Frame(sb, bg=SIDE); bot.pack(side="bottom", fill="x", padx=16, pady=20)
        tk.Frame(bot, bg=BDR, height=1).pack(fill="x", pady=(0,12))
        chip = tk.Frame(bot, bg="#0F3460"); chip.pack(fill="x", pady=(0,10))
        label(chip, f"  {self.user['username']}", font=FTB, fg=TX, bg="#0F3460", pady=6).pack(anchor="w")
        label(chip, "  Logged in", fg=TX3, bg="#0F3460", font=FTS, pady=2).pack(anchor="w")
        button(bot, "Sign Out", lambda: self.app.show("login"), bg=SURF, fg=TX2).pack(fill="x", ipady=7)

    def _nav(self, sb, text, cmd, active=False):
        bg = "#0F3460" if active else SIDE; fg = ACC2 if active else TX2
        f = tk.Frame(sb, bg=bg, cursor="hand2"); f.pack(fill="x", padx=10, pady=2)
        l = label(f, text, font=FTB, fg=fg, bg=bg, padx=10, pady=10, anchor="w")
        l.pack(fill="x")
        for w in [f, l]: w.bind("<Button-1>", lambda e, c=cmd: c())

    # ── Main area ─────────────────────────────────────────
    def _main(self):
        m = tk.Frame(self, bg=BG); m.grid(row=0, column=1, sticky="nsew")
        m.columnconfigure(0, weight=1); m.rowconfigure(4, weight=1)

        # Welcome
        top = tk.Frame(m, bg=BG); top.grid(row=0, column=0, sticky="ew", padx=32, pady=(28,6))
        self.wel = label(top, "", font=FTH, fg=TX, bg=BG, anchor="w"); self.wel.pack(anchor="w")
        label(top, fmt_date(TODAY), fg=TX3, font=FTS, bg=BG).pack(anchor="w", pady=(4,0))

        # Stats
        sf = tk.Frame(m, bg=BG); sf.grid(row=1, column=0, sticky="ew", padx=32, pady=(12,18))
        for i in range(3): sf.columnconfigure(i, weight=1)
        self.s_total  = self._stat(sf, "Total",  ACC, 0)
        self.s_active = self._stat(sf, "Active", YEL, 1)
        self.s_done   = self._stat(sf, "Done",   GRN, 2)

        # Add form
        self._add_form(m)

        # Filters
        self._filter_bar(m)

        # Todo list (scrollable)
        wrap = tk.Frame(m, bg=BG); wrap.grid(row=4, column=0, sticky="nsew", padx=32, pady=(0,16))
        wrap.columnconfigure(0, weight=1); wrap.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0)
        sb2 = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        self.lf = tk.Frame(self.canvas, bg=BG)
        self.lf.bind("<Configure>", lambda e: self.canvas.config(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0,0), window=self.lf, anchor="nw")
        self.canvas.config(yscrollcommand=sb2.set)
        self.canvas.grid(row=0, column=0, sticky="nsew"); sb2.grid(row=0, column=1, sticky="ns")
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(-1*(e.delta//120),"units"))

    def _stat(self, parent, lbl, color, col):
        c = tk.Frame(parent, bg=SURF); c.grid(row=0, column=col, sticky="ew", padx=(0,8) if col<2 else 0, ipady=12)
        tk.Frame(c, bg=color, height=3).pack(fill="x")
        n = label(c, "0", font=FTL, fg=color, bg=SURF); n.pack(pady=(6,2))
        label(c, lbl.upper(), fg=TX2, bg=SURF, font=FTS).pack(pady=(0,4))
        return n

    def _add_form(self, parent):
        card = tk.Frame(parent, bg=SURF); card.grid(row=2, column=0, sticky="ew", padx=32, pady=(0,12))
        tk.Frame(card, bg=ACC, height=3).pack(fill="x")
        label(card, "Add a task for today", font=FTB, fg=TX, bg=SURF, padx=16, pady=10, anchor="w").pack(fill="x")
        tk.Frame(card, bg=BDR, height=1).pack(fill="x")

        inner = tk.Frame(card, bg=SURF); inner.pack(fill="x", padx=16, pady=14)
        inner.columnconfigure(0, weight=1)

        # Text input
        self.entry_var = tk.StringVar()
        self.inp = entry(inner, self.entry_var)
        self.inp.insert(0, "What needs to be done?"); self.inp.config(fg=TX3)
        self.inp.grid(row=0, column=0, columnspan=3, sticky="ew", ipady=9, ipadx=8)
        tk.Frame(inner, bg=ACC, height=2).grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0,10))

        def fi(e):
            if self.inp.get() == "What needs to be done?":
                self.inp.delete(0,"end"); self.inp.config(fg=TX)
        def fo(e):
            if not self.inp.get().strip():
                self.inp.insert(0,"What needs to be done?"); self.inp.config(fg=TX3)
        self.inp.bind("<FocusIn>", fi); self.inp.bind("<FocusOut>", fo)
        self.inp.bind("<Return>", lambda e: self._add())

        # Dropdowns
        self.pri = tk.StringVar(value="Medium")
        self.cat = tk.StringVar(value="Personal")
        label(inner, "Priority", fg=TX2, bg=SURF, font=FTS).grid(row=2, column=0, sticky="w")
        label(inner, "Category", fg=TX2, bg=SURF, font=FTS).grid(row=2, column=1, sticky="w")
        combo(inner, self.pri, PRIS).grid(row=3, column=0, sticky="ew", padx=(0,8), pady=(4,0))
        combo(inner, self.cat, CATS).grid(row=3, column=1, sticky="ew", padx=(0,8), pady=(4,0))
        button(inner, "+ Add Task", self._add).grid(row=3, column=2, sticky="e", ipady=7, pady=(4,0))

    def _filter_bar(self, parent):
        bar = tk.Frame(parent, bg=BG); bar.grid(row=3, column=0, sticky="ew", padx=32, pady=(0,8))
        self.fbtns = {}
        for f in ["All","Active","Done"] + CATS:
            b = tk.Label(bar, text=f, font=("Helvetica",10,"bold"),
                         bg=ACC if f=="All" else SURF, fg=TX if f=="All" else TX2,
                         padx=9, pady=5, cursor="hand2")
            b.pack(side="left", padx=2)
            b.bind("<Button-1>", lambda e, v=f: self._setfilter(v))
            self.fbtns[f] = b
        label(bar, "Search:", fg=TX2, bg=BG, font=FTS).pack(side="right", padx=(0,6))
        entry(bar, self.search).pack(side="right", ipady=5, ipadx=6)

    def _setfilter(self, val):
        self.filter = val
        for k, b in self.fbtns.items():
            b.config(bg=ACC if k==val else SURF, fg=TX if k==val else TX2)
        self._list()

    # ── Data actions ──────────────────────────────────────
    def _refresh(self):
        self.wel.config(text=f"{greeting()}, {self.user['username']}! 👋")
        uid = self.user["id"]
        total  = query("SELECT COUNT(*) as n FROM todos WHERE user_id=? AND date=?", (uid,TODAY), fetch="one")["n"]
        done   = query("SELECT COUNT(*) as n FROM todos WHERE user_id=? AND date=? AND done=1", (uid,TODAY), fetch="one")["n"]
        self.s_total.config(text=str(total))
        self.s_active.config(text=str(total - done))
        self.s_done.config(text=str(done))
        self._list()

    def _add(self):
        text = self.inp.get().strip()
        if not text or text == "What needs to be done?":
            return messagebox.showwarning("!", "Please enter a task.")
        query("INSERT INTO todos (user_id,date,text,priority,category) VALUES (?,?,?,?,?)",
              (self.user["id"], TODAY, text, self.pri.get().lower(), self.cat.get()))
        self.inp.delete(0,"end"); self.inp.insert(0,"What needs to be done?"); self.inp.config(fg=TX3)
        self._refresh()

    def _list(self):
        for w in self.lf.winfo_children(): w.destroy()
        todos = query("SELECT * FROM todos WHERE user_id=? AND date=? ORDER BY id DESC",
                      (self.user["id"], TODAY), fetch="all") or []
        if self.filter == "Active": todos = [t for t in todos if not t["done"]]
        elif self.filter == "Done": todos = [t for t in todos if t["done"]]
        elif self.filter in CATS:   todos = [t for t in todos if t["category"]==self.filter]
        s = self.search.get().lower()
        if s: todos = [t for t in todos if s in t["text"].lower()]
        if not todos:
            label(self.lf, "No tasks here — add one above!", fg=TX3).pack(pady=30)
            return
        for t in todos: self._row(t)

    def _row(self, t):
        done = bool(t["done"])
        pri  = t["priority"]
        sc   = RED if pri=="high" else YEL if pri=="medium" else GRN
        bbg  = {"high":("#7F1D1D","#FCA5A5"), "medium":("#78350F","#FCD34D"), "low":("#064E3B","#6EE7B7")}.get(pri, (SURF,TX2))

        row = tk.Frame(self.lf, bg=SURF); row.pack(fill="x", pady=3)
        row.columnconfigure(2, weight=1)

        # Color strip
        tk.Frame(row, bg=sc, width=4).grid(row=0, column=0, rowspan=2, sticky="ns")

        # Checkbox
        cv = tk.Canvas(row, width=24, height=24, bg=SURF, highlightthickness=0)
        cv.grid(row=0, column=1, padx=(10,8), pady=10, rowspan=2)
        self._chk(cv, done)
        cv.bind("<Button-1>", lambda e, tid=t["id"]: (
            query("UPDATE todos SET done=1-done WHERE id=?", (tid,)), self._refresh()))

        # Text & meta
        fg   = TX3 if done else TX
        font = ("Helvetica",12,"overstrike") if done else FT
        label(row, t["text"][:52]+"…" if len(t["text"])>52 else t["text"],
              font=font, fg=fg, bg=SURF, anchor="w").grid(row=0, column=2, sticky="w", pady=(10,2))

        meta = tk.Frame(row, bg=SURF); meta.grid(row=1, column=2, sticky="w", pady=(0,10))
        tk.Label(meta, text=f" {pri.capitalize()} ", font=("Helvetica",9,"bold"),
                 bg=bbg[0], fg=bbg[1], padx=4, pady=2).pack(side="left")
        label(meta, f"  {t['category']}", fg=TX3, bg=SURF, font=FTS).pack(side="left")

        # Edit / Delete buttons
        bf = tk.Frame(row, bg=SURF); bf.grid(row=0, column=3, rowspan=2, padx=(0,12))
        button(bf, "✏", lambda tid=t["id"]: self._edit(tid), bg="#2D1B69", fg=ACC2, width=3).pack(side="left", padx=(0,4), ipady=4)
        button(bf, "✕", lambda tid=t["id"]: self._del(tid),  bg="#7F1D1D", fg=RED,  width=3).pack(side="left", ipady=4)

    def _chk(self, cv, checked):
        cv.delete("all")
        if checked:
            cv.create_oval(2,2,22,22, fill=GRN, outline=GRN)
            cv.create_line(6,12,10,16, fill="white", width=2.5)
            cv.create_line(10,16,18,8,  fill="white", width=2.5)
        else:
            cv.create_oval(2,2,22,22, fill="", outline=TX3, width=2)

    def _edit(self, tid):
        t = query("SELECT * FROM todos WHERE id=?", (tid,), fetch="one")
        if not t: return
        EditDialog(self, t, self._refresh)

    def _del(self, tid):
        if messagebox.askyesno("Delete", "Delete this task?"):
            query("DELETE FROM todos WHERE id=?", (tid,)); self._refresh()

# ════════════════════════════════════════════════════════════
# PAGE 3 — HISTORY
# ════════════════════════════════════════════════════════════
class HistoryPage(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=BG)
        self.app  = app
        self.user = app.user
        self.open = set()
        self._build()
        self._load()

    def _build(self):
        self.columnconfigure(1, weight=1); self.rowconfigure(0, weight=1)

        # Sidebar
        sb = tk.Frame(self, bg=SIDE, width=210)
        sb.grid(row=0, column=0, sticky="ns"); sb.grid_propagate(False)
        label(sb, "✦  Taskly", font=FTH, fg=TX, bg=SIDE).pack(anchor="w", padx=20, pady=(28,4))
        label(sb, "Task Manager", fg=TX3, bg=SIDE, font=FTS).pack(anchor="w", padx=20)
        tk.Frame(sb, bg=BDR, height=1).pack(fill="x", padx=16, pady=16)

        for text, cmd, active in [("◈  Today", lambda: self.app.show("dashboard"), False),
                                    ("◷  History", lambda: None, True)]:
            bg = "#0F3460" if active else SIDE; fg = ACC2 if active else TX2
            f  = tk.Frame(sb, bg=bg, cursor="hand2"); f.pack(fill="x", padx=10, pady=2)
            l  = label(f, text, font=FTB, fg=fg, bg=bg, padx=10, pady=10, anchor="w"); l.pack(fill="x")
            for w in [f, l]: w.bind("<Button-1>", lambda e, c=cmd: c())

        bot = tk.Frame(sb, bg=SIDE); bot.pack(side="bottom", fill="x", padx=16, pady=20)
        tk.Frame(bot, bg=BDR, height=1).pack(fill="x", pady=(0,12))
        chip = tk.Frame(bot, bg="#0F3460"); chip.pack(fill="x", pady=(0,10))
        label(chip, f"  {self.user['username']}", font=FTB, fg=TX, bg="#0F3460", pady=6).pack(anchor="w")
        button(bot, "Sign Out", lambda: self.app.show("login"), bg=SURF, fg=TX2).pack(fill="x", ipady=7)

        # Main
        m = tk.Frame(self, bg=BG); m.grid(row=0, column=1, sticky="nsew")
        m.columnconfigure(0, weight=1); m.rowconfigure(1, weight=1)

        top = tk.Frame(m, bg=BG); top.grid(row=0, column=0, sticky="ew", padx=32, pady=(28,16))
        label(top, "Task History", font=FTH, fg=TX).pack(anchor="w")
        self.sub = label(top, "", fg=TX3, font=FTS); self.sub.pack(anchor="w", pady=(4,0))

        wrap = tk.Frame(m, bg=BG); wrap.grid(row=1, column=0, sticky="nsew", padx=32, pady=(0,20))
        wrap.columnconfigure(0, weight=1); wrap.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0)
        sb2 = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        self.sf = tk.Frame(self.canvas, bg=BG)
        self.sf.bind("<Configure>", lambda e: self.canvas.config(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0,0), window=self.sf, anchor="nw")
        self.canvas.config(yscrollcommand=sb2.set)
        self.canvas.grid(row=0, column=0, sticky="nsew"); sb2.grid(row=0, column=1, sticky="ns")

    def _load(self):
        for w in self.sf.winfo_children(): w.destroy()
        dates = query("SELECT DISTINCT date FROM todos WHERE user_id=? AND date!=? ORDER BY date DESC",
                      (self.user["id"], TODAY), fetch="all") or []
        dates = [d["date"] for d in dates]
        self.sub.config(text=f"{len(dates)} day{'s' if len(dates)!=1 else ''} of records")
        if not dates:
            label(self.sf, "No history yet. Complete tasks today!", fg=TX3).pack(pady=40)
            return
        for d in dates: self._block(d)

    def _block(self, d):
        todos = query("SELECT * FROM todos WHERE user_id=? AND date=? ORDER BY id DESC",
                      (self.user["id"], d), fetch="all") or []
        done = sum(1 for t in todos if t["done"])
        pct  = int(done/len(todos)*100) if todos else 0

        block = tk.Frame(self.sf, bg=SURF); block.pack(fill="x", pady=4)
        hdr = tk.Frame(block, bg="#313147", cursor="hand2"); hdr.pack(fill="x")
        lf2 = tk.Frame(hdr, bg="#313147"); lf2.pack(side="left", fill="x", expand=True, padx=16, pady=12)
        label(lf2, fmt_date(d), font=("Georgia",13,"bold"), fg=TX, bg="#313147").pack(anchor="w")
        label(lf2, f"{done}/{len(todos)} done  ·  {pct}%", fg=TX3, bg="#313147", font=FTS).pack(anchor="w", pady=(3,0))
        chev = label(hdr, "▾", fg=TX3, bg="#313147"); chev.pack(side="right", padx=16)

        # Progress bar
        pb = tk.Frame(block, bg=BDR, height=3); pb.pack(fill="x")
        if pct: tk.Frame(pb, bg=GRN, height=3).place(relwidth=pct/100, relheight=1)

        body = tk.Frame(block, bg=SURF)
        is_open = [d in self.open]
        if is_open[0]: body.pack(fill="x")

        def toggle(e=None):
            if is_open[0]:
                body.pack_forget(); chev.config(text="▾")
                is_open[0]=False; self.open.discard(d)
            else:
                body.pack(fill="x"); chev.config(text="▴")
                is_open[0]=True; self.open.add(d)

        for w in [hdr, lf2, chev] + lf2.winfo_children(): w.bind("<Button-1>", toggle)

        for t in todos: self._hrow(body, t, d)

    def _hrow(self, parent, t, d):
        done = bool(t["done"]); pri = t["priority"]
        sc = RED if pri=="high" else YEL if pri=="medium" else GRN
        bbg = {"high":("#7F1D1D","#FCA5A5"),"medium":("#78350F","#FCD34D"),"low":("#064E3B","#6EE7B7")}.get(pri,(SURF,TX2))

        row = tk.Frame(parent, bg=SURF); row.pack(fill="x"); row.columnconfigure(1, weight=1)
        tk.Frame(row, bg=sc, width=4).grid(row=0, column=0, rowspan=2, sticky="ns")
        fg = TX3 if done else TX
        font = ("Helvetica",12,"overstrike") if done else FT
        label(row, t["text"][:52]+"…" if len(t["text"])>52 else t["text"],
              font=font, fg=fg, bg=SURF, anchor="w").grid(row=0, column=1, sticky="w", padx=(12,0), pady=(10,2))

        meta = tk.Frame(row, bg=SURF); meta.grid(row=1, column=1, sticky="w", padx=(12,0), pady=(0,10))
        tk.Label(meta, text=f" {pri.capitalize()} ", font=("Helvetica",9,"bold"),
                 bg=bbg[0], fg=bbg[1], padx=4, pady=2).pack(side="left")
        label(meta, f"  {t['category']}", fg=TX3, bg=SURF, font=FTS).pack(side="left")

        bf = tk.Frame(row, bg=SURF); bf.grid(row=0, column=2, rowspan=2, padx=(0,12))
        button(bf, "✏", lambda tid=t["id"], ds=d: self._edit(tid,ds), bg="#2D1B69", fg=ACC2, width=3).pack(side="left", padx=(0,4), ipady=4)
        button(bf, "✕", lambda tid=t["id"]: self._del(tid), bg="#7F1D1D", fg=RED, width=3).pack(side="left", ipady=4)
        tk.Frame(parent, bg=BDR, height=1).pack(fill="x")

    def _edit(self, tid, d):
        t = query("SELECT * FROM todos WHERE id=?", (tid,), fetch="one")
        if t: EditDialog(self, t, self._load)

    def _del(self, tid):
        if messagebox.askyesno("Delete", "Delete this task?"):
            query("DELETE FROM todos WHERE id=?", (tid,)); self._load()

# ════════════════════════════════════════════════════════════
# EDIT DIALOG
# ════════════════════════════════════════════════════════════
class EditDialog(tk.Toplevel):
    def __init__(self, parent, todo, on_save):
        super().__init__(parent)
        self.todo = todo; self.on_save = on_save
        self.title("Edit Task"); self.resizable(False, False)
        self.config(bg=SURF); self.grab_set(); self.focus_force()
        self._build()
        self.update_idletasks()
        w,h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{(self.winfo_screenwidth()-w)//2}+{(self.winfo_screenheight()-h)//2}")

    def _build(self):
        tk.Frame(self, bg=ACC, height=3).pack(fill="x")
        label(self, "Edit Task", font=FTB, fg=TX, bg=SURF, padx=20, pady=12, anchor="w").pack(fill="x")
        tk.Frame(self, bg=BDR, height=1).pack(fill="x")

        f = tk.Frame(self, bg=SURF); f.pack(fill="x", padx=24, pady=20)

        label(f, "TASK", fg=TX2, bg=SURF, font=FTS, anchor="w").pack(fill="x", pady=(0,4))
        self.tv = tk.StringVar(value=self.todo["text"])
        e = entry(f, self.tv); e.pack(fill="x", ipady=9, ipadx=8)
        tk.Frame(f, bg=ACC, height=2).pack(fill="x", pady=(0,14))
        e.bind("<Return>", lambda ev: self._save())

        row = tk.Frame(f, bg=SURF); row.pack(fill="x")
        left = tk.Frame(row, bg=SURF); left.pack(side="left", expand=True, fill="x", padx=(0,10))
        label(left, "PRIORITY", fg=TX2, bg=SURF, font=FTS).pack(anchor="w", pady=(0,4))
        self.pv = tk.StringVar(value=self.todo["priority"].capitalize())
        combo(left, self.pv, PRIS).pack(fill="x")

        right = tk.Frame(row, bg=SURF); right.pack(side="left", expand=True, fill="x")
        label(right, "CATEGORY", fg=TX2, bg=SURF, font=FTS).pack(anchor="w", pady=(0,4))
        self.cv = tk.StringVar(value=self.todo["category"])
        combo(right, self.cv, CATS).pack(fill="x")

        tk.Frame(self, bg=BDR, height=1).pack(fill="x", padx=24, pady=(8,0))
        br = tk.Frame(self, bg=SURF); br.pack(fill="x", padx=24, pady=16)
        button(br, "Cancel",       self.destroy,  bg="#313147", fg=TX2).pack(side="right", padx=(8,0), ipady=8, ipadx=14)
        button(br, "Save Changes", self._save,    bg=ACC,       fg=TX ).pack(side="right", ipady=8, ipadx=14)

    def _save(self):
        text = self.tv.get().strip()
        if not text: return messagebox.showwarning("!", "Task cannot be empty.", parent=self)
        query("UPDATE todos SET text=?, priority=?, category=? WHERE id=?",
              (text, self.pv.get().lower(), self.cv.get(), self.todo["id"]))
        self.on_save(); self.destroy()

# ── RUN ───────────────────────────────────────────────────
if __name__ == "__main__":
    App().mainloop()