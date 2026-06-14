import customtkinter as ctk
from tkcalendar import DateEntry
import sqlite3

# ---------------- DB ----------------
conn = sqlite3.connect("tasks.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    category TEXT,
    priority TEXT,
    due TEXT,
    done INTEGER DEFAULT 0
)
""")
conn.commit()

# ---------------- APP ----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Smart Task Manager Pro")
        self.geometry("1200x750")

        self.selected_category = "All"

        self.build_ui()
        self.load_tasks()

    # ---------------- UI ----------------
    def build_ui(self):

        title = ctk.CTkLabel(self, text="Smart Task Manager Pro", font=("Arial", 26, "bold"))
        title.pack(pady=10)

        # INPUT AREA
        frame = ctk.CTkFrame(self)
        frame.pack(fill="x", padx=20)

        self.task = ctk.CTkEntry(frame, placeholder_text="Enter task")
        self.task.pack(side="left", padx=5, pady=10, fill="x", expand=True)

        self.category = ctk.CTkEntry(frame, placeholder_text="Category (Study, Work...)")
        self.category.pack(side="left", padx=5)

        self.priority = ctk.CTkOptionMenu(frame, values=["High", "Medium", "Low"])
        self.priority.pack(side="left", padx=5)

        self.date = DateEntry(frame)
        self.date.pack(side="left", padx=5)

        ctk.CTkButton(frame, text="Add", command=self.add_task).pack(side="left", padx=5)

        # CATEGORY FILTER BAR (NEW 🔥)
        self.cat_frame = ctk.CTkFrame(self)
        self.cat_frame.pack(fill="x", padx=20, pady=10)

        self.categories = ["All"]

        self.cat_buttons = {}

        # TASK AREA
        self.task_frame = ctk.CTkScrollableFrame(self, height=500)
        self.task_frame.pack(fill="both", expand=True, padx=20)

    # ---------------- ADD TASK ----------------
    def add_task(self):

        title = self.task.get().strip()
        cat = self.category.get().strip() or "General"
        pri = self.priority.get()
        due = self.date.get()

        if not title:
            return

        cur.execute(
            "INSERT INTO tasks(title, category, priority, due) VALUES (?,?,?,?)",
            (title, cat, pri, due)
        )
        conn.commit()

        self.task.delete(0, "end")
        self.category.delete(0, "end")

        self.load_tasks()

    # ---------------- CATEGORY BUTTONS ----------------
    def update_categories(self):

        cur.execute("SELECT DISTINCT category FROM tasks")
        cats = [c[0] for c in cur.fetchall()]

        self.categories = ["All"] + cats

        for w in self.cat_frame.winfo_children():
            w.destroy()

        for c in self.categories:

            btn = ctk.CTkButton(
                self.cat_frame,
                text=c,
                width=100,
                command=lambda x=c: self.set_category(x)
            )
            btn.pack(side="left", padx=5)

    def set_category(self, cat):
        self.selected_category = cat
        self.load_tasks()

    # ---------------- LOAD TASKS ----------------
    def load_tasks(self):

        for w in self.task_frame.winfo_children():
            w.destroy()

        self.update_categories()

        if self.selected_category == "All":
            cur.execute("SELECT * FROM tasks")
        else:
            cur.execute("SELECT * FROM tasks WHERE category=?", (self.selected_category,))

        tasks = cur.fetchall()

        for t in tasks:

            tid, title, cat, pri, due, done = t

            color = {
                "High": "#ff4d4d",
                "Medium": "#ffb84d",
                "Low": "#4dff88"
            }[pri]

            card = ctk.CTkFrame(self)
            card = ctk.CTkFrame(self.task_frame, fg_color=color)
            card.pack(fill="x", pady=5)

            txt = f"{title} | {cat} | {due}"

            label = ctk.CTkLabel(card, text=txt, font=("Arial", 14))
            label.pack(side="left", padx=10, pady=10)

            ctk.CTkButton(
                card,
                text="Done",
                width=80,
                command=lambda x=tid: self.mark_done(x)
            ).pack(side="right", padx=5)

            ctk.CTkButton(
                card,
                text="Delete",
                width=80,
                fg_color="red",
                command=lambda x=tid: self.delete_task(x)
            ).pack(side="right", padx=5)

    # ---------------- ACTIONS ----------------
    def mark_done(self, tid):
        cur.execute("UPDATE tasks SET done=1 WHERE id=?", (tid,))
        conn.commit()
        self.load_tasks()

    def delete_task(self, tid):
        cur.execute("DELETE FROM tasks WHERE id=?", (tid,))
        conn.commit()
        self.load_tasks()


app = App()
app.mainloop()