import argparse
import os
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

parser = argparse.ArgumentParser(description='Generate an RSA key pair for SecureShare.')
parser.add_argument('--private-key', required=True, help='Path outside the repository')
parser.add_argument('--public-key', default='crypto/public.pem')
args = parser.parse_args()

if os.path.abspath(args.private_key).startswith(os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))):
    raise SystemExit('Refusing to write a private key inside the repository')

os.makedirs(os.path.dirname(os.path.abspath(args.private_key)), exist_ok=True)
os.makedirs(os.path.dirname(os.path.abspath(args.public_key)), exist_ok=True)

# 1. Generate Private Key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

# 2. Save private key outside the repository with owner-only permissions.
with open(args.private_key, "wb") as f:
    f.write(private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))

if os.name != 'nt':
    os.chmod(args.private_key, 0o600)

# 3. Save public key.
with open(args.public_key, "wb") as f:
    f.write(private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))

print(f"Keys generated successfully: {args.private_key} and {args.public_key}")
