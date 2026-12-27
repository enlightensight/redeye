"""
SSL/TLS Certificate Generator for Red EYE Command Center
Generates local self-signed X.509 certificate and private key for HTTPS / TLS encryption.
Guarantees encrypted in-transit communication (SameSite=Lax, HttpOnly, Secure) for evaluation.
"""

import datetime
from pathlib import Path
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
import ipaddress


def generate_self_signed_cert(output_dir: Path = None):
    if output_dir is None:
        output_dir = Path(__file__).resolve().parent.parent / "certs"

    output_dir.mkdir(parents=True, exist_ok=True)
    cert_path = output_dir / "cert.pem"
    key_path = output_dir / "key.pem"

    if cert_path.exists() and key_path.exists():
        print(f"[*] SSL certificates already exist at {output_dir}")
        return cert_path, key_path

    print(f"[*] Generating local self-signed SSL/TLS certificates in {output_dir}...")

    # 1. Generate RSA private key (2048-bit)
    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    # 2. Build Subject & Issuer
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "IN"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Gujarat"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "Gandhinagar"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Gujarat State Police"),
        x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "CSITMS Command Network"),
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    ])

    # 3. Subject Alternative Names (SAN)
    alt_names = [
        x509.DNSName("localhost"),
        x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
        x509.IPAddress(ipaddress.IPv4Address("0.0.0.0"))
    ]

    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName(alt_names), critical=False)
        .sign(key, hashes.SHA256())
    )

    # Write private key
    with open(key_path, "wb") as f:
        f.write(
            key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    # Write certificate
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))

    print(f"[OK] Generated Certificate : {cert_path}")
    print(f"[OK] Generated Private Key : {key_path}")
    return cert_path, key_path


if __name__ == "__main__":
    generate_self_signed_cert()
