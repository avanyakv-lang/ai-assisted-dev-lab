from flask import Blueprint

from app.services.dashboard_service import dashboard_stats
from app.utils.responses import success
from app.utils.security import role_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("/stats")
@role_required("admin")
def stats():
    return success(dashboard_stats())
