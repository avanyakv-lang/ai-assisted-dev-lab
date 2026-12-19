def register_blueprints(app):
    from app.routes.attendance_routes import attendance_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.course_routes import course_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.department_routes import department_bp
    from app.routes.enrollment_routes import enrollment_bp
    from app.routes.mark_routes import mark_bp
    from app.routes.me_routes import me_bp
    from app.routes.student_routes import student_bp

    for blueprint, prefix in (
        (auth_bp, "/api/v1/auth"),
        (department_bp, "/api/v1/departments"),
        (student_bp, "/api/v1/students"),
        (course_bp, "/api/v1/courses"),
        (enrollment_bp, "/api/v1/enrollments"),
        (attendance_bp, "/api/v1/attendance"),
        (mark_bp, "/api/v1/marks"),
        (me_bp, "/api/v1/me"),
        (dashboard_bp, "/api/v1/dashboard"),
    ):
        app.register_blueprint(blueprint, url_prefix=prefix)