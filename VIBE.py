#Sarah Evans
#CSI261
#Wk10 VIBE Coding

import csv
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path


DATA_FILE = Path(__file__).with_name("student_grades.txt")
SECTION_LINE = "#" * 72
MESSAGE_LINE = "-" * 72


def print_section(title: str) -> None:
    print(f"\n{SECTION_LINE}\n# {title}\n{SECTION_LINE}")


def print_message(message: str) -> None:
    print(f"\n{MESSAGE_LINE}\n{message}\n{MESSAGE_LINE}")


@dataclass
class Student:
    name: str
    student_id: str
    test_1: float
    test_2: float
    test_3: float
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        self.calculate_average_and_grade()

    def calculate_average_and_grade(self) -> None:
        self.average = (self.test_1 + self.test_2 + self.test_3) / 3
        if self.average >= 90:
            self.grade = "A"
        elif self.average >= 80:
            self.grade = "B"
        elif self.average >= 70:
            self.grade = "C"
        elif self.average >= 60:
            self.grade = "D"
        else:
            self.grade = "F"

    def update_scores(self, scores: tuple[float, float, float]) -> None:
        self.test_1, self.test_2, self.test_3 = scores
        self.calculate_average_and_grade()


def prompt_score(test_number: int) -> float:
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print_message("Please enter a numeric score.")
            continue

        if 0 <= score <= 100:
            return score
        print_message("Score must be between 0 and 100.")


def prompt_scores() -> tuple[float, float, float]:
    return prompt_score(1), prompt_score(2), prompt_score(3)


def save_students(students: dict[str, Student], file_path: Path = DATA_FILE) -> None:
    try:
        with file_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="|")
            ordered_students = sorted(
                students.values(), key=lambda item: item.name.lower()
            )
            for student in ordered_students:
                writer.writerow(
                    (
                        student.name,
                        student.student_id,
                        f"{student.test_1:.2f}",
                        f"{student.test_2:.2f}",
                        f"{student.test_3:.2f}",
                        f"{student.average:.2f}",
                        student.grade,
                    )
                )
    except (OSError, UnicodeError, csv.Error) as error:
        print_message(f"Could not save student records: {error}")


def load_students(file_path: Path = DATA_FILE) -> dict[str, Student]:
    students: dict[str, Student] = {}
    try:
        with file_path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter="|")
            for line_number, row in enumerate(reader, start=1):
                if len(row) != 7:
                    print_message(f"Skipping invalid record on line {line_number}.")
                    continue
                (
                    name,
                    student_id,
                    test_1_text,
                    test_2_text,
                    test_3_text,
                    average_text,
                    grade_text,
                ) = row
                student_id = student_id.strip().upper()
                try:
                    test_1, test_2, test_3 = (
                        float(test_1_text),
                        float(test_2_text),
                        float(test_3_text),
                    )
                    saved_average = float(average_text)
                except ValueError:
                    print_message(f"Skipping invalid score data on line {line_number}.")
                    continue

                scores = (test_1, test_2, test_3)
                if (
                    not name.strip()
                    or not student_id
                    or student_id in students
                    or any(not 0 <= score <= 100 for score in scores)
                    or not 0 <= saved_average <= 100
                ):
                    print_message(f"Skipping invalid record on line {line_number}.")
                    continue

                student = Student(name.strip(), student_id, *scores)
                if (
                    f"{student.average:.2f}" != f"{saved_average:.2f}"
                    or grade_text != student.grade
                ):
                    print_message(
                        f"Recalculated average and grade for line {line_number}."
                    )
                students[student_id] = student
    except FileNotFoundError:
        return students
    except (OSError, UnicodeError, csv.Error) as error:
        print_message(f"Could not load student records: {error}")

    return students


def add_student(students: dict[str, Student]) -> None:
    print_section("ADD STUDENT")
    student_id = input("Enter student ID: ").strip().upper()
    if not student_id:
        print_message("Student ID cannot be blank.")
        return
    if student_id in students:
        print_message("That student ID already exists.")
        return

    name = input("Enter student name: ").strip()
    if not name:
        print_message("Student name cannot be blank.")
        return

    scores = prompt_scores()
    students[student_id] = Student(name, student_id, *scores)
    print_message(f"Student added: {name} (ID: {student_id}).")
    save_students(students)


def find_student(students: dict[str, Student]) -> Student | None:
    student_id = input("Enter student ID: ").strip().upper()
    student = students.get(student_id)
    if student is None:
        print_message("Student not found.")
    return student


def record_score(students: dict[str, Student]) -> None:
    print_section("UPDATE TEST SCORES")
    student = find_student(students)
    if student is None:
        return

    student.update_scores(prompt_scores())
    print_message(f"Test scores updated for {student.name}.")
    save_students(students)


def search_student_by_name(students: dict[str, Student]) -> None:
    print_section("SEARCH STUDENTS")
    name = input("Enter all or part of the student's name: ").strip().casefold()
    if not name:
        print_message("Name search cannot be blank.")
        return
    matches = [
        student
        for student in students.values()
        if name in student.name.casefold()
    ]
    if matches:
        display_students({student.student_id: student for student in matches})
    else:
        print_message("No matching students found.")


def display_student(student: Student) -> None:
    print(
        f"{student.name:<24} {student.student_id:<12} "
        f"{student.test_1:<8.2f} {student.test_2:<8.2f} "
        f"{student.test_3:<8.2f} {student.average:<8.2f} {student.grade}"
    )


def display_students(students: dict[str, Student]) -> None:
    if not students:
        print_message("There are no student records to display.")
        return

    print_section("STUDENT RECORDS")
    print(
        f"{'Name':<24} {'Student ID':<12} {'Test 1':<8} {'Test 2':<8} "
        f"{'Test 3':<8} {'Average':<8} Grade"
    )
    print("-" * 86)
    for student in sorted(students.values(), key=lambda item: item.name.lower()):
        display_student(student)
    print("-" * 86)


def display_class_statistics(students: dict[str, Student]) -> None:
    if not students:
        print_message("No student records are available for class statistics.")
        return

    print_section("CLASS STATISTICS")
    highest = max(students.values(), key=lambda student: student.average)
    lowest = min(students.values(), key=lambda student: student.average)
    class_average = sum(student.average for student in students.values()) / len(students)
    print(f"Highest average: {highest.average:.2f} ({highest.name})")
    print(f"Lowest average:  {lowest.average:.2f} ({lowest.name})")
    print(f"Class average:   {class_average:.2f}")
    print(MESSAGE_LINE)


def delete_student(students: dict[str, Student]) -> None:
    print_section("REMOVE STUDENT")
    student = find_student(students)
    if student is None:
        return

    del students[student.student_id]
    print_message(f"Student removed: {student.name} (ID: {student.student_id}).")
    save_students(students)


def read_menu_choice() -> str:
    prompt = "Choose 1-6, or press ESC to exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip().upper()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setcbreak(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)

    print(choice if choice != "\x1b" else "ESC")
    return choice.upper()


def main() -> None:
    students = load_students()
    print_section("STUDENT GRADEBOOK")
    print_message(f"Loaded {len(students)} student record(s).")
    menu = (
        "1. Add a student (repeat to enter multiple students)\n"
        "2. Update test scores\n"
        "3. View all students\n"
        "4. Class statistics\n"
        "5. Search student by name\n"
        "6. Remove student"
    )

    while True:
        print_section("MAIN MENU")
        print(menu)
        print(MESSAGE_LINE)
        choice = read_menu_choice()
        if choice in ("\x1b", "ESC"):
            save_students(students)
            print_message("Goodbye!")
            break

        if choice == "1":
            add_student(students)
        elif choice == "2":
            record_score(students)
        elif choice == "3":
            display_students(students)
        elif choice == "4":
            display_class_statistics(students)
        elif choice == "5":
            search_student_by_name(students)
        elif choice == "6":
            delete_student(students)
        else:
            print_message("Choose a number from 1 to 6, or press ESC to exit.")


if __name__ == "__main__":
    main()
