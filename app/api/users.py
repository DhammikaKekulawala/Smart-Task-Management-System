from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import User
from ..utils.decorators import admin_required

bp = Blueprint('users', __name__, url_prefix='/users')

@bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "user not found"}), 404
    return jsonify(user.to_dict()), 200

@bp.route("/", methods=["GET"])
@jwt_required()
@admin_required
def get_all_users():
    """Admins can list all users"""
    users = User.query.all()
    return jsonify([u.to_dict() for u in users]), 200
