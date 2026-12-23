import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date


# DATABASE CONNECTION
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT,
    category TEXT,
    amount REAL,
    description TEXT
)
""")

conn.commit()


# MAIN WINDOW
root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("900x650")
root.configure(bg="#f2f2f2")


# TITLE
title = tk.Label(
    root,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 22, "bold"),
    bg="#263238",
    fg="white",
    pady=15
)

title.pack(fill="x")


# INPUT FRAME
input_frame = tk.LabelFrame(
    root,
    text="Add New Expense",
    font=("Arial", 12, "bold"),
    bg="white",
    padx=15,
    pady=15
)

input_frame.pack(fill="x", padx=20, pady=15)


# DATE
tk.Label(
    input_frame,
    text="Date (YYYY-MM-DD)",
    bg="white"
).grid(row=0, column=0, padx=10, pady=10)

date_entry = tk.Entry(input_frame, width=20)
date_entry.grid(row=0, column=1)

date_entry.insert(0, date.today().isoformat())


# CATEGORY
tk.Label(
    input_frame,
    text="Category",
    bg="white"
).grid(row=0, column=2, padx=10)

category_box = ttk.Combobox(
    input_frame,
    values=["Food", "Travel", "Shopping",
            "Education", "Bills", "Other"],
    width=18,
    state="readonly"
)

category_box.grid(row=0, column=3)
category_box.set("Food")


# AMOUNT
tk.Label(
    input_frame,
    text="Amount (₹)",
    bg="white"
).grid(row=1, column=0, padx=10, pady=10)

amount_entry = tk.Entry(input_frame, width=20)
amount_entry.grid(row=1, column=1)


# DESCRIPTION
tk.Label(
    input_frame,
    text="Description",
    bg="white"
).grid(row=1, column=2, padx=10)

description_entry = tk.Entry(input_frame, width=21)
description_entry.grid(row=1, column=3)


# TABLE FRAME
table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)


# TABLE
columns = (
    "ID",
    "Date",
    "Category",
    "Amount",
    "Description"
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=150)

tree.pack(fill="both", expand=True)


# TOTAL LABEL
total_label = tk.Label(
    root,
    text="Total Expenses: ₹0.00",
    font=("Arial", 16, "bold"),
    bg="#f2f2f2",
    fg="#263238"
)

total_label.pack(pady=10)


# ADD EXPENSE FUNCTION
def add_expense():

    expense_date = date_entry.get()
    category = category_box.get()
    amount = amount_entry.get()
    description = description_entry.get()

    if not expense_date or not category or not amount:
        messagebox.showerror(
            "Error",
            "Please fill all required fields"
        )
        return

    try:
        date.fromisoformat(expense_date)
        amount = float(amount)

        if amount <= 0:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "Error",
            "Enter a valid date and positive amount"
        )
        return

    cursor.execute(
        """INSERT INTO expenses
        (expense_date, category, amount, description)
        VALUES (?, ?, ?, ?)""",
        (expense_date, category, amount, description)
    )

    conn.commit()

    messagebox.showinfo(
        "Success",
        "Expense added successfully!"
    )

    amount_entry.delete(0, tk.END)
    description_entry.delete(0, tk.END)

    show_expenses()


# DISPLAY EXPENSES FUNCTION
def show_expenses():

    for item in tree.get_children():
        tree.delete(item)

    cursor.execute("SELECT * FROM expenses")

    records = cursor.fetchall()

    total = 0

    for row in records:

        tree.insert(
            "",
            tk.END,
            values=row
        )

        total += row[3]

    total_label.config(
        text=f"Total Expenses: ₹{total:.2f}"
    )


# DELETE EXPENSE FUNCTION
def delete_expense():

    selected_item = tree.selection()

    if not selected_item:
        messagebox.showwarning(
            "Warning",
            "Please select an expense to delete"
        )
        return

    confirm = messagebox.askyesno(
        "Confirm",
        "Do you want to delete this expense?"
    )

    if confirm:

        item = tree.item(selected_item)

        expense_id = item["values"][0]

        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )

        conn.commit()

        show_expenses()

        messagebox.showinfo(
            "Success",
            "Expense deleted successfully!"
        )


# BUTTON FRAME
button_frame = tk.Frame(root, bg="#f2f2f2")
button_frame.pack(pady=15)


# ADD BUTTON
add_button = tk.Button(
    button_frame,
    text="Add Expense",
    command=add_expense,
    bg="#2e7d32",
    fg="white",
    font=("Arial", 11, "bold"),
    width=15
)

add_button.grid(row=0, column=0, padx=10)


# DELETE BUTTON
delete_button = tk.Button(
    button_frame,
    text="Delete Expense",
    command=delete_expense,
    bg="#c62828",
    fg="white",
    font=("Arial", 11, "bold"),
    width=15
)

delete_button.grid(row=0, column=1, padx=10)


# LOAD EXISTING EXPENSES
show_expenses()


# CLOSE DATABASE SAFELY
def close_application():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_application)


# RUN APPLICATION
root.mainloop()