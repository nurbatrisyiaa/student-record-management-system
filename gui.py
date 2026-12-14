
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import math
from copy import deepcopy

from main import StudentManager


# Application window
root = tk.Tk()
root.title("Student Record Management System")
root.geometry("1100x750")
root.minsize(850, 650)
root.configure(bg="#f1f5f9")


# Load student manager
try:
    manager = StudentManager()

except (OSError, ValueError, KeyError, TypeError):
    messagebox.showerror(
        "Error",
        "Unable to load students.json. "
        "Please check your saved data."
    )
    root.destroy()
    raise SystemExit(1)


# Variables
id_var = tk.StringVar()
name_var = tk.StringVar()
course_var = tk.StringVar()
cgpa_var = tk.StringVar()
status_var = tk.StringVar(value="Active")
search_var = tk.StringVar()

total_var = tk.StringVar(value="0")
active_var = tk.StringVar(value="0")
inactive_var = tk.StringVar(value="0")


# Refresh dashboard
def refresh_dashboard(*args):

    stats = manager.get_statistics()

    total_var.set(str(stats["total"]))
    active_var.set(str(stats["active"]))
    inactive_var.set(str(stats["inactive"]))

    for item in table.get_children():
        table.delete(item)

    keyword = search_var.get().strip().lower()

    for student in manager.get_all_students():

        searchable = (
            student["id"] + " "
            + student["name"] + " "
            + student["course"]
        ).lower()

        if keyword not in searchable:
            continue

        table.insert(
            "",
            "end",
            iid=student["id"],
            values=(
                student["id"],
                student["name"],
                student["course"],
                f"{student['cgpa']:.2f}",
                student["status"]
            ),
            tags=(student["status"],)
        )


# Clear input fields
def clear_fields():

    id_var.set("")
    name_var.set("")
    course_var.set("")
    cgpa_var.set("")
    status_var.set("Active")

    for item in table.selection():
        table.selection_remove(item)


# Validate student information
def get_form_data():

    student_id = id_var.get().strip().upper()
    name = name_var.get().strip()
    course = course_var.get().strip()
    status = status_var.get()

    if not student_id or not name or not course:

        messagebox.showerror(
            "Error",
            "Please complete all required fields."
        )

        return None

    try:

        cgpa = float(cgpa_var.get())

        if not math.isfinite(cgpa) or not 0 <= cgpa <= 4:
            raise ValueError

    except ValueError:

        messagebox.showerror(
            "Error",
            "CGPA must be between 0.00 and 4.00."
        )

        return None

    return (
        student_id,
        name,
        course,
        round(cgpa, 2),
        status
    )


# Safely save changes
def perform_action(action, *args):

    backup = deepcopy(manager.students.table)

    try:
        return action(*args)

    except OSError:

        manager.students.table = backup

        messagebox.showerror(
            "Error",
            "Unable to save student records."
        )

        return None


# Add student
def add_student():

    data = get_form_data()

    if data is None:
        return

    success = perform_action(
        manager.add_student, *data
    )

    if success is True:

        refresh_dashboard()
        clear_fields()

        messagebox.showinfo(
            "Success",
            "Student added successfully!"
        )

    elif success is False:

        messagebox.showerror(
            "Error",
            "Student ID already exists!"
        )


# Display student in form
def display_student(student):

    id_var.set(student["id"])
    name_var.set(student["name"])
    course_var.set(student["course"])
    cgpa_var.set(f"{student['cgpa']:.2f}")
    status_var.set(student["status"])


# Search student using Hash Table
def search_student():

    student_id = id_var.get().strip().upper()

    if not student_id:

        messagebox.showwarning(
            "Warning",
            "Enter a Student ID."
        )

        return

    student = manager.search_student(student_id)

    if student is None:

        messagebox.showerror(
            "Not Found",
            "Student not found!"
        )

        return

    display_student(student)

    search_var.set("")

    table.selection_set(student_id)
    table.see(student_id)


# Select student from table
def select_student(event=None):

    selected = table.selection()

    if not selected:
        return

    student_id = selected[0]

    student = manager.search_student(student_id)

    if student:
        display_student(student)


# Update student
def update_student():

    data = get_form_data()

    if data is None:
        return

    success = perform_action(
        manager.update_student, *data
    )

    if success is True:

        refresh_dashboard()
        clear_fields()

        messagebox.showinfo(
            "Success",
            "Student updated successfully!"
        )

    elif success is False:

        messagebox.showerror(
            "Error",
            "Student ID not found!"
        )


# Delete student
def delete_student():

    student_id = id_var.get().strip().upper()

    student = manager.search_student(student_id)

    if student is None:

        messagebox.showwarning(
            "Warning",
            "Please select a valid student."
        )

        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        f"Delete {student['name']} ({student_id})?"
    )

    if not confirm:
        return

    success = perform_action(
        manager.delete_student,
        student_id
    )

    if success:

        refresh_dashboard()
        clear_fields()

        messagebox.showinfo(
            "Success",
            "Student deleted successfully!"
        )


# Prevent spreadsheet formula interpretation
def safe_csv(value):

    text = str(value)

    if text.lstrip().startswith(
        ("=", "+", "-", "@")
    ):
        return "'" + text

    return text


# Export records to CSV
def export_csv():

    records = manager.get_all_students()

    if not records:

        messagebox.showwarning(
            "Warning",
            "No student records to export."
        )

        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        initialfile="student_records.csv",
        filetypes=[("CSV Files", "*.csv")]
    )

    if not file_path:
        return

    try:

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Student ID",
                "Name",
                "Course",
                "CGPA",
                "Status"
            ])

            for student in records:

                writer.writerow([
                    safe_csv(student["id"]),
                    safe_csv(student["name"]),
                    safe_csv(student["course"]),
                    f"{student['cgpa']:.2f}",
                    student["status"]
                ])

        messagebox.showinfo(
            "Success",
            "Student records exported successfully!"
        )

    except OSError:

        messagebox.showerror(
            "Error",
            "Unable to export CSV file."
        )


# Visual Hash Table Inspector
def show_hash_table():

    window = tk.Toplevel(root)
    window.title("Hash Table Inspector")
    window.geometry("700x550")
    window.configure(bg="#f1f5f9")

    tk.Label(
        window,
        text="HASH TABLE INSPECTOR",
        font=("Arial", 18, "bold"),
        bg="#312e81",
        fg="white"
    ).pack(fill="x", ipady=15)

    hash_table = manager.students

    collisions = sum(
        max(0, len(bucket) - 1)
        for bucket in hash_table.table
    )

    tk.Label(
        window,
        text=(
            f"Total Buckets: {hash_table.size}   |   "
            f"Extra Colliding Records: {collisions}"
        ),
        font=("Arial", 11),
        bg="#f1f5f9"
    ).pack(pady=12)

    frame = ttk.Frame(window)
    frame.pack(fill="both", expand=True, padx=15)

    inspector = ttk.Treeview(
        frame,
        columns=("Bucket", "Records", "Count"),
        show="headings"
    )

    inspector.heading("Bucket", text="Bucket Index")
    inspector.heading("Records", text="Student IDs")
    inspector.heading("Count", text="Count")

    inspector.column("Bucket", width=100)
    inspector.column("Records", width=420)
    inspector.column("Count", width=70)

    scrollbar = ttk.Scrollbar(
        frame,
        orient="vertical",
        command=inspector.yview
    )

    inspector.configure(
        yscrollcommand=scrollbar.set
    )

    scrollbar.pack(side="right", fill="y")
    inspector.pack(fill="both", expand=True)

    for index, bucket in enumerate(hash_table.table):

        keys = "  ->  ".join(
            key for key, value in bucket
        )

        inspector.insert(
            "",
            "end",
            values=(
                index,
                keys if keys else "Empty",
                len(bucket)
            ),
            tags=(
                "collision" if len(bucket) > 1
                else "normal",
            )
        )

    inspector.tag_configure(
        "collision",
        background="#fef3c7"
    )

    tk.Label(
        window,
        text="Yellow rows indicate hash collisions.",
        bg="#f1f5f9",
        fg="#92400e"
    ).pack(pady=10)

    ttk.Button(
        window,
        text="Close",
        command=window.destroy
    ).pack(pady=10)


# Application header
header = tk.Frame(root, bg="#312e81")
header.pack(fill="x")

tk.Label(
    header,
    text="STUDENT RECORD MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#312e81",
    fg="white"
).pack(pady=(15, 3))

tk.Label(
    header,
    text="Student Administration Dashboard",
    font=("Arial", 11),
    bg="#312e81",
    fg="#c7d2fe"
).pack(pady=(0, 15))


# Statistics dashboard
summary = tk.Frame(root, bg="#f1f5f9")
summary.pack(fill="x", padx=15, pady=12)


def create_card(title, variable, color):

    card = tk.Frame(
        summary,
        bg=color,
        padx=15,
        pady=12
    )

    card.pack(
        side="left",
        expand=True,
        fill="both",
        padx=5
    )

    tk.Label(
        card,
        text=title,
        bg=color,
        fg="white",
        font=("Arial", 11)
    ).pack()

    tk.Label(
        card,
        textvariable=variable,
        bg=color,
        fg="white",
        font=("Arial", 25, "bold")
    ).pack(pady=3)


create_card(
    "Total Students",
    total_var,
    "#4f46e5"
)

create_card(
    "Active Students",
    active_var,
    "#15803d"
)

create_card(
    "Inactive Students",
    inactive_var,
    "#64748b"
)


# Student information form
form = ttk.LabelFrame(
    root,
    text="Student Information",
    padding=12
)

form.pack(fill="x", padx=20, pady=5)

form.columnconfigure(1, weight=1)
form.columnconfigure(3, weight=1)


def create_entry(label, variable, row, column):

    ttk.Label(
        form,
        text=label
    ).grid(
        row=row,
        column=column,
        padx=5,
        pady=6,
        sticky="w"
    )

    ttk.Entry(
        form,
        textvariable=variable
    ).grid(
        row=row,
        column=column + 1,
        padx=5,
        pady=6,
        sticky="ew"
    )


create_entry("Student ID", id_var, 0, 0)
create_entry("Full Name", name_var, 0, 2)
create_entry("Course", course_var, 1, 0)
create_entry("CGPA", cgpa_var, 1, 2)

ttk.Label(
    form,
    text="Status"
).grid(
    row=2,
    column=0,
    padx=5,
    pady=6,
    sticky="w"
)

ttk.Combobox(
    form,
    textvariable=status_var,
    values=["Active", "Inactive"],
    state="readonly"
).grid(
    row=2,
    column=1,
    padx=5,
    pady=6,
    sticky="ew"
)


# Action buttons
buttons = tk.Frame(root, bg="#f1f5f9")
buttons.pack(fill="x", padx=20, pady=8)


def action_button(text, command, color):

    tk.Button(
        buttons,
        text=text,
        command=command,
        bg=color,
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat"
    ).pack(
        side="left",
        expand=True,
        fill="x",
        padx=3,
        ipady=7
    )


action_button(
    "Add Student",
    add_student,
    "#15803d"
)

action_button(
    "Search ID",
    search_student,
    "#4f46e5"
)

action_button(
    "Update Student",
    update_student,
    "#2563eb"
)

action_button(
    "Delete Student",
    delete_student,
    "#dc2626"
)

action_button(
    "Clear Fields",
    clear_fields,
    "#64748b"
)


# Live search bar
search_frame = ttk.Frame(root)
search_frame.pack(fill="x", padx=20, pady=5)

ttk.Label(
    search_frame,
    text="Search Records:"
).pack(side="left", padx=(0, 10))

ttk.Entry(
    search_frame,
    textvariable=search_var
).pack(side="left", fill="x", expand=True)


# Student records table
history = ttk.LabelFrame(
    root,
    text="Student Records",
    padding=8
)

history.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=5
)

columns = (
    "ID",
    "Name",
    "Course",
    "CGPA",
    "Status"
)

table = ttk.Treeview(
    history,
    columns=columns,
    show="headings",
    selectmode="browse"
)

widths = [100, 210, 270, 80, 100]

for column, width in zip(columns, widths):

    table.heading(column, text=column)

    table.column(
        column,
        width=width,
        minwidth=60,
        anchor="center"
    )

table.tag_configure(
    "Active",
    foreground="#15803d"
)

table.tag_configure(
    "Inactive",
    foreground="#64748b"
)

scrollbar = ttk.Scrollbar(
    history,
    orient="vertical",
    command=table.yview
)

table.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.pack(side="right", fill="y")
table.pack(fill="both", expand=True)

table.bind(
    "<<TreeviewSelect>>",
    select_student
)

search_var.trace_add(
    "write",
    refresh_dashboard
)


# Additional tools
tools = ttk.Frame(root)
tools.pack(fill="x", padx=20, pady=8)

ttk.Button(
    tools,
    text="Export CSV",
    command=export_csv
).pack(side="left", padx=5)

ttk.Button(
    tools,
    text="Hash Table Inspector",
    command=show_hash_table
).pack(side="left", padx=5)


# Footer
tk.Label(
    root,
    text="Student Record Management System | Version 1.0",
    bg="#f1f5f9",
    fg="#64748b",
    font=("Arial", 10)
).pack(pady=(0, 8))


# Load existing records
refresh_dashboard()

# Run application
root.mainloop()
