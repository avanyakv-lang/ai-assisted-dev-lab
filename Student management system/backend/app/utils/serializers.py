from datetime import timezone


def department_data(department):
    return {
        "id": department.id,
        "code": department.code,
        "name": department.name,
    }


def timestamp_data(value):
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat().replace("+00:00", "Z")


def student_data(student):
    return {
        "id": student.id,
        "roll_number": student.roll_number,
        "first_name": student.first_name,
        "last_name": student.last_name,
        "email": student.user.email,
        "dob": student.dob.isoformat(),
        "gender": student.gender,
        "phone": student.phone,
        "address": student.address,
        "department": department_data(student.department),
        "semester": student.semester,
        "admission_year": student.admission_year,
        "status": student.status,
        "created_at": timestamp_data(student.created_at),
    }


def course_data(course, include_count=False):
    data = {
        "id": course.id,
        "code": course.code,
        "title": course.title,
        "credits": course.credits,
        "semester": course.semester,
        "description": course.description,
        "department": department_data(course.department),
    }
    if include_count:
        data["enrollment_count"] = len(course.enrollments)
    return data


def compact_course_data(course):
    return {"id": course.id, "code": course.code, "title": course.title}


def attendance_summary(enrollment):
    rows = enrollment.attendance
    classes_held = len(rows)
    present = sum(row.status == "present" for row in rows)
    raw_percentage = present / classes_held * 100 if classes_held else None
    percentage = round(raw_percentage, 1) if raw_percentage is not None else None
    return {
        "course": compact_course_data(enrollment.course),
        "classes_held": classes_held,
        "present": present,
        "percentage": percentage,
        "is_low": raw_percentage is not None and raw_percentage < 75,
    }


def marks_summary(enrollment):
    marks_by_type = {mark.exam_type: mark for mark in enrollment.marks}
    marks = {
        exam_type: (
            {
                "obtained": float(marks_by_type[exam_type].obtained_marks),
                "max": marks_by_type[exam_type].max_marks,
            }
            if exam_type in marks_by_type
            else None
        )
        for exam_type in ("internal_1", "internal_2", "assignment", "final")
    }
    entered = list(marks_by_type.values())
    if entered:
        total_obtained = sum(float(mark.obtained_marks) for mark in entered)
        total_max = sum(mark.max_marks for mark in entered)
        raw_percentage = total_obtained / total_max * 100
        percentage = round(raw_percentage, 1)
        grade, points = grade_for_percentage(raw_percentage)
    else:
        percentage = grade = points = None
    return {
        "course": compact_course_data(enrollment.course),
        "marks": marks,
        "percentage": percentage,
        "grade": grade,
        "grade_points": points,
    }


def grade_for_percentage(percentage):
    for minimum, grade, points in (
        (90, "O", 10),
        (80, "A+", 9),
        (70, "A", 8),
        (60, "B+", 7),
        (50, "B", 6),
        (40, "C", 5),
    ):
        if percentage >= minimum:
            return grade, points
    return "F", 0
