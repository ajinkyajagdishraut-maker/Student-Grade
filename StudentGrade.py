import json


def average_to_grade(average):
    """Convert a numeric average (0-100) into a letter grade."""
    if average is None:
        return "N/A"
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, student_id, name, marks=None):
        self.student_id = str(student_id).strip()
        self.name = name.strip()
        if not self.student_id or not self.name:
            raise ValueError("Student ID and name cannot be empty.")
        # Dict mapping subject name -> list of numeric scores
        self.marks = {}
        if marks:
            for subject, scores in marks.items():
                for score in scores:
                    self.add_mark(subject, score)

    def add_mark(self, subject, score):
        subject = subject.strip()
        if not subject:
            raise ValueError("Subject name cannot be empty.")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            raise ValueError("Mark must be a number.")
        if not 0 <= score <= 100:
            raise ValueError("Mark must be between 0 and 100.")
        self.marks.setdefault(subject, []).append(float(score))

    def average(self):
        all_scores = [score for scores in self.marks.values() for score in scores]
        if not all_scores:
            return None
        return round(sum(all_scores) / len(all_scores), 2)

    def grade(self):
        return average_to_grade(self.average())

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "name": self.name,
            "marks": self.marks,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            marks=data.get("marks", {}),
        )


class Course:
    def __init__(self, code, name, students=None):
        self.code = code.strip()
        self.name = name.strip()
        if not self.code or not self.name:
            raise ValueError("Course code and name cannot be empty.")
        self.students = {}
        if students:
            for student in students:
                self.add_student(student)

    def add_student(self, student):
        if student.student_id in self.students:
            raise ValueError(f"Student ID '{student.student_id}' already exists.")
        self.students[student.student_id] = student

    def get_student(self, student_id):
        return self.students.get(str(student_id).strip())

    def add_mark(self, student_id, subject, score):
        student = self.get_student(student_id)
        if student is None:
            raise KeyError(f"Student ID '{student_id}' not found.")
        student.add_mark(subject, score)

    def course_average(self):
        averages = [
            s.average() for s in self.students.values() if s.average() is not None
        ]
        if not averages:
            return None
        return round(sum(averages) / len(averages), 2)

    def to_dict(self):
        return {
            "code": self.code,
            "name": self.name,
            "students": [s.to_dict() for s in self.students.values()],
        }

    @classmethod
    def from_dict(cls, data):
        students = [Student.from_dict(item) for item in data.get("students", [])]
        return cls(code=data["code"], name=data["name"], students=students)

    def save_to_json(self, filepath):
        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(self.to_dict(), file, indent=2)

    @classmethod
    def load_from_json(cls, filepath):
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
        return cls.from_dict(data)


def print_report(course):
    print(f"\n=== {course.code}: {course.name} ===")
    for student in course.students.values():
        avg = student.average()
        avg_text = f"{avg:.2f}" if avg is not None else "N/A"
        print(f"{student.student_id} | {student.name:<18} | Avg: {avg_text:<6} | Grade: {student.grade()}")
    overall = course.course_average()
    overall_text = f"{overall:.2f} ({average_to_grade(overall)})" if overall is not None else "N/A"
    print(f"Course Average: {overall_text}")


if __name__ == "__main__":
    data_file = "gradebook.json"
    try:
        course = Course.load_from_json(data_file)
        print(f"Loaded {len(course.students)} student(s) from {data_file}.")
    except FileNotFoundError:
        course = Course("CS101", "Intro to Python")
        s1 = Student("S001", "Aarav Mehta")
        s1.add_mark("Quiz 1", 88)
        s1.add_mark("Lab 1", 94)
        course.add_student(s1)
        course.save_to_json(data_file)
        print(f"Created sample grade book and saved to {data_file}.")
    print_report(course)