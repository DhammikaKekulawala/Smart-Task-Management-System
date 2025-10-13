import os
from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
from ..models import db, FileAttachment, Task

bp = Blueprint("files", __name__, url_prefix="/files")

def allowed_file(filename):
    return "." in filename and \
        filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]

@bp.route("/upload/<int:task_id>", methods=["POST"])
@jwt_required()
def upload_file(task_id):
    if "file" not in request.files:
        return jsonify({"msg": "No file part"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"msg": "No selected file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"msg": "File type not allowed"}), 400

    filename = secure_filename(file.filename)
    upload_path = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_path, exist_ok=True)

    file_path = os.path.join(upload_path, filename)
    file.save(file_path)

    file_url = f"/files/download/{filename}"
    attachment = FileAttachment(filename=filename, file_url=file_url, task_id=task_id)
    db.session.add(attachment)
    db.session.commit()

    return jsonify(attachment.to_dict()), 201


@bp.route("/download/<filename>", methods=["GET"])
def download_file(filename):
    """Serve file by filename."""
    upload_path = current_app.config["UPLOAD_FOLDER"]
    return send_from_directory(upload_path, filename)
