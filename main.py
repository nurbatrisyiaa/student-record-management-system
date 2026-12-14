
import json
import sys
import math
from pathlib import Path


# Data file location
if getattr(sys, "frozen", False):
    FILE_NAME = Path(sys.executable).with_name("students.json")
else:
    FILE_NAME = Path(__file__).with_name("students.json")


# Custom Hash Table
class HashTable:

    def __init__(self, size=10):
        self.size = size
        self.table = [[] for _ in range(size)]

    # Hash function
    def hash_function(self, key):
        return sum(ord(char) for char in key) % self.size

    # Insert or update record
    def insert(self, key, value):

        index = self.hash_function(key)
        bucket = self.table[index]

        for i, (existing_key, _) in enumerate(bucket):

            if existing_key == key:
                bucket[i] = (key, value)
                return

        bucket.append((key, value))

    # Search record
    def search(self, key):

        index = self.hash_function(key)

        for existing_key, value in self.table[index]:

            if existing_key == key:
                return value

        return None

    # Delete record
    def delete(self, key):

        index = self.hash_function(key)
        bucket = self.table[index]

        for i, (existing_key, _) in enumerate(bucket):

            if existing_key == key:
                bucket.pop(i)
                return True

        return False

    # Retrieve all records
    def get_all(self):

        records = []

        for bucket in self.table:

            for key, value in bucket:
                records.append(value)

        return records


# Student Management System
class StudentManager:

    def __init__(self):
        self.students = HashTable()
        self.load_data()

    # Load saved data
    def load_data(self):

        if FILE_NAME.exists():

            with open(
                FILE_NAME, "r", encoding="utf-8"
            ) as file:

                records = json.load(file)

                for student in records:

                    self.students.insert(
                        student["id"],
                        student
                    )

    # Save data permanently
    def save_data(self):

        temp_file = FILE_NAME.with_suffix(".tmp")

        with open(
            temp_file, "w", encoding="utf-8"
        ) as file:

            json.dump(
                self.students.get_all(),
                file,
                indent=4,
                ensure_ascii=False
            )

        temp_file.replace(FILE_NAME)

    # Add student
    def add_student(
        self, student_id, name, course, cgpa, status
    ):

        student_id = student_id.strip().upper()

        if self.students.search(student_id) is not None:
            return False

        student = {
            "id": student_id,
            "name": name,
            "course": course,
            "cgpa": cgpa,
            "status": status
        }

        self.students.insert(student_id, student)
        self.save_data()

        return True

    # Search student
    def search_student(self, student_id):

        return self.students.search(
            student_id.strip().upper()
        )

    # Update student
    def update_student(
        self, student_id, name, course, cgpa, status
    ):

        student_id = student_id.strip().upper()

        if self.students.search(student_id) is None:
            return False

        student = {
            "id": student_id,
            "name": name,
            "course": course,
            "cgpa": cgpa,
            "status": status
        }

        self.students.insert(student_id, student)
        self.save_data()

        return True

    # Delete student
    def delete_student(self, student_id):

        if self.students.delete(
            student_id.strip().upper()
        ):

            self.save_data()
            return True

        return False

    # Retrieve all students
    def get_all_students(self):

        return sorted(
            self.students.get_all(),
            key=lambda student: student["id"]
        )

    # Student statistics
    def get_statistics(self):

        records = self.get_all_students()

        active = sum(
            1 for student in records
            if student["status"] == "Active"
        )

        return {
            "total": len(records),
            "active": active,
            "inactive": len(records) - active
        }


# Validate required text
def get_text(prompt):

    while True:

        value = input(prompt).strip()

        if value:
            return value

        print("This field cannot be empty.")


# Validate CGPA
def get_cgpa():

    while True:

        try:

            cgpa = float(input("Enter CGPA: "))

            if math.isfinite(cgpa) and 0 <= cgpa <= 4:
                return round(cgpa, 2)

            print("CGPA must be between 0 and 4.")

        except ValueError:

            print("Please enter a valid number.")


# Student status
def get_status():

    while True:

        print("1. Active")
        print("2. Inactive")

        choice = input("Select status: ").strip()

        if choice == "1":
            return "Active"

        elif choice == "2":
            return "Inactive"

        print("Invalid choice!")


# Display student information
def display_student(student):

    print("\n------------------------------")
    print(f"Student ID: {student['id']}")
    print(f"Name: {student['name']}")
    print(f"Course: {student['course']}")
    print(f"CGPA: {student['cgpa']:.2f}")
    print(f"Status: {student['status']}")
    print("------------------------------")


# Terminal application
def main():

    manager = StudentManager()

    while True:

        print("\n===== STUDENT RECORD SYSTEM =====")
        print("1. Add Student")
        print("2. Search Student")
        print("3. Update Student")
        print("4. Delete Student")
        print("5. View All Students")
        print("6. View Statistics")
        print("7. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":

            student_id = get_text(
                "Enter student ID: "
            ).upper()

            if manager.search_student(student_id):

                print("Student ID already exists!")
                continue

            name = get_text("Enter student name: ")
            course = get_text("Enter course: ")
            cgpa = get_cgpa()
            status = get_status()

            manager.add_student(
                student_id,
                name,
                course,
                cgpa,
                status
            )

            print("Student added successfully!")

        elif choice == "2":

            student_id = input(
                "Enter student ID: "
            )

            student = manager.search_student(
                student_id
            )

            if student:

                display_student(student)

            else:

                print("Student not found!")

        elif choice == "3":

            student_id = input(
                "Enter student ID: "
            )

            student = manager.search_student(
                student_id
            )

            if student is None:

                print("Student not found!")
                continue

            display_student(student)

            name = get_text("Enter new name: ")
            course = get_text("Enter new course: ")
            cgpa = get_cgpa()
            status = get_status()

            manager.update_student(
                student_id,
                name,
                course,
                cgpa,
                status
            )

            print("Student updated successfully!")

        elif choice == "4":

            student_id = input(
                "Enter student ID: "
            )

            student = manager.search_student(
                student_id
            )

            if student is None:

                print("Student not found!")
                continue

            display_student(student)

            confirm = input(
                "Confirm deletion (y/n): "
            ).strip().lower()

            if confirm == "y":

                manager.delete_student(student_id)
                print("Student deleted successfully!")

            else:

                print("Deletion cancelled.")

        elif choice == "5":

            records = manager.get_all_students()

            if not records:

                print("No student records found.")

            else:

                for student in records:

                    display_student(student)

        elif choice == "6":

            stats = manager.get_statistics()

            print("\n===== STUDENT STATISTICS =====")
            print(f"Total Students: {stats['total']}")
            print(f"Active Students: {stats['active']}")
            print(f"Inactive Students: {stats['inactive']}")

        elif choice == "7":

            print("Thank you!")
            break

        else:

            print("Invalid choice!")


# Prevent terminal menu from running
# when imported into gui.py
if __name__ == "__main__":
    main()
