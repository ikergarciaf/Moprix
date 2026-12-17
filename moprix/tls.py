"""TLS / certificate inspection."""

from __future__ import annotations

import os
import socket
import ssl
import tempfile
from datetime import datetime, timezone

WEAK_PROTOCOLS = {"SSLv2", "SSLv3", "TLSv1", "TLSv1.1"}
WEAK_CIPHER_MARKERS = ("RC4", "3DES", "NULL", "EXPORT", "MD5")


def _flatten(name_tuples) -> dict:
    return {k: v for rdn in name_tuples for (k, v) in rdn}


def evaluate(info: dict) -> list[dict]:
    """Pure function: turn collected TLS info into findings. Easy to unit test."""
    findings = []
    days = info.get("days_left")
    if days is not None:
        if days < 0:
            findings.append({"severity": "high", "issue": f"Certificate expired {-days} days ago."})
        elif days < 15:
            findings.append({"severity": "medium", "issue": f"Certificate expires in {days} days."})
    if info.get("protocol") in WEAK_PROTOCOLS:
        findings.append({"severity": "high", "issue": f"Weak protocol negotiated: {info['protocol']}."})
    if info.get("self_signed"):
        findings.append({"severity": "medium", "issue": "Certificate is self-signed."})
    elif info.get("trusted") is False:
        findings.append({"severity": "medium",
                         "issue": f"Certificate not trusted: {info.get('trust_error', 'unknown reason')}."})
    cipher = info.get("cipher") or ""
    if any(bad in cipher for bad in WEAK_CIPHER_MARKERS):
        findings.append({"severity": "high", "issue": f"Weak cipher suite: {cipher}."})
    return findings


def _verified_cert(host: str, port: int, timeout: float):
    """Try a fully verified handshake. Returns (cert_dict | None, error_message | None)."""
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((host, port), timeout=timeout) as raw:
            with ctx.wrap_socket(raw, server_hostname=host) as tls:
                return tls.getpeercert(), None
    except ssl.SSLCertVerificationError as exc:
        return None, exc.verify_message
    except (OSError, ssl.SSLError) as exc:
        return None, str(exc)


def _decode_der(der: bytes) -> dict | None:
    """Decode an untrusted certificate with the stdlib's helper (no extra dependencies).

    Python only exposes parsed fields for *verified* certs, so for self-signed or expired
    ones we fall back to the private `_test_decode_cert`. CI runs on several Python
    versions to catch any change in it.
    """
    pem = ssl.DER_cert_to_PEM_cert(der)
    path = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as fh:
            fh.write(pem)
            path = fh.name
        return ssl._ssl._test_decode_cert(path)  # type: ignore[attr-defined]
    except Exception:
        return None
    finally:
        if path:
            os.unlink(path)


def inspect(host: str, port: int = 443, timeout: float = 5.0) -> dict:
    """Connect and collect certificate + negotiated protocol info.

    The inspection handshake does not verify the certificate, so expired or self-signed
    certificates can still be examined; a second, verified handshake reports whether the
    certificate would be trusted by a normal client.
    """
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with socket.create_connection((host, port), timeout=timeout) as raw:
            with ctx.wrap_socket(raw, server_hostname=host) as tls:
                der = tls.getpeercert(binary_form=True)
                cipher = tls.cipher()
                protocol = tls.version()
    except (OSError, ssl.SSLError) as exc:
        return {"host": host, "port": port, "error": str(exc)}

    info: dict = {"host": host, "port": port, "protocol": protocol,
                  "cipher": cipher[0] if cipher else None}

    verified, trust_error = _verified_cert(host, port, timeout)
    info["trusted"] = verified is not None
    if trust_error:
        info["trust_error"] = trust_error

    cert = verified or _decode_der(der)
    if cert:
        subject, issuer = _flatten(cert.get("subject", ())), _flatten(cert.get("issuer", ()))
        not_after = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), timezone.utc)
        info.update({
            "subject": subject.get("commonName"),
            "issuer": issuer.get("organizationName") or issuer.get("commonName"),
            "not_after": not_after.isoformat(),
            "days_left": (not_after - datetime.now(timezone.utc)).days,
            "self_signed": bool(subject) and subject == issuer,
            "san": [v for (k, v) in cert.get("subjectAltName", ()) if k == "DNS"],
        })
    info["findings"] = evaluate(info)
    return info
