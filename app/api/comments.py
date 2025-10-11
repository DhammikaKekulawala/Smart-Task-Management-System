from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..extensions import db
from ..models import Comment, Task, Project

bp = Blueprint('comments', __name__, url_prefix='/comments')


@bp.route('/<int:task_id>', methods=['GET'])
@jwt_required()
def get_comments(task_id):
    user_id = get_jwt_identity()
    task = Task.query.join(Project).filter(Task.id == task_id, Project.owner_id == user_id).first()
    if not task:
        return jsonify({"msg": "Task not found"}), 404

    comments = Comment.query.filter_by(task_id=task.id).order_by(Comment.created_at.desc()).all()
    return jsonify([c.to_dict() for c in comments]), 200


@bp.route('/<int:task_id>', methods=['POST'])
@jwt_required()
def add_comment(task_id):
    user_id = get_jwt_identity()
    data = request.get_json() or {}

    task = Task.query.get(task_id)
    if not task:
        return jsonify({"msg": "Task not found"}), 404

    content = data.get('content')
    if not content:
        return jsonify({"msg": "Comment content is required"}), 400

    comment = Comment(content=content, user_id=user_id, task_id=task.id)
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment.to_dict()), 201


@bp.route('/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    user_id = get_jwt_identity()
    comment = Comment.query.get(comment_id)
    if not comment:
        return jsonify({"msg": "Comment not found"}), 404
    if comment.user_id != user_id:
        return jsonify({"msg": "Not authorized"}), 403

    db.session.delete(comment)
    db.session.commit()
    return jsonify({"msg": "Comment deleted"}), 200
