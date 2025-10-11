from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..extensions import db
from ..models import Task, Project

bp = Blueprint('tasks', __name__, url_prefix='/tasks')


@bp.route('/', methods=['GET'])
@jwt_required()
def get_tasks():
    user_id = get_jwt_identity()
    tasks = Task.query.join(Project).filter(Project.owner_id == user_id).all()
    return jsonify([t.to_dict() for t in tasks]), 200


@bp.route('/', methods=['POST'])
@jwt_required()
def create_task():
    data = request.get_json() or {}
    user_id = get_jwt_identity()

    title = data.get('title')
    project_id = data.get('project_id')

    if not title or not project_id:
        return jsonify({"msg": "title and project_id are required"}), 400

    project = Project.query.filter_by(id=project_id, owner_id=user_id).first()
    if not project:
        return jsonify({"msg": "Invalid project"}), 404

    task = Task(
        title=title,
        description=data.get('description', ''),
        due_date=data.get('due_date'),
        project_id=project.id,
        assigned_to=data.get('assigned_to'),
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.join(Project).filter(Task.id == task_id, Project.owner_id == user_id).first()
    if not task:
        return jsonify({"msg": "Task not found"}), 404

    data = request.get_json() or {}
    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    task.status = data.get('status', task.status)
    db.session.commit()
    return jsonify(task.to_dict()), 200


@bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.join(Project).filter(Task.id == task_id, Project.owner_id == user_id).first()
    if not task:
        return jsonify({"msg": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()
    return jsonify({"msg": "Task deleted"}), 200
