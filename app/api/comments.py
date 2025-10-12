# File: app/api/comments.py
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import Comment, Task, User

bp = Blueprint("comments", __name__, url_prefix="/comments")

@bp.route("/task/<int:task_id>", methods=["GET"])
@jwt_required()
def get_comments_for_task(task_id):
    """Fetch all comments for a given task."""
    comments = Comment.query.filter_by(task_id=task_id).order_by(Comment.created_at.desc()).all()
    return jsonify([c.to_dict() for c in comments]), 200


@bp.route("/task/<int:task_id>", methods=["POST"])
@jwt_required()
def add_comment(task_id):
    """Add a comment to a task."""
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    content = data.get("content", "").strip()

    if not content:
        return jsonify({"error": "Comment content cannot be empty"}), 400

    task = Task.query.get(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    comment = Comment(content=content, user_id=user_id, task_id=task_id)
    db.session.add(comment)
    db.session.commit()

    return jsonify(comment.to_dict()), 201


# @bp.route("/<int:comment_id>", methods=["PUT"])
# @jwt_required()
# def update_comment(comment_id):
#     """Edit a comment (only by the comment owner)."""
#     user_id = get_jwt_identity()
#     comment = Comment.query.get(comment_id)

#     if not comment:
#         return jsonify({"error": "Comment not found"}), 404
#     if comment.user_id != user_id:
#         return jsonify({"error": "Not authorized"}), 403

#     data = request.get_json() or {}
#     new_content = data.get("content", "").strip()
#     if not new_content:
#         return jsonify({"error": "Content cannot be empty"}), 400

#     comment.content = new_content
#     db.session.commit()
#     return jsonify(comment.to_dict()), 200
@bp.route("/<int:comment_id>", methods=["PUT"])
@jwt_required()
def update_comment(comment_id):
    """Edit a comment (only by the comment owner)."""
    user_id = get_jwt_identity()
    comment = Comment.query.get(comment_id)

    if not comment:
        return jsonify({"error": "Comment not found"}), 404
    if comment.user_id != user_id:
        return jsonify({"error": "Not authorized"}), 403

    data = request.get_json() or {}
    new_content = data.get("content", "").strip()
    if not new_content:
        return jsonify({"error": "Content cannot be empty"}), 400

    comment.content = new_content
    db.session.commit()
    return jsonify(comment.to_dict()), 200



@bp.route("/<int:comment_id>", methods=["DELETE"])
@jwt_required()
def delete_comment(comment_id):
    """Delete a comment (only by the owner or admin)."""
    user_id = get_jwt_identity()
    comment = Comment.query.get(comment_id)
    user = User.query.get(user_id)

    if not comment:
        return jsonify({"error": "Comment not found"}), 404

    if comment.user_id != user_id and user.role != "admin":
        return jsonify({"error": "Not authorized"}), 403

    db.session.delete(comment)
    db.session.commit()
    return jsonify({"message": "Comment deleted successfully"}), 200

