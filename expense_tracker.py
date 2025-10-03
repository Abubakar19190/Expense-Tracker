import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import os
import datetime
from collections import defaultdict

# ---------------- CSV Manager ----------------
class CSVManager:
    def __init__(self, filename="expenses.csv"):
        self.filename = filename
        if not os.path.exists(self.filename):
            # Create CSV with headers
            df = pd.DataFrame(columns=["date", "category", "amount", "notes"])
            df.to_csv(self.filename, index=False)

    def add_expense(self, data):
        df = pd.read_csv(self.filename)
        df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
        df.to_csv(self.filename, index=False)

    def get_all(self):
        return pd.read_csv(self.filename)

    def search(self, field, value):
        df = pd.read_csv(self.filename)
        return df[df[field].str.contains(value, case=False, na=False)]

    def delete_expense(self, index):
        df = pd.read_csv(self.filename)
        df.drop(index, inplace=True)
        df.to_csv(self.filename, index=False)

    def update_expense(self, index, new_data):
        df = pd.read_csv(self.filename)
        for key, val in new_data.items():
            df.at[index, key] = val
        df.to_csv(self.filename, index=False)

# ---------------- GUI App ----------------
class ExpenseTrackerApp:
    def __init__(self, master):
        self.master = master
        master.title("Daily Expense Tracker (CSV Backend)")
        master.geometry("950x600")
        master.configure(bg="light grey")

        self.csvm = CSVManager()

        # Left frame - Form
        left = tk.Frame(master, padx=10, pady=10, bg="light grey")
        left.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(left, text="Add / Update Expense", font=("Arial", 14, "bold"),
                 bg="light grey").grid(row=0, column=0, columnspan=2, pady=5)

        self.entries = {}

        # Fields: Date, Category, Amount, Notes
        fields = ["Date (YYYY-MM-DD)", "Category", "Amount", "Notes"]
        for i, f in enumerate(fields):
            tk.Label(left, text=f + ":", bg="light grey").grid(row=i+1, column=0, sticky=tk.W, pady=3)
            e = tk.Entry(left, width=25)
            e.grid(row=i+1, column=1, pady=3)
            self.entries[f.lower().split(" ")[0]] = e  

        # Auto fill today's date
        self.entries["date"].insert(0, datetime.date.today().strftime("%Y-%m-%d"))

        tk.Button(left, text="Add Expense", command=self.add_expense,
                  bg="#2ecc71", fg="white").grid(row=6, column=0, columnspan=2, pady=10)

        tk.Button(left, text="Update Selected", command=self.update_expense,
                  bg="#f39c12", fg="white").grid(row=7, column=0, columnspan=2, pady=5)

        tk.Button(left, text="Delete Selected", command=self.delete_expense,
                  bg="#e74c3c", fg="white").grid(row=8, column=0, columnspan=2, pady=5)

        # Search Section
        tk.Label(left, text="Search Expenses", font=("Arial", 12, "bold"),
                 bg="light grey").grid(row=9, column=0, columnspan=2, pady=(20,5))

        tk.Label(left, text="By Category:", bg="light grey").grid(row=10, column=0, sticky=tk.W)
        self.search_category = tk.Entry(left, width=20)
        self.search_category.grid(row=10, column=1, pady=3)

        tk.Label(left, text="By Date (YYYY-MM-DD):", bg="light grey").grid(row=11, column=0, sticky=tk.W)
        self.search_date = tk.Entry(left, width=20)
        self.search_date.grid(row=11, column=1, pady=3)

        tk.Button(left, text="Search", command=self.search_expenses,
                  bg="#3498db", fg="white").grid(row=12, column=0, columnspan=2, pady=8)

        tk.Button(left, text="Refresh List", command=self.refresh_list,
                  bg="#9b59b6", fg="white").grid(row=13, column=0, columnspan=2, pady=5)

        tk.Button(left, text="Summary Report", command=self.show_summary,
                  bg="#1abc9c", fg="white").grid(row=14, column=0, columnspan=2, pady=5)

        # Right frame - Table
        right = tk.Frame(master, padx=10, pady=10, bg="light grey")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(right, columns=("Date","Category","Amount","Notes"), show="headings")
        for col in ("Date","Category","Amount","Notes"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.refresh_list()

    # ---------------- Functions ----------------
    def add_expense(self):
        data = {k: v.get().strip() for k, v in self.entries.items()}
        if not data["date"] or not data["category"] or not data["amount"]:
            messagebox.showerror("Error", "Date, Category and Amount are required")
            return
        try:
            float(data["amount"])  
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")
            return
        self.csvm.add_expense(data)
        self.refresh_list()
        messagebox.showinfo("Success", "Expense added successfully")
        for v in self.entries.values():
            v.delete(0, tk.END)
        self.entries["date"].insert(0, datetime.date.today().strftime("%Y-%m-%d"))

    def refresh_list(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        df = self.csvm.get_all()
        for idx, exp in df.iterrows():
            self.tree.insert("", tk.END, iid=idx,
                             values=(exp["date"], exp["category"], exp["amount"], exp["notes"]))

    def search_expenses(self):
        cat = self.search_category.get().strip()
        date = self.search_date.get().strip()
        df = self.csvm.get_all()
        if cat:
            df = df[df["category"].str.contains(cat, case=False, na=False)]
        if date:
            df = df[df["date"].str.contains(date, case=False, na=False)]
        if df.empty:
            messagebox.showinfo("No results", "No expenses found")
            return
        for row in self.tree.get_children():
            self.tree.delete(row)
        for idx, exp in df.iterrows():
            self.tree.insert("", tk.END, iid=idx,
                             values=(exp["date"], exp["category"], exp["amount"], exp["notes"]))

    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an expense to delete")
            return
        index = int(selected[0])
        self.csvm.delete_expense(index)
        self.refresh_list()
        messagebox.showinfo("Deleted", "Expense deleted successfully")

    def update_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select an expense to update")
            return
        index = int(selected[0])
        new_data = {k: v.get().strip() for k, v in self.entries.items()}
        if not new_data["date"] or not new_data["category"] or not new_data["amount"]:
            messagebox.showerror("Error", "Date, Category and Amount are required")
            return
        try:
            float(new_data["amount"])
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number")
            return
        self.csvm.update_expense(index, new_data)
        self.refresh_list()
        messagebox.showinfo("Updated", "Expense updated successfully")

    def show_summary(self):
        df = self.csvm.get_all()
        if df.empty:
            messagebox.showinfo("Summary Report", "No expenses found.")
            return
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
        total = df["amount"].sum()
        by_category = df.groupby("category")["amount"].sum()

        report = f"Total Expenses: {total:.2f}\n\nCategory-wise:\n"
        for cat, amt in by_category.items():
            report += f"- {cat}: {amt:.2f}\n"

        messagebox.showinfo("Summary Report", report)

# ---------------- Main ----------------
def main():
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
