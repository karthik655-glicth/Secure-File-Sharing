import os
import uuid
from werkzeug.utils import secure_filename
from crypto.aes_utils import encrypt_file_data, decrypt_file_data
from crypto.rsa_utils import (
    decrypt_aes_key_with_rsa,
    encrypt_aes_key_with_rsa,
    load_private_key,
    load_public_key,
)
from database.models import FileMetadata, User, db
from flask import current_app


def _resolve_stored_aes_key(stored_key):
    # Backward compatibility: older uploads stored the raw 32-byte AES key directly.
    if len(stored_key) == 32:
        return stored_key

    private_key = load_private_key(current_app.config['PRIVATE_KEY_PATH'])
    return decrypt_aes_key_with_rsa(stored_key, private_key)

# --- UPLOAD LOGIC ---
def save_secure_file(file, username):
    filename = secure_filename(file.filename)
    if not filename:
        return {"msg": "A valid filename is required"}

    file_data = file.read()
    user = User.query.filter_by(username=username).first()
    if not user:
        return {"msg": "User not found"}

    # 1. Encrypt File Data (AES)
    aes_key, encrypted_data = encrypt_file_data(file_data)
    public_key = load_public_key(current_app.config['PUBLIC_KEY_PATH'])
    encrypted_aes_key = encrypt_aes_key_with_rsa(aes_key, public_key)

    # 2. Keep each user's encrypted objects in an isolated directory.  The
    # original filename is metadata only, never part of a filesystem path.
    storage_name = f"{uuid.uuid4().hex}.bin"
    user_directory = os.path.join(current_app.config['UPLOAD_FOLDER'], str(user.id))
    os.makedirs(user_directory, mode=0o700, exist_ok=True)
    file_path = os.path.join(user_directory, storage_name)
    with open(file_path, 'wb') as f:
        f.write(encrypted_data)

    # 3. Store metadata and AES key in MySQL
    new_file = FileMetadata(
        filename=filename,
        storage_name=storage_name,
        encrypted_aes_key=encrypted_aes_key,
        owner_id=user.id
    )
    db.session.add(new_file)

    db.session.commit()

    return {"msg": "File encrypted and saved successfully", "id": new_file.id, "filename": filename}

# --- DOWNLOAD/DECRYPT LOGIC (The missing function) ---
def get_secure_file(file_id, username):
    """Return a file only when the authenticated user owns its metadata."""
    user = User.query.filter_by(username=username).first()
    if not user:
        return None

    file_record = FileMetadata.query.filter_by(id=file_id, owner_id=user.id).first()
    if not file_record:
        return None

    # Legacy rows have no generated storage name.  They are still ownership
    # protected, but new rows always use the isolated path above.
    if file_record.storage_name:
        file_path = os.path.join(
            current_app.config['UPLOAD_FOLDER'], str(user.id), file_record.storage_name
        )
    else:
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file_record.filename)
    if not os.path.exists(file_path):
        return None

    with open(file_path, 'rb') as f:
        encrypted_data = f.read()

    # 3. Decrypt using the stored AES key
    aes_key = _resolve_stored_aes_key(file_record.encrypted_aes_key)
    decrypted_data = decrypt_file_data(aes_key, encrypted_data)
    
    return decrypted_data, file_record.filename
