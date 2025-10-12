# from flask import Blueprint, jsonify
# from flask_jwt_extended import jwt_required
# from app.models import db, Task, Project

# bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")

# @bp.route("/stats", methods=["GET"])
# @jwt_required()
# def get_dashboard_stats():
#     """Return summarized dashboard statistics."""

#     total_tasks = Task.query.count()
#     completed_tasks = Task.query.filter_by(status="done").count()
#     pending_tasks = Task.query.filter_by(status="pending").count()
#     in_progress_tasks = Task.query.filter_by(status="in-progress").count()

#     # Calculate percentage completion
#     progress = 0
#     if total_tasks > 0:
#         progress = round((completed_tasks / total_tasks) * 100, 2)

#     # Tasks by priority
#     priorities = db.session.query(Task.priority, db.func.count(Task.id)).group_by(Task.priority).all()
#     priority_summary = {priority: count for priority, count in priorities}

#     # Tasks per project
#     projects = db.session.query(Project.name, db.func.count(Task.id)) \
#         .join(Task, Project.id == Task.project_id) \
#         .group_by(Project.name).all()
#     project_summary = {project: count for project, count in projects}

#     return jsonify({
#         "total_tasks": total_tasks,
#         "completed_tasks": completed_tasks,
#         "pending_tasks": pending_tasks,
#         "in_progress_tasks": in_progress_tasks,
#         "progress_percent": progress,
#         "priority_summary": priority_summary,
#         "project_summary": project_summary
#     }), 200




# # File: app/api/dashboard.py
# from flask import Blueprint, jsonify
# from flask_jwt_extended import jwt_required, get_jwt_identity
# from datetime import date
# from app.models import db, Task, Project, User

# bp = Blueprint("dashboard", __name__)

# @bp.route("/stats", methods=["GET"])
# @jwt_required()
# def get_dashboard_stats():
#     """Return enhanced dashboard statistics."""
#     current_user_id = get_jwt_identity()
#     current_user = User.query.get(current_user_id)

#     # Admins see all data, members see only assigned or owned data
#     if current_user.role == "admin":
#         tasks_query = Task.query
#         projects_query = Project.query
#     else:
#         tasks_query = Task.query.filter(
#             (Task.assigned_to == current_user_id) |
#             (Task.project.has(owner_id=current_user_id))
#         )
#         projects_query = Project.query.filter_by(owner_id=current_user_id)

#     total_tasks = tasks_query.count()
#     completed_tasks = tasks_query.filter_by(status="done").count()
#     pending_tasks = tasks_query.filter_by(status="pending").count()
#     in_progress_tasks = tasks_query.filter_by(status="in-progress").count()

#     # Overdue tasks
#     today = date.today()
#     overdue_tasks = tasks_query.filter(Task.due_date < today, Task.status != "done").count()

#     # Completion %
#     progress = round((completed_tasks / total_tasks) * 100, 2) if total_tasks else 0

#     # Priority summary (if you have priority field uncommented in models)
#     try:
#         priorities = db.session.query(Task.priority, db.func.count(Task.id)) \
#             .group_by(Task.priority).all()
#         priority_summary = {p: c for p, c in priorities}
#     except Exception:
#         priority_summary = {}

#     # Project summary
#     projects = projects_query.all()
#     project_summary = {
#         p.name: len(p.tasks) for p in projects
#     }

#     # Tasks per user
#     task_per_user = db.session.query(User.full_name, db.func.count(Task.id)) \
#         .join(Task, User.id == Task.assigned_to) \
#         .group_by(User.full_name).all()
#     assigned_summary = {user: count for user, count in task_per_user}

#     return jsonify({
#         "user": current_user.full_name,
#         "role": current_user.role,
#         "total_tasks": total_tasks,
#         "completed_tasks": completed_tasks,
#         "pending_tasks": pending_tasks,
#         "in_progress_tasks": in_progress_tasks,
#         "overdue_tasks": overdue_tasks,
#         "progress_percent": progress,
#         "priority_summary": priority_summary,
#         "project_summary": project_summary,
#         "assigned_summary": assigned_summary
#     }), 200




# File: app/api/dashboard.py
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date
from sqlalchemy import or_, func
from app.extensions import db
from app.models import Task, Project, User

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")

@bp.route("/stats", methods=["GET"])
@jwt_required()
def get_dashboard_stats():
    """Return enhanced dashboard statistics."""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"error": "User not found"}), 404

    # Admins see all data, members see only assigned or owned data
    if getattr(current_user, "role", "member") == "admin":
        tasks_query = Task.query
        projects_query = Project.query
    else:
        tasks_query = Task.query.filter(
            or_(
                Task.assigned_to == current_user_id,
                Task.project.has(owner_id=current_user_id)
            )
        )
        projects_query = Project.query.filter_by(owner_id=current_user_id)

    # Basic task stats
    total_tasks = tasks_query.count()
    completed_tasks = tasks_query.filter_by(status="done").count()
    pending_tasks = tasks_query.filter_by(status="pending").count()
    in_progress_tasks = tasks_query.filter_by(status="in-progress").count()

    # Overdue tasks
    today = date.today()
    overdue_tasks = tasks_query.filter(Task.due_date < today, Task.status != "done").count()

    # Completion rate
    progress = round((completed_tasks / total_tasks) * 100, 2) if total_tasks else 0

    # Priority summary (if the Task model has `priority`)
    try:
        priorities = (
            db.session.query(Task.priority, func.count(Task.id))
            .group_by(Task.priority)
            .all()
        )
        priority_summary = {p or "unknown": c for p, c in priorities}
    except Exception:
        priority_summary = {}

    # Project summary
    projects = projects_query.all()
    project_summary = {
        p.name: len(p.tasks) for p in projects
    }

    # Tasks per user summary
    task_per_user = (
        db.session.query(User.full_name, func.count(Task.id))
        .join(Task, User.id == Task.assigned_to)
        .group_by(User.full_name)
        .all()
    )
    assigned_summary = {user: count for user, count in task_per_user}

    return jsonify({
        "user": current_user.full_name,
        "role": getattr(current_user, "role", "member"),
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "overdue_tasks": overdue_tasks,
        "progress_percent": progress,
        "priority_summary": priority_summary,
        "project_summary": project_summary,
        "assigned_summary": assigned_summary
    }), 200
