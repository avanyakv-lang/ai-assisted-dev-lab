class AppError(Exception):
    status_code = 500
    code = "SERVER_ERROR"

    def __init__(self, message, details=None):
        super().__init__(message)
        self.message = message
        self.details = details


class NotFoundError(AppError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(AppError):
    status_code = 409
    code = "CONFLICT"


class ForbiddenError(AppError):
    status_code = 403
    code = "FORBIDDEN"


class UnauthenticatedError(AppError):
    status_code = 401
    code = "UNAUTHENTICATED"


class BadRequestError(AppError):
    status_code = 400
    code = "BAD_REQUEST"


class ValidationFailed(AppError):
    status_code = 422
    code = "VALIDATION_ERROR"
