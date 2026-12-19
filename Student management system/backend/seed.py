import random
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Attendance, Course, Department, Enrollment, Mark, Student, User

app = create_app()

DEPARTMENTS = [
    ("CSE", "Computer Science and Engineering"),
    ("ISE", "Information Science and Engineering"),
    ("ECE", "Electronics and Communication"),
    ("ME", "Mechanical"),
    ("CE", "Civil"),
]

NAMES = [
    ("Asha", "Rao"), ("Ravi", "Kumar"), ("Meera", "Nair"), ("Arjun", "Shah"),
    ("Ananya", "Das"), ("Kiran", "Patel"), ("Diya", "Iyer"), ("Vikram", "Joshi"),
    ("Sana", "Khan"), ("Rohan", "Menon"), ("Ishita", "Ghosh"), ("Dev", "Reddy"),
    ("Priya", "Bose"), ("Kabir", "Sinha"), ("Nisha", "Verma"), ("Aditya", "Rao"),
    ("Tara", "Pillai"), ("Neel", "Kapoor"), ("Maya", "Kulkarni"), ("Ishan", "Rana"),
    ("Sara", "Thomas"), ("Om", "Bhat"), ("Leela", "Mishra"), ("Aarav", "Jain"),
    ("Riya", "Sen"), ("Neil", "Dutta"), ("Anika", "Roy"), ("Samar", "Gupta"),
    ("Kavya", "Nanda"), ("Zoya", "Ali"),
]

COURSES = [
    ("CS301", "Data Structures", 4, "CSE", 3),
    ("CS302", "Database Systems", 4, "CSE", 3),
    ("IS201", "Web Development", 3, "ISE", 2),
    ("IS302", "Software Engineering", 3, "ISE", 3),
    ("EC201", "Digital Electronics", 4, "ECE", 2),
    ("EC301", "Signals and Systems", 3, "ECE", 3),
    ("ME201", "Engineering Mechanics", 3, "ME", 2),
    ("ME301", "Thermodynamics", 4, "ME", 3),
    ("CE201", "Surveying", 3, "CE", 2),
    ("CE301", "Structural Analysis", 4, "CE", 3),
]


def recent_weekdays(count):
    days = []
    current = date.today()
    while len(days) < count:
        if current.weekday() < 5:
            days.append(current)
        current -= timedelta(days=1)
    return list(reversed(days))


def seed_database():
    random.seed(42)
    db.drop_all()
    db.create_all()
    departments = {
        code: Department(code=code, name=name)
        for code, name in DEPARTMENTS
    }
    db.session.add_all(departments.values())
    admin = User(
        email="admin@sms.test",
        password_hash=generate_password_hash("Admin@123"),
        role="admin",
        display_name="Admin",
    )
    db.session.add(admin)
    db.session.flush()
    students = []
    for index, (first_name, last_name) in enumerate(NAMES, start=1):
        dept_code, prefix = DEPARTMENTS[(index - 1) % len(DEPARTMENTS)][0], None
        prefix = {"CSE": "CS", "ISE": "IS", "ECE": "EC", "ME": "ME", "CE": "CE"}[dept_code]
        email = f"{first_name.lower()}.{last_name.lower()}@sms.test"
        user = User(
            email=email,
            password_hash=generate_password_hash("Student@123"),
            role="student",
            display_name=f"{first_name} {last_name}",
            is_active=index not in (29, 30),
        )
        student = Student(
            user=user,
            roll_number=f"{prefix}24{index:02d}",
            first_name=first_name,
            last_name=last_name,
            dob=date(2005, 1 + (index - 1) % 12, 1 + (index - 1) % 27),
            gender=("female", "male", "other")[(index - 1) % 3],
            phone=f"9{index % 10}{index:08d}",
            address=f"{index} College Road, Bengaluru",
            department=departments[dept_code],
            semester=1 + (index - 1) % 6,
            admission_year=2024,
            status="inactive" if index in (29, 30) else "active",
        )
        students.append(student)
        db.session.add(student)
    courses = []
    for code, title, credits, dept_code, semester in COURSES:
        course = Course(
            code=code,
            title=title,
            credits=credits,
            semester=semester,
            department=departments[dept_code],
            description=f"Introduction to {title.lower()}.",
        )
        courses.append(course)
        db.session.add(course)
    db.session.flush()
    days = recent_weekdays(12)
    active_students = [student for student in students if student.status == "active"]
    for student in active_students:
        dept_courses = [course for course in courses if course.department_id == student.department_id]
        chosen = random.sample(dept_courses, min(2, len(dept_courses)))
        other_courses = [course for course in courses if course not in chosen]
        chosen.extend(random.sample(other_courses, min(1, len(other_courses))))
        for course in chosen:
            enrollment = Enrollment(student=student, course=course)
            db.session.add(enrollment)
            db.session.flush()
            for day_index, class_date in enumerate(days):
                is_low_attendance = student.id % 5 == 0
                absent = (
                    day_index % 2 == 0
                    if is_low_attendance
                    else (day_index + student.id) % 7 == 0
                )
                db.session.add(Attendance(
                    enrollment_id=enrollment.id,
                    date=class_date,
                    status="absent" if absent else "present",
                ))
            db.session.add(Mark(
                enrollment_id=enrollment.id,
                exam_type="internal_1",
                max_marks=25,
                obtained_marks=Decimal_score(student.id, course.id, 25),
            ))
            if (student.id + course.id) % 2 == 0:
                db.session.add(Mark(
                    enrollment_id=enrollment.id,
                    exam_type="internal_2",
                    max_marks=25,
                    obtained_marks=Decimal_score(student.id + course.id, student.id, 25),
                ))
    db.session.commit()


def Decimal_score(first, second, maximum):
    return ((first * 7 + second * 3) % maximum) + 1


if __name__ == "__main__":
    with app.app_context():
        seed_database()
        print("Seeded 5 departments, 1 admin, 30 students, 10 courses and demo records.")
