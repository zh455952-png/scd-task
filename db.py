import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc


server = r'localhost\SQLEXPRESS01'
database = 'master'   # change to your DB
driver = '{ODBC Driver 17 for SQL Server}'

conn = pyodbc.connect(
    f"Driver={driver};"
    f"Server={server};"
    f"Database={database};"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()


cursor.execute("""
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='Student')
CREATE TABLE Student (
    StudentID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(100),
    LastName NVARCHAR(100),
    Age INT,
    Grade NVARCHAR(20)
)
""")
conn.commit()



def load_data():
    for row in tree.get_children():
        tree.delete(row)

    cursor.execute("SELECT * FROM Student")
    rows = cursor.fetchall()

    for row in rows:
        tree.insert("", tk.END, values=row)


def add_student():
    fn = entry_fn.get()
    ln = entry_ln.get()
    age = entry_age.get()
    grade = entry_grade.get()

    if fn == "" or ln == "" or age == "" or grade == "":
        messagebox.showwarning("Missing Data", "Please enter all fields.")
        return

    cursor.execute(
        "INSERT INTO Student (FirstName, LastName, Age, Grade) VALUES (?, ?, ?, ?)",
        (fn, ln, age, grade)
    )
    conn.commit()

    messagebox.showinfo("Success", "Student added successfully.")
    load_data()
    clear_entries()


def update_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No Selection", "Select a student to update.")
        return

    student_id = tree.item(selected)['values'][0]

    fn = entry_fn.get()
    ln = entry_ln.get()
    age = entry_age.get()
    grade = entry_grade.get()

    cursor.execute("""
        UPDATE Student 
        SET FirstName=?, LastName=?, Age=?, Grade=? 
        WHERE StudentID=?
    """, (fn, ln, age, grade, student_id))

    conn.commit()
    messagebox.showinfo("Updated", "Student updated successfully.")
    load_data()
    clear_entries()


def delete_student():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("No Selection", "Select a student to delete.")
        return

    student_id = tree.item(selected)['values'][0]

    cursor.execute("DELETE FROM Student WHERE StudentID=?", student_id)
    conn.commit()

    messagebox.showinfo("Deleted", "Student removed successfully.")
    load_data()
    clear_entries()


def clear_entries():
    entry_fn.delete(0, tk.END)
    entry_ln.delete(0, tk.END)
    entry_age.delete(0, tk.END)
    entry_grade.delete(0, tk.END)


def fill_entries(event):
    selected = tree.selection()
    if not selected:
        return

    values = tree.item(selected)['values']
    entry_fn.delete(0, tk.END)
    entry_ln.delete(0, tk.END)
    entry_age.delete(0, tk.END)
    entry_grade.delete(0, tk.END)

    entry_fn.insert(0, values[1])
    entry_ln.insert(0, values[2])
    entry_age.insert(0, values[3])
    entry_grade.insert(0, values[4])



root = tk.Tk()
root.title("Student Management System")
root.geometry("700x500")


tk.Label(root, text="First Name").grid(row=0, column=0)
entry_fn = tk.Entry(root)
entry_fn.grid(row=0, column=1)

tk.Label(root, text="Last Name").grid(row=1, column=0)
entry_ln = tk.Entry(root)
entry_ln.grid(row=1, column=1)

tk.Label(root, text="Age").grid(row=2, column=0)
entry_age = tk.Entry(root)
entry_age.grid(row=2, column=1)

tk.Label(root, text="Grade").grid(row=3, column=0)
entry_grade = tk.Entry(root)
entry_grade.grid(row=3, column=1)


tk.Button(root, text="Add", width=12, command=add_student).grid(row=0, column=2, padx=10)
tk.Button(root, text="Update", width=12, command=update_student).grid(row=1, column=2)
tk.Button(root, text="Delete", width=12, command=delete_student).grid(row=2, column=2)
tk.Button(root, text="Clear", width=12, command=clear_entries).grid(row=3, column=2)


columns = ("StudentID", "FirstName", "LastName", "Age", "Grade")
tree = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100)

tree.grid(row=5, column=0, columnspan=3, padx=10, pady=20)

tree.bind("<<TreeviewSelect>>", fill_entries)


load_data()

root.mainloop()
