from flask import Blueprint, request

from app.schemas import MarksSaveSchema
from app.services.mark_service import get_marks_roster, parse_marks_query, save_marks
from app.utils.responses import success
from app.utils.security import role_required

mark_bp = Blueprint("marks", __name__)


@mark_bp.get("")
@role_required("admin")
def roster():
    return success(get_marks_roster(parse_marks_query(request.args)))


@mark_bp.put("")
@role_required("admin")
def save():
    data = MarksSaveSchema().load(request.get_json())
    return success(save_marks(data))
