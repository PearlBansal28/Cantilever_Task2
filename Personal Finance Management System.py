import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import sqlite3
from datetime import date
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ---------- Database setup ----------
def init_db():
    conn = sqlite3.connect("finance.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            t_type TEXT,
            title TEXT,
            amount REAL,
            t_date TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- Main App ----------
class FinanceApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("💰 Personal Finance Dashboard")
        self.geometry("1050x650")
        self.resizable(False, False)
        self.current_user = None

        self.show_login_screen()

    # ---------- LOGIN ----------
    def show_login_screen(self):
        for widget in self.winfo_children():
            widget.destroy()

        frame = tk.Frame(self, bg="white")
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Personal Finance System", font=("Arial", 22, "bold"), bg="white").pack(pady=40)

        tk.Label(frame, text="Username", bg="white").pack()
        username = tk.Entry(frame, width=30)
        username.pack(pady=5)

        tk.Label(frame, text="Password", bg="white").pack()
        password = tk.Entry(frame, width=30, show="*")
        password.pack(pady=5)

        def do_login():
            conn = sqlite3.connect("finance.db")
            c = conn.cursor()
            c.execute("SELECT * FROM users WHERE username=? AND password=?", (username.get(), password.get()))
            user = c.fetchone()
            conn.close()
            if user:
                self.current_user = user[0]
                self.show_dashboard()
            else:
                messagebox.showerror("Error", "Invalid credentials")

        def do_signup():
            conn = sqlite3.connect("finance.db")
            c = conn.cursor()
            try:
                c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username.get(), password.get()))
                conn.commit()
                messagebox.showinfo("Success", "Account created successfully!")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username already exists")
            conn.close()

        tk.Button(frame, text="Login", command=do_login, bg="#4CAF50", fg="white", width=15).pack(pady=10)
        tk.Button(frame, text="Sign Up", command=do_signup, bg="#2196F3", fg="white", width=15).pack()

    # ---------- DASHBOARD ----------
    def show_dashboard(self):
        for widget in self.winfo_children():
            widget.destroy()

        # Sidebar
        sidebar = tk.Frame(self, bg="#222831", width=200)
        sidebar.pack(side="left", fill="y")

        tk.Label(sidebar, text="Dashboard Menu", bg="#222831", fg="white", font=("Arial", 14, "bold")).pack(pady=20)
        ttk.Button(sidebar, text="Dashboard", command=self.show_dashboard_frame, width=22).pack(pady=6)
        ttk.Button(sidebar, text="Add Transaction", command=self.show_add_frame, width=22).pack(pady=6)
        ttk.Button(sidebar, text="Reports", command=self.show_reports_frame, width=22).pack(pady=6)
        ttk.Button(sidebar, text="Logout", command=self.show_login_screen, width=22).pack(pady=6)

        # Frames (dashboard / add / reports)
        self.main_frame = tk.Frame(self, bg="#EEEEEE")
        self.main_frame.pack(side="right", fill="both", expand=True)

        self.dashboard_frame = tk.Frame(self.main_frame, bg="#EEEEEE")
        self.add_frame = tk.Frame(self.main_frame, bg="#EEEEEE")
        self.reports_frame = tk.Frame(self.main_frame, bg="#EEEEEE")

        self.show_dashboard_frame()

    # ---------- Hide all frames ----------
    def hide_all_frames(self):
        for frame in (self.dashboard_frame, self.add_frame, self.reports_frame):
            frame.pack_forget()

    # ---------- Dashboard Frame ----------
    def show_dashboard_frame(self):
        self.hide_all_frames()
        self.dashboard_frame.pack(fill="both", expand=True)
        for widget in self.dashboard_frame.winfo_children():
            widget.destroy()

        tk.Label(self.dashboard_frame, text="📊 Dashboard Overview", font=("Arial", 18, "bold"), bg="#EEEEEE").pack(pady=10)

        conn = sqlite3.connect("finance.db")
        c = conn.cursor()
        c.execute("SELECT SUM(amount) FROM transactions WHERE user_id=? AND t_type='Income'", (self.current_user,))
        income = c.fetchone()[0] or 0
        c.execute("SELECT SUM(amount) FROM transactions WHERE user_id=? AND t_type='Expense'", (self.current_user,))
        expense = c.fetchone()[0] or 0
        conn.close()
        savings = income - expense

        stats_frame = tk.Frame(self.dashboard_frame, bg="#EEEEEE")
        stats_frame.pack(pady=10)
        for title, value, color in [
            ("Total Income", income, "#4CAF50"),
            ("Total Expense", expense, "#F44336"),
            ("Savings", savings, "#2196F3")
        ]:
            f = tk.Frame(stats_frame, bg=color, width=200, height=80)
            f.pack(side="left", padx=15)
            tk.Label(f, text=title, bg=color, fg="white", font=("Arial", 12, "bold")).pack()
            tk.Label(f, text=f"₹ {value:.2f}", bg=color, fg="white", font=("Arial", 16, "bold")).pack()

        # Bar Chart
        fig, ax = plt.subplots(figsize=(8, 6))
        categories = ["Income", "Expense", "Savings"]
        values = [income, expense, savings]
        ax.bar(categories, values, color=["#4CAF50", "#F44336", "#2196F3"])
        ax.set_ylabel("Amount (₹)")
        ax.set_title("Financial Summary")
        chart = FigureCanvasTkAgg(fig, self.dashboard_frame)
        chart.get_tk_widget().pack(pady=20)

    # ---------- Add Transaction Frame ----------
    def show_add_frame(self):
        self.hide_all_frames()
        self.add_frame.pack(fill="both", expand=True)
        for widget in self.add_frame.winfo_children():
            widget.destroy()

        tk.Label(self.add_frame, text="➕ Add New Transaction", font=("Arial", 18, "bold"), bg="#EEEEEE").pack(pady=10)

        form = tk.Frame(self.add_frame, bg="#EEEEEE")
        form.pack(pady=20)

        tk.Label(form, text="Title:", bg="#EEEEEE").grid(row=0, column=0, padx=10, pady=5, sticky="e")
        title = tk.Entry(form, width=30)
        title.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(form, text="Type:", bg="#EEEEEE").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        t_type = ttk.Combobox(form, values=["Income", "Expense"], width=27)
        t_type.grid(row=1, column=1, padx=10, pady=5)
        t_type.set("Income")

        tk.Label(form, text="Amount:", bg="#EEEEEE").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        amount = tk.Entry(form, width=30)
        amount.grid(row=2, column=1, padx=10, pady=5)

        tk.Label(form, text="Date:", bg="#EEEEEE").grid(row=3, column=0, padx=10, pady=5, sticky="e")
        date_entry = DateEntry(form, width=27, year=date.today().year, month=date.today().month, day=date.today().day, background='darkblue', foreground='white', borderwidth=2)
        date_entry.grid(row=3, column=1, padx=10, pady=5)

        def save_transaction():
            if not title.get() or not amount.get():
                messagebox.showerror("Error", "All fields required")
                return
            conn = sqlite3.connect("finance.db")
            c = conn.cursor()
            c.execute("INSERT INTO transactions (user_id, t_type, title, amount, t_date) VALUES (?, ?, ?, ?, ?)",
                      (self.current_user, t_type.get(), title.get(), float(amount.get()), date_entry.get_date().isoformat()))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Transaction added successfully!")
            title.delete(0, 'end')
            amount.delete(0, 'end')

        tk.Button(form, text="Save Transaction", command=save_transaction, bg="#4CAF50", fg="white").grid(row=4, columnspan=2, pady=20)

    # ---------- Reports Frame ----------
    def show_reports_frame(self):
        self.hide_all_frames()
        self.reports_frame.pack(fill="both", expand=True)
        for widget in self.reports_frame.winfo_children():
            widget.destroy()

        tk.Label(self.reports_frame, text="📅 Monthly/Yearly Report", font=("Arial", 18, "bold"), bg="#EEEEEE").pack(pady=10)

        filter_frame = tk.Frame(self.reports_frame, bg="#EEEEEE")
        filter_frame.pack(pady=10)
        tk.Label(filter_frame, text="Year:", bg="#EEEEEE").grid(row=0, column=0)
        year_entry = tk.Entry(filter_frame, width=10)
        year_entry.grid(row=0, column=1, padx=5)
        year_entry.insert(0, str(date.today().year))

        def show_report():
            year = year_entry.get()
            conn = sqlite3.connect("finance.db")
            c = conn.cursor()
            c.execute("SELECT t_date, t_type, amount FROM transactions WHERE user_id=? AND t_date LIKE ?", (self.current_user, f"{year}-%"))
            data = c.fetchall()
            conn.close()

            months = [f"{m:02d}" for m in range(1, 13)]
            income_vals = [0]*12
            expense_vals = [0]*12
            for d, t_type, amt in data:
                m = int(d.split("-")[1]) - 1
                if t_type == "Income":
                    income_vals[m] += amt
                else:
                    expense_vals[m] += amt

            for widget in self.reports_frame.winfo_children():
                if isinstance(widget, FigureCanvasTkAgg):
                    widget.get_tk_widget().destroy()

            fig, ax = plt.subplots(figsize=(6, 4))
            ax.plot(months, income_vals, marker="o", label="Income", color="#4CAF50")
            ax.plot(months, expense_vals, marker="o", label="Expense", color="#F44336")
            ax.set_title(f"Income vs Expense ({year})")
            ax.set_xlabel("Month")
            ax.set_ylabel("Amount (₹)")
            ax.legend()
            chart = FigureCanvasTkAgg(fig, self.reports_frame)
            chart.get_tk_widget().pack(pady=20)

        tk.Button(filter_frame, text="Generate Report", command=show_report, bg="#2196F3", fg="white").grid(row=0, column=2, padx=10)


if __name__ == "__main__":
    app = FinanceApp()
    app.mainloop()
