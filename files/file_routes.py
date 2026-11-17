from flask import Blueprint, request, send_file, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from files.file_service import save_secure_file, get_secure_file
from logs.logger import log_event
from database.models import FileMetadata, User
import io

file_bp = Blueprint('files', __name__)

@file_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload():
    username = get_jwt_identity()
    if 'file' not in request.files:
        log_event(username, 'File Upload', 'FAILED')
        return jsonify({"msg": "No file"}), 400
    
    file = request.files['file']
    result = save_secure_file(file, username)
    status = 'SUCCESS' if result.get('filename') else 'FAILED'
    log_event(username, f"File Upload: {file.filename}", status)
    return jsonify(result), 200 if status == 'SUCCESS' else 400

@file_bp.route('/download/<int:file_id>', methods=['GET'])
@jwt_required()
def download(file_id):
    username = get_jwt_identity()
    secure_file = get_secure_file(file_id, username)
    if secure_file is None:
        log_event(username, f"File Download: {file_id}", 'FAILED')
        return jsonify({"msg": "File not found"}), 404

    decrypted_data, filename = secure_file

    log_event(username, f"File Download: {filename}", 'SUCCESS')
    return send_file(
        io.BytesIO(decrypted_data),
        download_name=filename,
        as_attachment=True
    )

@file_bp.route('/list', methods=['GET'])
@jwt_required()
def list_files():
    username = get_jwt_identity()
    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify([])
    files = FileMetadata.query.filter_by(owner_id=user.id).order_by(FileMetadata.upload_date.desc()).all()
    log_event(username, 'File List Viewed', 'SUCCESS')
    return jsonify([{"id": f.id, "filename": f.filename, "date": f.upload_date} for f in files])
