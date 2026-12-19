from app.utils.errors import BadRequestError


def pagination_args(args):
    try:
        page = int(args.get("page", 1))
        per_page = int(args.get("per_page", 10))
    except (TypeError, ValueError):
        raise BadRequestError("Invalid pagination", {"page": "Page values must be integers"})
    if page < 1:
        raise BadRequestError("Invalid pagination", {"page": "Page must be at least 1"})
    if per_page < 1 or per_page > 50:
        raise BadRequestError(
            "Invalid pagination",
            {"per_page": "Per-page must be between 1 and 50"},
        )
    return page, per_page
