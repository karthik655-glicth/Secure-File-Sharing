# SecureShare

SecureShare is a Flask API and small web interface for authenticated, encrypted file storage. Files are encrypted with a fresh AES key; that AES key is wrapped using the server's RSA public key. A user can list and download only files they own.

## Security properties

- JWT-protected upload, list, and download endpoints.
- Ownership is enforced in both the file list query and the download lookup.
- Every upload receives a server-generated UUID storage name and is placed in a directory scoped to its owner. Client filenames are metadata only.
- Encrypted payloads and runtime uploads live outside source control by default.
- The RSA private key is external to the repository. On POSIX systems the application rejects private-key files readable by group or others.

## Prerequisites

- Python 3.10+
- MySQL 8+ (or a compatible MySQL server)
- An RSA key pair owned by the account that runs the application

## Setup

1. Create and activate a virtual environment, then install dependencies:

   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate        # Windows PowerShell
   pip install -r requirements.txt
   ```

2. Create a database and a least-privileged database user. Copy `.env.example` to `.env`, supply the database values, and set a long, random `JWT_SECRET_KEY`.

3. Generate a new key pair. The private key path must be outside this checkout:

   ```bash
   python crypto/generate_keys.py --private-key C:\\secure-share-secrets\\private.pem --public-key crypto/public.pem
   ```

   On Linux/macOS, protect it with `chmod 600 /secure/path/private.pem`. On Windows, restrict the file ACL to the account running the service. Set `PRIVATE_KEY_PATH` in `.env` to that private-key path.

4. Start the service:

   ```bash
   python app.py
   ```

   The API listens on `http://127.0.0.1:5000`. Tables are created at startup. Existing installations get the nullable `storage_name` column automatically; old files remain readable for their owner, while every new file uses isolated UUID storage.

## API quick reference

All `/files` endpoints require `Authorization: Bearer <access_token>`.

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/auth/register` | Register with JSON `username` and `password`. |
| `POST` | `/auth/login` | Receive an access token. |
| `POST` | `/files/upload` | Upload multipart form field `file`. |
| `GET` | `/files/list` | List only the caller's files. |
| `GET` | `/files/download/<file_id>` | Download only a file owned by the caller. |

## Secret-response checklist

If a secret was ever committed, assume it is compromised: rotate the database password and JWT secret, generate a replacement private key if applicable, revoke old access, and remove the secret from all Git history before publishing. `.env`, private keys, runtime uploads, and Python cache files are intentionally ignored.

## Development notes

The included Postman collection can be used to exercise the authentication and file endpoints. Do not run Flask's debug server in production; deploy behind a production WSGI server and store secrets in a secret manager or protected environment variables.
