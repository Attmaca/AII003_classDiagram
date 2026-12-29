import tkinter as tk
from tkinter import messagebox
from student import Student, Course


courses = [
    Course("AII003", "Software Design", 4),
    Course("AII001", "Database Systems", 3),
    Course("AII002", "Software Testing", 3),
]

s1 = Student("20230526", "Ahmet Atmaca", "20230526@std.neu.edu.tr", "Software Engineering")
s1.enroll(courses[0])
s1.enroll(courses[1])
s1.set_gpa(3.45)

s2 = Student("20230458", "xxx", "xxx@std.neu.edu.tr", "Software Engineering")
s2.enroll(courses[0])
s2.set_gpa(3.10)

students = [s1, s2]
current_student = None


def refresh_students():
    student_list.delete(0, tk.END)
    for s in students:
        student_list.insert(tk.END, f"{s.get_student_id()} - {s.get_name()}")


def show_student(event=None):
    global current_student
    sel = student_list.curselection()
    if not sel:
        return
    current_student = students[sel[0]]
    info_label.config(
        text=f"ID: {current_student.get_student_id()} | {current_student.get_name()}\n"
             f"Department: {current_student.get_department()}"
    )
    email_edit.delete(0, tk.END)
    email_edit.insert(0, current_student.get_email())
    gpa_edit.delete(0, tk.END)
    gpa_edit.insert(0, str(current_student.get_gpa()))

    course_list.delete(0, tk.END)
    for c in current_student.get_courses():
        course_list.insert(tk.END, str(c))


def add_student():
    sid = id_in.get().strip()
    name = name_in.get().strip()
    email = email_in.get().strip()
    dept = dept_in.get().strip()

    if not sid or not name or not email or not dept:
        messagebox.showerror("Error", "Fill all fields")
        return

    s = Student(sid, name, email, dept)
    students.append(s)
    refresh_students()

    id_in.delete(0, tk.END)
    name_in.delete(0, tk.END)
    email_in.delete(0, tk.END)
    dept_in.delete(0, tk.END)


def save_changes():
    if not current_student:
        return
    new_email = email_edit.get().strip()
    if new_email:
        current_student.set_email(new_email)
    try:
        gpa = float(gpa_edit.get().strip())
        if 0.0 <= gpa <= 4.0:
            current_student.set_gpa(gpa)
        else:
            messagebox.showerror("Error", "GPA must be between 0.0 and 4.0")
            return
    except ValueError:
        messagebox.showerror("Error", "Enter a valid GPA")
        return
    show_student()


def enroll_course():
    if not current_student:
        return
    chosen = course_var.get()
    for c in courses:
        if str(c) == chosen:
            current_student.enroll(c)
            break
    show_student()


def drop_course():
    if not current_student:
        return
    sel = course_list.curselection()
    if not sel:
        return
    c = current_student.get_courses()[sel[0]]
    current_student.drop(c)
    show_student()


root = tk.Tk()
root.title("Student GUI")
root.geometry("680x440")

left = tk.Frame(root, padx=10, pady=10)
left.pack(side=tk.LEFT, fill=tk.Y)

tk.Label(left, text="Students").pack(anchor="w")
student_list = tk.Listbox(left, width=26, height=10, exportselection=False)
student_list.pack(pady=(2, 10))
student_list.bind("<<ListboxSelect>>", show_student)

tk.Label(left, text="New Student").pack(anchor="w")
tk.Label(left, text="ID").pack(anchor="w")
id_in = tk.Entry(left, width=24)
id_in.pack()
tk.Label(left, text="Name").pack(anchor="w")
name_in = tk.Entry(left, width=24)
name_in.pack()
tk.Label(left, text="Email").pack(anchor="w")
email_in = tk.Entry(left, width=24)
email_in.pack()
tk.Label(left, text="Department").pack(anchor="w")
dept_in = tk.Entry(left, width=24)
dept_in.pack()
tk.Button(left, text="Add Student", command=add_student).pack(pady=6, fill=tk.X)

right = tk.Frame(root, padx=10, pady=10)
right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

info_label = tk.Label(right, text="Select a student", justify="left")
info_label.pack(anchor="w", pady=(0, 8))

edit_row = tk.Frame(right)
edit_row.pack(fill=tk.X, pady=(0, 10))

tk.Label(edit_row, text="Email:").grid(row=0, column=0, sticky="w")
email_edit = tk.Entry(edit_row, width=28)
email_edit.grid(row=0, column=1, padx=5)

tk.Label(edit_row, text="GPA:").grid(row=1, column=0, sticky="w", pady=4)
gpa_edit = tk.Entry(edit_row, width=10)
gpa_edit.grid(row=1, column=1, sticky="w", padx=5, pady=4)

tk.Button(edit_row, text="Update", command=save_changes).grid(row=1, column=2, padx=5)

tk.Label(right, text="Courses").pack(anchor="w")
course_list = tk.Listbox(right, height=8, exportselection=False)
course_list.pack(fill=tk.BOTH, expand=True, pady=(2, 8))

course_row = tk.Frame(right)
course_row.pack(fill=tk.X)

course_var = tk.StringVar(value=str(courses[0]))
tk.OptionMenu(course_row, course_var, *[str(c) for c in courses]).pack(side=tk.LEFT)
tk.Button(course_row, text="Enroll", command=enroll_course).pack(side=tk.LEFT, padx=5)
tk.Button(course_row, text="Drop", command=drop_course).pack(side=tk.LEFT)

refresh_students()
student_list.selection_set(0)
show_student()

root.mainloop()
