from datetime import date

from marshmallow import RAISE, EXCLUDE, Schema, ValidationError, fields, validate, validates


def valid_age(value):
    today = date.today()
    age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
    if not 16 <= age <= 60:
        raise ValidationError("Date of birth must give an age between 16 and 60")


class StrictSchema(Schema):
    class Meta:
        unknown = RAISE


class LoginSchema(StrictSchema):
    email = fields.Email(required=True, error_messages={"invalid": "Enter a valid email address"})
    password = fields.String(required=True, load_only=True)


class ChangePasswordSchema(StrictSchema):
    current_password = fields.String(required=True, load_only=True)
    new_password = fields.String(
        required=True,
        load_only=True,
        validate=validate.Regexp(
            r"^(?=.*[A-Za-z])(?=.*\d).{8,}$",
            error="Password must be 8+ characters with a letter and a number",
        ),
    )


class StudentFields(StrictSchema):
    roll_number = fields.String(
        required=True,
        validate=validate.Regexp(
            r"^[A-Z0-9]{6,15}$",
            error="Roll number must be 6-15 characters (A-Z, 0-9)",
        ),
    )
    first_name = fields.String(
        required=True,
        validate=[
            validate.Length(min=1, max=50, error="Enter a valid name"),
            validate.Regexp(r"^[A-Za-z .'-]+$", error="Enter a valid name"),
        ],
    )
    last_name = fields.String(
        required=True,
        validate=[
            validate.Length(min=1, max=50, error="Enter a valid name"),
            validate.Regexp(r"^[A-Za-z .'-]+$", error="Enter a valid name"),
        ],
    )
    email = fields.Email(required=True, error_messages={"invalid": "Enter a valid email address"})
    dob = fields.Date(required=True, validate=valid_age)
    gender = fields.String(
        required=True,
        validate=validate.OneOf(["male", "female", "other"], error="Select a gender"),
    )
    phone = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Regexp(
            r"^[6-9]\d{9}$",
            error="Enter a 10-digit mobile number",
        ),
    )
    address = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(max=255, error="Address is too long"),
    )
    department_id = fields.Integer(required=True, validate=validate.Range(min=1))
    semester = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=8, error="Semester must be between 1 and 8"),
    )
    admission_year = fields.Integer(
        required=True,
        validate=validate.Range(
            min=2000,
            max=date.today().year,
            error="Enter a valid admission year",
        ),
    )


class StudentCreateSchema(StudentFields):
    pass


class StudentUpdateSchema(StudentFields):
    class Meta:
        unknown = EXCLUDE

    roll_number = fields.String(dump_only=True)


class CourseCreateSchema(StrictSchema):
    code = fields.String(
        required=True,
        validate=validate.Regexp(r"^[A-Za-z]{2,4}\d{3}$", error="Code looks like CS301"),
    )
    title = fields.String(
        required=True,
        validate=validate.Length(min=3, max=100, error="Title must be 3-100 characters"),
    )
    credits = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=6, error="Credits must be between 1 and 6"),
    )
    department_id = fields.Integer(required=True, validate=validate.Range(min=1))
    semester = fields.Integer(required=True, validate=validate.Range(min=1, max=8))
    description = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(max=500),
    )


class CourseUpdateSchema(StrictSchema):
    class Meta:
        unknown = EXCLUDE

    title = fields.String(
        required=True,
        validate=validate.Length(min=3, max=100, error="Title must be 3-100 characters"),
    )
    credits = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=6, error="Credits must be between 1 and 6"),
    )
    department_id = fields.Integer(required=True, validate=validate.Range(min=1))
    semester = fields.Integer(required=True, validate=validate.Range(min=1, max=8))
    description = fields.String(
        allow_none=True,
        load_default=None,
        validate=validate.Length(max=500),
    )


class EnrollmentSchema(StrictSchema):
    student_id = fields.Integer(required=True, validate=validate.Range(min=1))
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))


class AttendanceRecordSchema(StrictSchema):
    student_id = fields.Integer(required=True, validate=validate.Range(min=1))
    status = fields.String(
        required=True,
        validate=validate.OneOf(["present", "absent"]),
    )


class AttendanceSaveSchema(StrictSchema):
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))
    date = fields.Date(required=True)
    records = fields.List(fields.Nested(AttendanceRecordSchema), required=True)

    @validates("date")
    def validate_date(self, value, **kwargs):
        if value > date.today():
            raise ValidationError("Attendance date cannot be in the future")


class MarkRecordSchema(StrictSchema):
    student_id = fields.Integer(required=True, validate=validate.Range(min=1))
    obtained_marks = fields.Float(required=True, validate=validate.Range(min=0))


class MarksSaveSchema(StrictSchema):
    course_id = fields.Integer(required=True, validate=validate.Range(min=1))
    exam_type = fields.String(
        required=True,
        validate=validate.OneOf(["internal_1", "internal_2", "assignment", "final"]),
    )
    max_marks = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=100, error="Max marks must be 1-100"),
    )
    records = fields.List(fields.Nested(MarkRecordSchema), required=True)
