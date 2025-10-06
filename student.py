# myschool_portal_final_v2.py
"""
MySchool Portal - Final v2
- Integrated Teacher Management (Add / Update / Delete / Search / Interactive table) inside Admin
- Roles: admin / teacher / student
- Persistence: CSV files (users.csv, students.csv, grades.csv, assignments.csv)
- Run: python myschool_portal_final_v2.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv, os, datetime, tkinter.font as tkfont

# -----------------------------
# Files & constants
# -----------------------------
USERS_FILE    = "users.csv"
STUDENTS_FILE = "students.csv"
GRADES_FILE   = "grades.csv"
ASSIGN_FILE   = "assignments.csv"

PRIMARY = "#175B9C"
ACCENT  = "#2A9DF4"
BG      = "#f4f7fb"
CARD_BG = "#ffffff"
TEXT    = "#1f2937"

SUBJECTS = [
    "Intro to Web Design (LAB)",
    "Intro to Web Design (LEC)",
    "Intro to Graphics and Design (LAB)",
    "Intro to Graphics and Design (LEC)",
    "Computer Programming 1 (LAB)",
    "Computer Programming 1 (LEC)",
    "Computer Programming 2 (LAB)",
    "Computer Programming 2 (LEC)",
    "Object Oriented Programming (LAB)",
    "Object Oriented Programming (LEC)",
    "Data Communications and Networking (LAB)",
    "Data Communications and Networking (LEC)",
]

# -----------------------------
# CSV helpers
# -----------------------------
def ensure_files_exist():
    if not os.path.isfile(USERS_FILE):
        with open(USERS_FILE, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["school_id","password","role","fullname"])
            w.writerow(["admin001","admin123","admin","MySchool Admin"])
            w.writerow(["teacher01","teach123","teacher","Prof. Santos"])
            w.writerow(["2025001","stud123","student","Sample Student"])
    if not os.path.isfile(STUDENTS_FILE):
        with open(STUDENTS_FILE, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["school_id","fullname","age","course","year","contact"])
            w.writerow(["2025001","Sample Student","18","BSIT 1A","1","09171234567"])
            w.writerow(["2025002","Maria Santos","18","BSIT 1A","1","09171112222"])
            w.writerow(["2025003","Juan Dela Cruz","19","BSIT 1B","1","09172333444"])
    if not os.path.isfile(GRADES_FILE):
        with open(GRADES_FILE, "w", newline="", encoding="utf-8") as f:
            fieldnames = ["school_id"] + SUBJECTS
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            # create empty grade rows
            for sid in ["2025001","2025002","2025003"]:
                row = {"school_id": sid}
                row.update({s: "" for s in SUBJECTS})
                writer.writerow(row)
    if not os.path.isfile(ASSIGN_FILE):
        with open(ASSIGN_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id","title","filename","uploader","assigned_to_course","uploaded_at"])

def read_csv_dicts(path):
    rows = []
    if not os.path.isfile(path):
        return rows
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows

def write_csv_dicts(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)

def read_users(): return read_csv_dicts(USERS_FILE)
def write_users(rows): write_csv_dicts(USERS_FILE, ["school_id","password","role","fullname"], rows)

def read_students(): return read_csv_dicts(STUDENTS_FILE)
def write_students(rows): write_csv_dicts(STUDENTS_FILE, ["school_id","fullname","age","course","year","contact"], rows)

def read_grades(): return read_csv_dicts(GRADES_FILE)
def write_grades(rows): write_csv_dicts(GRADES_FILE, ["school_id"] + SUBJECTS, rows)

def read_assignments():
    if not os.path.isfile(ASSIGN_FILE):
        return []
    with open(ASSIGN_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [r for r in reader]

def write_assignments(rows):
    fieldnames = ["id","title","filename","uploader","assigned_to_course","uploaded_at"]
    write_csv_dicts(ASSIGN_FILE, fieldnames, rows)

def ensure_grade_row_for_student(sid):
    grades = read_grades()
    if any(g.get("school_id")==sid for g in grades):
        return
    new = {"school_id": sid}
    new.update({s: "" for s in SUBJECTS})
    grades.append(new)
    write_grades(grades)

def now_str():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# -----------------------------
# Main App
# -----------------------------
class MySchoolPortal:
    def __init__(self, root):
        self.root = root
        self.root.title("MySchool Portal")
        self.root.geometry("1220x760")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        ensure_files_exist()

        # fonts
        self.title_font = tkfont.Font(family="Segoe UI", size=16, weight="bold")
        self.h2_font = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        self.base_font = tkfont.Font(family="Segoe UI", size=10)

        self.current_user = None

        # UI elements references for reuse
        self.teacher_table = None
        self.teacher_search_e = None
        self.teacher_entries = {}  # holds add/update/delete fields

        # start
        self.show_splash()

    def show_splash(self):
        splash = tk.Toplevel(self.root)
        splash.overrideredirect(True)
        w, h = 540, 280
        x = self.root.winfo_screenwidth()//2 - w//2
        y = self.root.winfo_screenheight()//2 - h//2
        splash.geometry(f"{w}x{h}+{x}+{y}")
        splash.configure(bg=CARD_BG)
        tk.Label(splash, text="MySchool Portal", font=("Segoe UI", 20, "bold"), bg=CARD_BG, fg=PRIMARY).pack(pady=(30,4))
        tk.Label(splash, text="Preparing the app...", bg=CARD_BG, fg="#666").pack(pady=(10,6))
        p = ttk.Progressbar(splash, mode="indeterminate", length=380)
        p.pack(pady=(12,12))
        p.start(10)
        self.root.after(900, lambda: (p.stop(), splash.destroy(), self.build_login_screen()))

    # -----------------------
    # Login
    # -----------------------
    def build_login_screen(self):
        for w in self.root.winfo_children(): w.destroy()

        header = tk.Frame(self.root, bg=PRIMARY, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="MySchool Portal", bg=PRIMARY, fg="white", font=self.title_font).pack(side="left", padx=18)
        tk.Label(header, text="Sign in", bg=PRIMARY, fg="white", font=self.base_font).pack(side="left", padx=6)

        card = tk.Frame(self.root, bg=CARD_BG)
        card.place(relx=0.5, rely=0.5, anchor="center", width=720, height=420)

        tk.Label(card, text="Welcome — Login", bg=CARD_BG, font=self.h2_font).place(x=28, y=20)
        tk.Label(card, text="School ID:", bg=CARD_BG).place(x=28, y=90)
        self.login_id = tk.Entry(card, font=self.base_font)
        self.login_id.place(x=170, y=88, width=480)
        tk.Label(card, text="Password:", bg=CARD_BG).place(x=28, y=140)
        self.login_pw = tk.Entry(card, font=self.base_font, show="*")
        self.login_pw.place(x=170, y=138, width=480)

        btn_login = tk.Button(card, text="Sign In", bg=PRIMARY, fg="white", relief="flat", command=self.attempt_login)
        btn_login.place(x=170, y=200, width=160, height=36)
        tk.Button(card, text="Exit", command=self.root.quit).place(x=360, y=200, width=160, height=36)
        tk.Label(card, text="Default: admin001/admin123  teacher01/teach123  student:2025001/stud123",
                 bg=CARD_BG, fg="#666", font=("Segoe UI",9)).place(x=28, y=260)

        btn_login.bind("<Enter>", lambda e: btn_login.config(bg=ACCENT))
        btn_login.bind("<Leave>", lambda e: btn_login.config(bg=PRIMARY))

    def attempt_login(self):
        sid = self.login_id.get().strip()
        pw = self.login_pw.get().strip()
        if not sid or not pw:
            messagebox.showwarning("Missing", "Please enter School ID and password.")
            return
        users = read_users()
        for u in users:
            if u.get("school_id")==sid and u.get("password")==pw:
                self.current_user = u
                ensure_grade_row_for_student(sid)
                messagebox.showinfo("Welcome", f"Welcome, {u.get('fullname')}")
                self.build_main_ui()
                return
        messagebox.showerror("Login failed", "Invalid credentials.")

    # -----------------------
    # Main UI (sidebar)
    # -----------------------
    def build_main_ui(self):
        for w in self.root.winfo_children(): w.destroy()

        top = tk.Frame(self.root, bg=PRIMARY, height=64)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="MySchool Portal", bg=PRIMARY, fg="white", font=self.title_font).pack(side="left", padx=18)
        tk.Label(top, text=f"{self.current_user.get('fullname','')}", bg=PRIMARY, fg="white", font=self.base_font).pack(side="left", padx=10)

        right = tk.Frame(top, bg=PRIMARY)
        right.pack(side="right", padx=12)
        tk.Label(right, text=self.current_user.get('role').title(), bg=PRIMARY, fg="white").pack(side="left", padx=(0,12))
        btn_logout = tk.Button(right, text="Logout", bg="#f4f7fb", relief="flat", command=self.logout)
        btn_logout.pack(side="left")
        btn_logout.bind("<Enter>", lambda e: btn_logout.config(bg="#e8f1fb"))
        btn_logout.bind("<Leave>", lambda e: btn_logout.config(bg="#f4f7fb"))

        container = tk.Frame(self.root, bg=BG)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        sidebar = tk.Frame(container, bg=CARD_BG, width=260)
        sidebar.pack(side="left", fill="y", padx=(0,12))
        sidebar.pack_propagate(False)

        self.content = tk.Frame(container, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

        def make_btn(parent, text, cmd):
            b = tk.Button(parent, text=text, anchor="w", command=cmd, bg="#f8fbff", relief="flat", padx=10)
            b.pack(fill="x", pady=8, padx=12)
            b.bind("<Enter>", lambda e: b.config(bg="#eef7ff"))
            b.bind("<Leave>", lambda e: b.config(bg="#f8fbff"))
            return b

        role = self.current_user.get("role")
        if role == "admin":
            make_btn(sidebar, "Student Management", self.page_admin_students)
            make_btn(sidebar, "Teacher Management", self.page_admin_teachers)  # NEW integrated tab
            make_btn(sidebar, "Grades (Admin)", self.page_grades_admin)
            make_btn(sidebar, "Announcements", self.page_announcements)
            make_btn(sidebar, "Contact", self.page_contact)
        elif role == "teacher":
            make_btn(sidebar, "My Classes (Students)", self.page_teacher_students)
            make_btn(sidebar, "Upload Assignments", self.page_teacher_uploads)
            make_btn(sidebar, "Encode Grades", self.page_grades_teacher)
            make_btn(sidebar, "Announcements", self.page_announcements)
            make_btn(sidebar, "Contact", self.page_contact)
        else:
            make_btn(sidebar, "My Info", self.page_myinfo)
            make_btn(sidebar, "My Grades", self.page_grades_student)
            make_btn(sidebar, "Library", self.page_library)
            make_btn(sidebar, "Announcements", self.page_announcements)
            make_btn(sidebar, "Contact", self.page_contact)

        self.status_var = tk.StringVar(value=f"Ready • {now_str()}")
        tk.Label(self.content, textvariable=self.status_var, bg=BG, fg="#666", anchor="w").pack(side="bottom", fill="x", padx=8, pady=(0,6))

        # default
        if role == "admin":
            self.page_admin_students()
        elif role == "teacher":
            self.page_teacher_students()
        else:
            self.page_myinfo()

    def logout(self):
        if messagebox.askyesno("Logout", "Logout and return to login?"):
            self.current_user = None
            self.build_login_screen()

    # -----------------------------
    # ADMIN: Student management
    # -----------------------------
    def page_admin_students(self):
        if self.current_user.get("role") != "admin":
            messagebox.showwarning("Access denied", "Admin only.")
            return
        self.clear_content()
        tk.Label(self.content, text="Student Management (Admin)", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))

        wrapper = tk.Frame(self.content, bg=BG); wrapper.pack(fill="both", expand=True)
        left = tk.Frame(wrapper, bg=CARD_BG, width=380); left.pack(side="left", fill="y", padx=(0,12)); left.pack_propagate(False)
        right = tk.Frame(wrapper, bg=BG); right.pack(side="left", fill="both", expand=True)

        # form
        tk.Label(left, text="Add / Update Student", bg=CARD_BG).pack(anchor="w", padx=10, pady=(8,6))
        form = tk.Frame(left, bg=CARD_BG); form.pack(fill="x", padx=10, pady=(0,8))
        labels = ["School ID","Full name","Age","Course (section)","Year","Contact","Password"]
        self.admin_entries = {}
        for i, lab in enumerate(labels):
            tk.Label(form, text=lab+":", bg=CARD_BG).grid(row=i, column=0, sticky="e", pady=4, padx=(0,8))
            e = tk.Entry(form); e.grid(row=i, column=1, sticky="we", pady=4)
            key = lab.split()[0].lower()
            self.admin_entries[key] = e
        form.grid_columnconfigure(1, weight=1)

        btns = tk.Frame(left, bg=CARD_BG); btns.pack(pady=8)
        tk.Button(btns, text="Add", bg=PRIMARY, fg="white", command=self.admin_add_student).pack(side="left", padx=6)
        tk.Button(btns, text="Update", command=self.admin_update_student).pack(side="left", padx=6)
        tk.Button(btns, text="Delete", command=self.admin_delete_student).pack(side="left", padx=6)
        tk.Button(btns, text="Clear", command=lambda: [e.delete(0,'end') for e in self.admin_entries.values()]).pack(side="left", padx=6)

        # search
        searchf = tk.Frame(left, bg=CARD_BG); searchf.pack(fill="x", padx=10, pady=(8,6))
        tk.Label(searchf, text="Search (id/name):", bg=CARD_BG).pack(anchor="w")
        self.admin_search_e = tk.Entry(searchf); self.admin_search_e.pack(fill="x", pady=(4,6))
        tk.Button(searchf, text="Search", command=self.admin_search).pack(side="left", padx=6)
        tk.Button(searchf, text="Reset", command=self.admin_reset).pack(side="left", padx=6)

        # tree
        cols = ("school_id","fullname","age","course","year","contact")
        treef = tk.Frame(right, bg=BG); treef.pack(fill="both", expand=True)
        self.admin_tree = ttk.Treeview(treef, columns=cols, show="headings")
        for c in cols:
            self.admin_tree.heading(c, text=c.replace("_"," ").title(), anchor="center")
            self.admin_tree.column(c, anchor="center", stretch=True, width=120)
        vsb = ttk.Scrollbar(treef, orient="vertical", command=self.admin_tree.yview)
        self.admin_tree.configure(yscroll=vsb.set)
        self.admin_tree.pack(fill="both", expand=True, side="left")
        vsb.pack(side="right", fill="y")

        self.admin_tree.bind("<<TreeviewSelect>>", self.admin_on_select)
        self.admin_tree.bind("<Double-1>", lambda e: self._profile_popup(e, self.admin_tree))
        self.populate_admin_tree()
        treef.bind("<Configure>", lambda e: self._resize_columns(e, self.admin_tree))

    def populate_admin_tree(self, rows=None):
        if not getattr(self, "admin_tree", None): return
        for r in self.admin_tree.get_children(): self.admin_tree.delete(r)
        if rows is None: rows = read_students()
        for s in rows:
            self.admin_tree.insert("", "end", values=(s["school_id"], s["fullname"], s["age"], s["course"], s["year"], s["contact"]))

    def admin_on_select(self, event):
        sel = self.admin_tree.selection()
        if not sel: return
        vals = self.admin_tree.item(sel[0])["values"]
        keys = ["school_id","fullname","age","course","year","contact"]
        for k,v in zip(keys, vals):
            entry = self.admin_entries.get(k.split('_')[0])
            if entry:
                entry.delete(0,'end'); entry.insert(0, v)
        self.admin_entries.get("password").delete(0,'end')

    def admin_add_student(self):
        sid = self.admin_entries["school_id"].get().strip()
        name = self.admin_entries["fullname"].get().strip()
        pw = self.admin_entries["password"].get().strip()
        if not (sid and name and pw):
            messagebox.showwarning("Missing", "Please enter School ID, Full name and Password.")
            return
        students = read_students()
        if any(s["school_id"]==sid for s in students):
            messagebox.showerror("Exists", "Student already exists.")
            return
        students.append({
            "school_id": sid,
            "fullname": name,
            "age": self.admin_entries["age"].get().strip(),
            "course": self.admin_entries["course"].get().strip(),
            "year": self.admin_entries["year"].get().strip(),
            "contact": self.admin_entries["contact"].get().strip()
        })
        write_students(students)
        users = read_users()
        if any(u["school_id"]==sid for u in users):
            messagebox.showerror("Exists", "User account already exists.")
            return
        users.append({"school_id": sid, "password": pw, "role":"student", "fullname": name})
        write_users(users)
        ensure_grade_row_for_student(sid)
        messagebox.showinfo("Added", f"{name} added.")
        self.populate_admin_tree()
        self.status_var.set(f"Added {sid} • {now_str()}")
        for e in self.admin_entries.values(): e.delete(0,'end')

    def admin_update_student(self):
        sid = self.admin_entries["school_id"].get().strip()
        if not sid:
            messagebox.showwarning("Missing", "Enter/select School ID.")
            return
        students = read_students()
        found = False
        for s in students:
            if s["school_id"]==sid:
                s["fullname"] = self.admin_entries["fullname"].get().strip()
                s["age"] = self.admin_entries["age"].get().strip()
                s["course"] = self.admin_entries["course"].get().strip()
                s["year"] = self.admin_entries["year"].get().strip()
                s["contact"] = self.admin_entries["contact"].get().strip()
                found = True; break
        if not found:
            messagebox.showerror("Not found", "Student not found.")
            return
        write_students(students)
        pw = self.admin_entries["password"].get().strip()
        if pw:
            users = read_users()
            for u in users:
                if u["school_id"]==sid: u["password"] = pw
            write_users(users)
        messagebox.showinfo("Updated", "Student updated.")
        self.populate_admin_tree()
        self.status_var.set(f"Updated {sid} • {now_str()}")

    def admin_delete_student(self):
        sid = self.admin_entries["school_id"].get().strip()
        if not sid:
            messagebox.showwarning("Missing", "Enter/select School ID.")
            return
        if not messagebox.askyesno("Confirm", f"Delete student {sid}? This cannot be undone."):
            return
        students = [s for s in read_students() if s["school_id"]!=sid]
        write_students(students)
        users = [u for u in read_users() if u["school_id"]!=sid]
        write_users(users)
        grades = [g for g in read_grades() if g["school_id"]!=sid]
        write_grades(grades)
        messagebox.showinfo("Deleted", f"Student {sid} deleted.")
        self.populate_admin_tree()
        for e in self.admin_entries.values(): e.delete(0,'end')
        self.status_var.set(f"Deleted {sid} • {now_str()}")

    def admin_search(self):
        q = self.admin_search_e.get().strip().lower()
        if not q:
            self.populate_admin_tree()
            return
        students = read_students()
        res = [s for s in students if q in s["school_id"].lower() or q in s["fullname"].lower()]
        self.populate_admin_tree(res)

    def admin_reset(self):
        self.admin_search_e.delete(0,'end')
        self.populate_admin_tree()

    # -----------------------------
    # ADMIN: Teacher Management (new tab integrated)
    # -----------------------------
    def page_admin_teachers(self):
        if self.current_user.get("role") != "admin":
            messagebox.showwarning("Access denied", "Admin only.")
            return
        self.clear_content()
        tk.Label(self.content, text="Teacher Management (Admin)", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))

        wrapper = tk.Frame(self.content, bg=BG); wrapper.pack(fill="both", expand=True)
        top = tk.Frame(wrapper, bg=CARD_BG, height=220); top.pack(fill="x", padx=0, pady=(0,12)); top.pack_propagate(False)
        bottom = tk.Frame(wrapper, bg=BG); bottom.pack(fill="both", expand=True)

        # top: left form (Add / Update), right delete/search
        left = tk.Frame(top, bg=CARD_BG, width=520); left.pack(side="left", fill="both", padx=(12,8), pady=12); left.pack_propagate(False)
        right = tk.Frame(top, bg=CARD_BG, width=360); right.pack(side="left", fill="both", padx=(8,12), pady=12); right.pack_propagate(False)

        # Left form - Add & Update
        tk.Label(left, text="Add / Update Teacher", bg=CARD_BG).pack(anchor="w", padx=8, pady=(6,6))
        form = tk.Frame(left, bg=CARD_BG); form.pack(fill="x", padx=8)
        labels = [("teacher_id","Teacher ID"), ("fullname","Full name"), ("password","Password")]
        self.teacher_entries = {}
        for i, (key, label) in enumerate(labels):
            tk.Label(form, text=label+":", bg=CARD_BG).grid(row=i, column=0, sticky="e", pady=6, padx=(0,8))
            e = tk.Entry(form)
            e.grid(row=i, column=1, sticky="we", pady=6)
            self.teacher_entries[key] = e
        form.grid_columnconfigure(1, weight=1)

        btn_frame = tk.Frame(left, bg=CARD_BG); btn_frame.pack(pady=8, padx=8, anchor="w")
        tk.Button(btn_frame, text="Add Teacher", bg=PRIMARY, fg="white", command=self.teacher_add).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Save Changes", command=self.teacher_update).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Clear", command=self.teacher_clear_form).pack(side="left", padx=6)

        # Right: Delete & Search
        tk.Label(right, text="Delete / Search", bg=CARD_BG).pack(anchor="w", padx=8, pady=(6,6))
        tk.Label(right, text="Teacher ID (for Delete/Search):", bg=CARD_BG).pack(anchor="w", padx=8)
        self.teacher_id_for_action = tk.Entry(right); self.teacher_id_for_action.pack(fill="x", padx=8, pady=(6,8))
        tk.Button(right, text="Load (Search)", command=self.teacher_load_by_id).pack(padx=8, pady=(0,6), anchor="w")
        tk.Button(right, text="Delete Teacher", bg="#e04b4b", fg="white", command=self.teacher_delete).pack(padx=8, pady=(6,6), anchor="w")

        # bottom: teacher table + search
        tk.Label(bottom, text="Teachers List", bg=BG).pack(anchor="w", padx=12)
        searchf = tk.Frame(bottom, bg=BG); searchf.pack(fill="x", padx=12, pady=(6,4))
        tk.Label(searchf, text="Search (id/name):", bg=BG).pack(side="left")
        self.teacher_search_e = tk.Entry(searchf); self.teacher_search_e.pack(side="left", padx=8, fill="x", expand=True)
        tk.Button(searchf, text="Search", command=self.teacher_search).pack(side="left", padx=6)
        tk.Button(searchf, text="Reset", command=self.teacher_refresh_table).pack(side="left", padx=6)

        treef = tk.Frame(bottom, bg=BG); treef.pack(fill="both", expand=True, padx=12, pady=(0,12))
        cols = ("school_id","fullname","role")
        self.teacher_table = ttk.Treeview(treef, columns=cols, show="headings")
        for c in cols:
            self.teacher_table.heading(c, text=c.replace("_"," ").title(), anchor="center")
            self.teacher_table.column(c, anchor="center", stretch=True, width=140)
        vsb = ttk.Scrollbar(treef, orient="vertical", command=self.teacher_table.yview)
        self.teacher_table.configure(yscroll=vsb.set)
        self.teacher_table.pack(fill="both", expand=True, side="left")
        vsb.pack(side="right", fill="y")

        # interactive: clicking row loads record into update form
        self.teacher_table.bind("<<TreeviewSelect>>", self.on_teacher_row_select)

        # populate table
        self.teacher_refresh_table()
        treef.bind("<Configure>", lambda e: self._resize_columns(e, self.teacher_table))

    def teacher_refresh_table(self):
        if not getattr(self, "teacher_table", None): return
        for r in self.teacher_table.get_children(): self.teacher_table.delete(r)
        users = read_users()
        teachers = [u for u in users if u.get("role")=="teacher"]
        for t in teachers:
            self.teacher_table.insert("", "end", values=(t["school_id"], t["fullname"], t["role"]))

    def teacher_add(self):
        tid = self.teacher_entries["teacher_id"].get().strip()
        name = self.teacher_entries["fullname"].get().strip()
        pw = self.teacher_entries["password"].get().strip()
        if not (tid and name and pw):
            messagebox.showwarning("Missing", "Please enter Teacher ID, Full name and Password.")
            return
        users = read_users()
        if any(u["school_id"]==tid for u in users):
            messagebox.showerror("Exists", "User with that ID already exists.")
            return
        users.append({"school_id": tid, "password": pw, "role":"teacher", "fullname": name})
        write_users(users)
        messagebox.showinfo("Added", f"Teacher {name} added.")
        self.teacher_clear_form()
        self.teacher_refresh_table()
        self.status_var.set(f"Teacher {tid} added • {now_str()}")

    def teacher_update(self):
        tid = self.teacher_entries["teacher_id"].get().strip()
        if not tid:
            messagebox.showwarning("Missing", "Enter Teacher ID to update.")
            return
        users = read_users()
        found = False
        for u in users:
            if u.get("school_id")==tid and u.get("role")=="teacher":
                u["fullname"] = self.teacher_entries["fullname"].get().strip()
                pw = self.teacher_entries["password"].get().strip()
                if pw:
                    u["password"] = pw
                found = True
                break
        if not found:
            messagebox.showerror("Not found", "Teacher not found.")
            return
        write_users(users)
        messagebox.showinfo("Updated", f"Teacher {tid} updated.")
        self.teacher_refresh_table()
        self.status_var.set(f"Teacher {tid} updated • {now_str()}")

    def teacher_delete(self):
        tid = self.teacher_id_for_action.get().strip() or self.teacher_entries["teacher_id"].get().strip()
        if not tid:
            messagebox.showwarning("Missing", "Enter Teacher ID to delete.")
            return
        if not messagebox.askyesno("Confirm", f"Delete teacher {tid}? This cannot be undone."):
            return
        users = [u for u in read_users() if not (u.get("school_id")==tid and u.get("role")=="teacher")]
        write_users(users)
        messagebox.showinfo("Deleted", f"Teacher {tid} deleted.")
        self.teacher_clear_form()
        self.teacher_refresh_table()
        self.status_var.set(f"Teacher {tid} deleted • {now_str()}")

    def teacher_load_by_id(self):
        tid = self.teacher_id_for_action.get().strip()
        if not tid:
            messagebox.showwarning("Missing", "Enter Teacher ID to load.")
            return
        users = read_users()
        t = next((u for u in users if u.get("school_id")==tid and u.get("role")=="teacher"), None)
        if not t:
            messagebox.showinfo("Not found", "Teacher not found.")
            return
        # fill update form
        self.teacher_entries["teacher_id"].delete(0,'end'); self.teacher_entries["teacher_id"].insert(0, t["school_id"])
        self.teacher_entries["fullname"].delete(0,'end'); self.teacher_entries["fullname"].insert(0, t["fullname"])
        self.teacher_entries["password"].delete(0,'end')  # don't show password
        self.status_var.set(f"Loaded teacher {tid} • {now_str()}")

    def teacher_search(self):
        q = self.teacher_search_e.get().strip().lower()
        if not q:
            self.teacher_refresh_table(); return
        users = read_users()
        res = [u for u in users if u.get("role")=="teacher" and (q in u.get("school_id","").lower() or q in u.get("fullname","").lower())]
        for r in self.teacher_table.get_children(): self.teacher_table.delete(r)
        for t in res:
            self.teacher_table.insert("", "end", values=(t["school_id"], t["fullname"], t["role"]))
        self.status_var.set(f"Search teachers: '{q}' • {len(res)} result(s)")

    def on_teacher_row_select(self, event):
        sel = self.teacher_table.selection()
        if not sel: return
        vals = self.teacher_table.item(sel[0])["values"]
        if not vals: return
        tid = vals[0]
        users = read_users()
        t = next((u for u in users if u.get("school_id")==tid and u.get("role")=="teacher"), None)
        if not t: return
        # fill form
        self.teacher_entries["teacher_id"].delete(0,'end'); self.teacher_entries["teacher_id"].insert(0, t["school_id"])
        self.teacher_entries["fullname"].delete(0,'end'); self.teacher_entries["fullname"].insert(0, t["fullname"])
        self.teacher_entries["password"].delete(0,'end')  # intentionally blank for security

    def teacher_clear_form(self):
        for e in self.teacher_entries.values(): e.delete(0,'end')
        self.teacher_id_for_action.delete(0,'end')

    # -----------------------------
    # Teacher & assignment & grades (teacher role)
    # -----------------------------
    def page_teacher_students(self):
        if self.current_user.get("role") != "teacher":
            messagebox.showwarning("Access denied", "Teacher only.")
            return
        self.clear_content()
        tk.Label(self.content, text="My Classes - Students by Section", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        topf = tk.Frame(self.content, bg=BG); topf.pack(fill="x", padx=12, pady=(0,6))
        tk.Label(topf, text="Filter by Course / Section:", bg=BG).pack(side="left")
        students = read_students()
        courses = sorted({s["course"] for s in students if s.get("course")})
        self.teacher_course_cb = ttk.Combobox(topf, values=courses, state="readonly")
        self.teacher_course_cb.pack(side="left", padx=8)
        tk.Button(topf, text="Load", command=self.teacher_load_by_course).pack(side="left", padx=6)
        tk.Label(topf, text="Search name/id:", bg=BG).pack(side="left", padx=(20,6))
        self.teacher_search_e = tk.Entry(topf); self.teacher_search_e.pack(side="left")
        tk.Button(topf, text="Search", command=self.teacher_search_students).pack(side="left", padx=6)
        tk.Button(topf, text="Reset", command=self.teacher_reset_students).pack(side="left", padx=6)

        treef = tk.Frame(self.content, bg=BG); treef.pack(fill="both", expand=True, padx=12, pady=6)
        cols = ("school_id","fullname","age","course","year","contact")
        self.teacher_tree = ttk.Treeview(treef, columns=cols, show="headings")
        for c in cols:
            self.teacher_tree.heading(c, text=c.replace("_"," ").title(), anchor="center")
            self.teacher_tree.column(c, anchor="center", stretch=True, width=120)
        vsb = ttk.Scrollbar(treef, orient="vertical", command=self.teacher_tree.yview)
        self.teacher_tree.configure(yscroll=vsb.set)
        self.teacher_tree.pack(fill="both", expand=True, side="left")
        vsb.pack(side="right", fill="y")
        self.teacher_tree.bind("<Double-1>", lambda e: self._profile_popup(e, self.teacher_tree))
        treef.bind("<Configure>", lambda e: self._resize_columns(e, self.teacher_tree))
        self.teacher_load_by_course()

    def teacher_load_by_course(self):
        sel = getattr(self, "teacher_course_cb", None) and self.teacher_course_cb.get().strip()
        students = read_students()
        rows = [r for r in students if r.get("course")==sel] if sel else students
        # populate
        for r in self.teacher_tree.get_children(): self.teacher_tree.delete(r)
        for s in rows: self.teacher_tree.insert("", "end", values=(s["school_id"], s["fullname"], s.get("age",""), s.get("course",""), s.get("year",""), s.get("contact","")))
        self.status_var.set(f"Loaded students for '{sel or 'All'}' • {now_str()}")

    def teacher_search_students(self):
        q = self.teacher_search_e.get().strip().lower()
        if not q:
            self.teacher_load_by_course(); return
        students = read_students()
        res = [s for s in students if q in s["school_id"].lower() or q in s["fullname"].lower()]
        for r in self.teacher_tree.get_children(): self.teacher_tree.delete(r)
        for s in res: self.teacher_tree.insert("", "end", values=(s["school_id"], s["fullname"], s.get("age",""), s.get("course",""), s.get("year",""), s.get("contact","")))
        self.status_var.set(f"Search students: '{q}' • {len(res)} result(s)")

    def teacher_reset_students(self):
        self.teacher_search_e.delete(0,'end')
        if getattr(self, "teacher_course_cb", None): self.teacher_course_cb.set('')
        self.teacher_load_by_course()

    def page_teacher_uploads(self):
        if self.current_user.get("role") != "teacher":
            messagebox.showwarning("Access denied", "Teacher only.")
            return
        self.clear_content()
        tk.Label(self.content, text="Upload Assignments / Modules", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        frame = tk.Frame(self.content, bg=BG); frame.pack(fill="both", expand=True, padx=12, pady=12)
        tk.Label(frame, text="Title:", bg=BG).pack(anchor="w"); self.assign_title = tk.Entry(frame); self.assign_title.pack(fill="x", pady=(4,8))
        tk.Label(frame, text="Assign to Course (section):", bg=BG).pack(anchor="w")
        courses = sorted({s["course"] for s in read_students() if s.get("course")})
        self.assign_course_cb = ttk.Combobox(frame, values=courses, state="readonly"); self.assign_course_cb.pack(fill="x", pady=(4,8))
        tk.Label(frame, text="Select file to upload (demo - stores path):", bg=BG).pack(anchor="w")
        file_frame = tk.Frame(frame, bg=BG); file_frame.pack(fill="x")
        self.assign_file_label = tk.Label(file_frame, text="No file selected", bg=BG, anchor="w"); self.assign_file_label.pack(side="left", fill="x", expand=True)
        tk.Button(file_frame, text="Choose File", command=self._pick_file).pack(side="right", padx=6)
        tk.Button(frame, text="Upload (demo)", bg=PRIMARY, fg="white", command=self._upload_assignment).pack(anchor="e", pady=10)
        tk.Label(frame, text="Existing Assignments:", bg=BG).pack(anchor="w", pady=(12,4))
        cols = ("id","title","filename","uploader","assigned_to_course","uploaded_at")
        atf = tk.Frame(frame, bg=BG); atf.pack(fill="both", expand=True)
        atree = ttk.Treeview(atf, columns=cols, show="headings")
        for c in cols:
            atree.heading(c, text=c.replace("_"," ").title(), anchor="center"); atree.column(c, anchor="center")
        vsb = ttk.Scrollbar(atf, orient="vertical", command=atree.yview); atree.configure(yscroll=vsb.set); atree.pack(fill="both", expand=True, side="left"); vsb.pack(side="right", fill="y")
        for a in read_assignments():
            atree.insert("", "end", values=(a["id"], a["title"], os.path.basename(a["filename"]), a["uploader"], a["assigned_to_course"], a["uploaded_at"]))

    def _pick_file(self):
        p = filedialog.askopenfilename(title="Select file")
        if p: self.assign_file_label.config(text=p)

    def _upload_assignment(self):
        title = self.assign_title.get().strip()
        fname = self.assign_file_label.cget("text")
        course = self.assign_course_cb.get().strip()
        if not (title and fname and course):
            messagebox.showwarning("Missing", "Provide title, file and assigned course.")
            return
        assigns = read_assignments()
        new_id = str(len(assigns) + 1)
        assigns.append({
            "id": new_id,
            "title": title,
            "filename": fname,
            "uploader": self.current_user.get("fullname"),
            "assigned_to_course": course,
            "uploaded_at": now_str()
        })
        write_assignments(assigns)
        messagebox.showinfo("Uploaded", "Assignment uploaded (demo).")
        self.assign_title.delete(0,'end'); self.assign_file_label.config(text="No file selected")
        self.status_var.set(f"Uploaded assignment '{title}' for {course} • {now_str()}")
        self.page_teacher_uploads()

    # -----------------------------
    # GRADES (admin/teacher/student)
    # -----------------------------
    def page_grades_admin(self):
        if self.current_user.get("role") != "admin":
            messagebox.showwarning("Access denied", "Admin only.")
            return
        self.clear_content()
        tk.Label(self.content, text="Grades - Admin (Full Manage)", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        frame = tk.Frame(self.content, bg=CARD_BG); frame.pack(fill="both", expand=True, padx=12, pady=12)
        tk.Label(frame, text="Select Student:", bg=CARD_BG).pack(anchor="w", padx=8)
        studs = read_students(); opts = [f"{s['school_id']} — {s['fullname']}" for s in studs]
        self.admin_grade_select = ttk.Combobox(frame, values=opts, state="readonly"); self.admin_grade_select.pack(fill="x", padx=8, pady=6)
        grid = tk.Frame(frame, bg=CARD_BG); grid.pack(fill="both", expand=True, padx=8, pady=6)
        self.admin_grade_entries = {}
        for i, subj in enumerate(SUBJECTS):
            r = i//2; c = (i%2)*2
            tk.Label(grid, text=subj+":", bg=CARD_BG).grid(row=r, column=c, sticky="e", padx=(4,8), pady=4)
            e = tk.Entry(grid); e.grid(row=r, column=c+1, sticky="we", padx=(0,8), pady=4)
            self.admin_grade_entries[subj] = e
        grid.grid_columnconfigure(1, weight=1); grid.grid_columnconfigure(3, weight=1)
        self.admin_avg = tk.StringVar(value="Average: -"); tk.Label(frame, textvariable=self.admin_avg, bg=CARD_BG).pack(anchor="w", padx=8, pady=(6,4))
        btns = tk.Frame(frame, bg=CARD_BG); btns.pack(pady=8)
        tk.Button(btns, text="Load", command=self.admin_load_grades).pack(side="left", padx=6)
        tk.Button(btns, text="Save", bg=PRIMARY, fg="white", command=self.admin_save_grades).pack(side="left", padx=6)

    def admin_load_grades(self):
        sel = self.admin_grade_select.get()
        if not sel: messagebox.showwarning("Select", "Choose a student"); return
        sid = sel.split("—")[0].strip()
        grades = read_grades(); row = next((g for g in grades if g.get("school_id")==sid), None)
        if not row: messagebox.showinfo("No grades", "No grades for this student"); return
        for subj in SUBJECTS:
            self.admin_grade_entries[subj].delete(0,'end'); self.admin_grade_entries[subj].insert(0, row.get(subj,""))
        self.admin_avg.set(f"Average: {self._compute_avg(row) or '-'}")

    def admin_save_grades(self):
        sel = self.admin_grade_select.get()
        if not sel: messagebox.showwarning("Select", "Choose a student"); return
        sid = sel.split("—")[0].strip()
        grades = read_grades()
        found = False
        for g in grades:
            if g.get("school_id")==sid:
                for subj in SUBJECTS:
                    v = self.admin_grade_entries[subj].get().strip()
                    if v:
                        try: float(v)
                        except:
                            messagebox.showerror("Invalid", f"Grade for {subj} must be numeric or blank"); return
                    g[subj] = v
                found = True; break
        if not found:
            new = {"school_id": sid}
            for subj in SUBJECTS: new[subj] = self.admin_grade_entries[subj].get().strip()
            grades.append(new)
        write_grades(grades)
        self.admin_avg.set(f"Average: {self._compute_avg(next((g for g in grades if g.get('school_id')==sid), None)) or '-'}")
        messagebox.showinfo("Saved", "Grades saved.")
        self.status_var.set(f"Grades updated for {sid} • {now_str()}")

    def page_grades_teacher(self):
        if self.current_user.get("role") != "teacher":
            messagebox.showwarning("Access denied", "Teacher only.")
            return
        self.clear_content()
        tk.Label(self.content, text="Encode Grades (Teacher)", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        frame = tk.Frame(self.content, bg=CARD_BG); frame.pack(fill="both", expand=True, padx=12, pady=12)
        tk.Label(frame, text="Select Course (section):", bg=CARD_BG).pack(anchor="w", padx=8, pady=(6,2))
        courses = sorted(list({s["course"] for s in read_students()}))
        self.teacher_grade_course = ttk.Combobox(frame, values=courses, state="readonly"); self.teacher_grade_course.pack(fill="x", padx=8, pady=(0,6))
        tk.Button(frame, text="Load Students", command=self.teacher_load_students_for_grades).pack(padx=8, pady=(0,6))
        self.gr_student_tree_frame = tk.Frame(frame, bg=CARD_BG); self.gr_student_tree_frame.pack(fill="both", expand=True, padx=8, pady=6)
        cols = ("school_id","fullname")
        self.gr_student_tree = ttk.Treeview(self.gr_student_tree_frame, columns=cols, show="headings", height=6)
        for c in cols:
            self.gr_student_tree.heading(c, text=c.title(), anchor="center"); self.gr_student_tree.column(c, anchor="center")
        vsb = ttk.Scrollbar(self.gr_student_tree_frame, orient="vertical", command=self.gr_student_tree.yview)
        self.gr_student_tree.configure(yscroll=vsb.set)
        self.gr_student_tree.pack(fill="both", expand=True, side="left"); vsb.pack(side="right", fill="y")
        self.gr_student_tree.bind("<<TreeviewSelect>>", self.teacher_on_student_select)
        self.teacher_grade_grid = tk.Frame(frame, bg=CARD_BG); self.teacher_grade_grid.pack(fill="both", expand=True, padx=8, pady=6)
        tk.Label(self.teacher_grade_grid, text="Select a student from list to load/edit grades", bg=CARD_BG).pack()
        tk.Button(frame, text="Save Grades (Teacher)", bg=PRIMARY, fg="white", command=self.teacher_save_grades).pack(padx=8, pady=8)

    def teacher_load_students_for_grades(self):
        course = self.teacher_grade_course.get().strip()
        rows = read_students()
        if course: rows = [r for r in rows if r.get("course")==course]
        for r in self.gr_student_tree.get_children(): self.gr_student_tree.delete(r)
        for s in rows: self.gr_student_tree.insert("", "end", values=(s["school_id"], s["fullname"]))
        self.status_var.set(f"Loaded {len(rows)} students for {course or 'All'} • {now_str()}")
        for w in self.teacher_grade_grid.winfo_children(): w.destroy(); tk.Label(self.teacher_grade_grid, text="Select a student from list to load/edit grades", bg=CARD_BG).pack()

    def teacher_on_student_select(self, event):
        sel = self.gr_student_tree.selection()
        if not sel: return
        sid = self.gr_student_tree.item(sel[0])["values"][0]
        grades = read_grades(); row = next((g for g in grades if g.get("school_id")==sid), None)
        for w in self.teacher_grade_grid.winfo_children(): w.destroy()
        self.teacher_grade_entries = {}
        grid = tk.Frame(self.teacher_grade_grid, bg=CARD_BG); grid.pack(fill="both", expand=True)
        for i, subj in enumerate(SUBJECTS):
            r = i//2; c = (i%2)*2
            tk.Label(grid, text=subj+":", bg=CARD_BG).grid(row=r, column=c, sticky="e", padx=(4,8), pady=4)
            e = tk.Entry(grid); e.grid(row=r, column=c+1, sticky="we", padx=(0,8), pady=4)
            self.teacher_grade_entries[subj] = e
            if row: e.insert(0, row.get(subj,""))
        grid.grid_columnconfigure(1, weight=1); grid.grid_columnconfigure(3, weight=1)
        self.status_var.set(f"Loaded grades for {sid} • {now_str()}")

    def teacher_save_grades(self):
        sel = self.gr_student_tree.selection()
        if not sel: messagebox.showwarning("Select", "Choose a student first."); return
        sid = self.gr_student_tree.item(sel[0])["values"][0]
        grades = read_grades(); found = False
        for g in grades:
            if g.get("school_id")==sid:
                for subj in SUBJECTS:
                    v = self.teacher_grade_entries[subj].get().strip()
                    if v:
                        try: float(v)
                        except:
                            messagebox.showerror("Invalid", f"Grade for {subj} must be numeric or blank"); return
                    g[subj] = v
                found = True; break
        if not found:
            new = {"school_id": sid}
            for subj in SUBJECTS: new[subj] = self.teacher_grade_entries[subj].get().strip()
            grades.append(new)
        write_grades(grades)
        messagebox.showinfo("Saved", "Grades saved.")
        self.status_var.set(f"Teacher saved grades for {sid} • {now_str()}")

    # -----------------------------
    # Student pages (library, myinfo, mygrades)
    # -----------------------------
    def page_library(self):
        if self.current_user.get("role") != "student":
            messagebox.showwarning("Access denied", "Library accessible to students only."); return
        self.clear_content()
        tk.Label(self.content, text="Library", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        frame = tk.Frame(self.content, bg=BG); frame.pack(fill="both", expand=True, padx=12, pady=12)
        books = ["Mathematics for College Students","Programming in Python","Fundamentals of Physics","Filipino Literature","World History Essentials","Introduction to Computing"]
        lb = tk.Listbox(frame, height=12); [lb.insert("end", b) for b in books]; lb.pack(side="left", fill="both", expand=True)
        right = tk.Frame(frame, bg=BG); right.pack(side="left", fill="y", padx=12)
        fav = tk.BooleanVar(); tk.Checkbutton(right, text="Mark selected favorite", variable=fav, bg=BG).pack(anchor="nw")
        def mark_fav(): sel = lb.curselection(); 
        if False: pass  # placeholder for formatting

    def page_myinfo(self):
        self.clear_content()
        tk.Label(self.content, text="My Info", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        sid = self.current_user.get("school_id")
        students = read_students()
        s = next((x for x in students if x["school_id"]==sid), None)
        if not s: tk.Label(self.content, text="No record. Ask admin.", bg=BG).pack(padx=12, pady=12); return
        info = (f"School ID: {s['school_id']}\nFull name: {s['fullname']}\nAge: {s['age']}\nCourse: {s['course']}\nYear: {s['year']}\nContact: {s['contact']}")
        tk.Label(self.content, text=info, justify="left", bg=BG).pack(padx=12, pady=12)

    def page_grades_student(self):
        self.clear_content()
        tk.Label(self.content, text="My Grades", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        frame = tk.Frame(self.content, bg=CARD_BG); frame.pack(fill="both", expand=True, padx=12, pady=12)
        sid = self.current_user.get("school_id")
        grades = read_grades()
        row = next((g for g in grades if g.get("school_id")==sid), None)
        if not row:
            tk.Label(frame, text="No grades yet. Ask admin/teacher.", bg=CARD_BG).pack(padx=12, pady=12); return
        for i, subj in enumerate(SUBJECTS):
            tk.Label(frame, text=subj+":", bg=CARD_BG).grid(row=i, column=0, sticky="e", padx=(8,6), pady=2)
            tk.Label(frame, text=row.get(subj,""), bg=CARD_BG).grid(row=i, column=1, sticky="w", padx=(6,12), pady=2)
        avg = self._compute_avg(row)
        tk.Label(frame, text=f"Average: {avg if avg is not None else '-'}", bg=CARD_BG).grid(row=len(SUBJECTS), column=0, columnspan=2, pady=(8,8))

    # -----------------------------
    # Announcements & Contact
    # -----------------------------
    def page_announcements(self):
        self.clear_content()
        tk.Label(self.content, text="Announcements", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        t = tk.Text(self.content, height=6, wrap="word"); t.insert("1.0", "Welcome to MySchool Portal demo. Use Announcements for notices during your presentation."); t.configure(state="disabled"); t.pack(fill="both", padx=12, pady=12)

    def page_contact(self):
        self.clear_content()
        tk.Label(self.content, text="Contact", font=self.h2_font, bg=BG).pack(anchor="w", pady=(0,6))
        frame = tk.Frame(self.content, bg=BG); frame.pack(fill="both", expand=True, padx=12, pady=12)
        tk.Label(frame, text="Phone: (02) 1234-5678\nEmail: hello@myschool.edu\nAddress: Sample St., City", justify="left", bg=BG).pack(anchor="nw")
        tk.Label(frame, text="Send a demo message:", bg=BG).pack(anchor="nw", pady=(12,4))
        rv = tk.StringVar(value="General")
        rbf = tk.Frame(frame, bg=BG); rbf.pack(anchor="nw")
        tk.Radiobutton(rbf, text="General", variable=rv, value="General", bg=BG).pack(side="left", padx=6)
        tk.Radiobutton(rbf, text="Support", variable=rv, value="Support", bg=BG).pack(side="left", padx=6)
        tk.Radiobutton(rbf, text="Feedback", variable=rv, value="Feedback", bg=BG).pack(side="left", padx=6)
        msgbox = tk.Text(frame, height=6); msgbox.pack(fill="x", pady=(8,6))
        def send_demo(): text = msgbox.get("1.0","end").strip(); 
        if False: pass  # formatting placeholder

    # -----------------------------
    # Utilities
    # -----------------------------
    def _resize_columns(self, event, tree):
        total = event.width
        cols = tree["columns"]
        f = tkfont.Font(font=self.base_font)
        padding = 28
        min_ws = []
        for col in cols:
            header_w = f.measure(tree.heading(col)["text"])
            max_w = header_w
            for iid in tree.get_children():
                cell = tree.set(iid, col)
                w = f.measure(str(cell))
                if w > max_w: max_w = w
            min_ws.append(max_w + padding)
        remaining = total - sum(min_ws)
        if remaining >= 0:
            extra = remaining // len(cols)
            for col, mw in zip(cols, min_ws):
                tree.column(col, width=mw + extra, anchor="center", stretch=True)
        else:
            total_min = sum(min_ws)
            for col, mw in zip(cols, min_ws):
                w = max(60, int(mw * total / total_min))
                tree.column(col, width=w, anchor="center", stretch=True)

    def _compute_avg(self, row):
        if not row: return None
        vals = []
        for subj in SUBJECTS:
            v = (row.get(subj,"") or "").strip()
            if v:
                try: vals.append(float(v))
                except: pass
        if not vals: return None
        return f"{(sum(vals)/len(vals)):.2f}"

    def _profile_popup(self, event, tree):
        rowid = tree.identify_row(event.y)
        if not rowid: return
        vals = tree.item(rowid)["values"]
        if not vals: return
        sid = vals[0]
        students = read_students()
        s = next((x for x in students if x["school_id"]==sid), None)
        if not s: return
        w = tk.Toplevel(self.root); w.title(f"Profile — {s['fullname']}"); w.geometry("420x300")
        tk.Label(w, text="Student Profile", font=self.h2_font).pack(pady=8)
        info = (f"School ID: {s['school_id']}\nFull name: {s['fullname']}\nAge: {s['age']}\nCourse: {s['course']}\nYear: {s['year']}\nContact: {s['contact']}")
        tk.Label(w, text=info, justify="left").pack(padx=12, pady=8); tk.Button(w, text="Close", command=w.destroy).pack(pady=8)

    def clear_content(self):
        for w in self.content.winfo_children(): w.destroy()

# -----------------------------
# Run
# -----------------------------
def main():
    root = tk.Tk()
    app = MySchoolPortal(root)
    root.mainloop()

if __name__ == "__main__":
    main()
