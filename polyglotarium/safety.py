"""Small, explicit safety helpers used by the local runtime.

These checks reduce accidental disclosure; they are not an operating-system
sandbox and should never be described as one.
"""
from __future__ import annotations

import re
from pathlib import PurePath
from typing import Any

_SECRET_ASSIGNMENT = re.compile(
    r"(?im)(\b(?:[A-Z0-9_]*(?:API_KEY|ACCESS_TOKEN|AUTH_TOKEN|PASSWORD|PASSWD|SECRET|PRIVATE_KEY|CLIENT_SECRET)[A-Z0-9_]*)\b\s*[:=]\s*)([^\s,;]+)"
)
_BEARER = re.compile(r"(?i)(\bBearer\s+)[A-Za-z0-9._~+/=-]{8,}")
_TOKEN_PREFIX = re.compile(
    r"\b(?:sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"glpat-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|npm_[A-Za-z0-9]{20,}|"
    r"ya29\.[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16})\b"
)
_PRIVATE_KEY = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----.*?-----END (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    re.S,
)


def redact_sensitive(value: Any) -> Any:
    """Return a recursively redacted copy suitable for logs and model history."""
    if isinstance(value, str):
        value = _PRIVATE_KEY.sub("[REDACTED PRIVATE KEY]", value)
        value = _SECRET_ASSIGNMENT.sub(r"\1[REDACTED]", value)
        value = _BEARER.sub(r"\1[REDACTED]", value)
        return _TOKEN_PREFIX.sub("[REDACTED TOKEN]", value)
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if re.search(r"(?i)(?:api.?key|access.?token|auth.?token|password|passwd|secret|private.?key)", str(key)):
                result[key] = "[REDACTED]" if item not in (None, "") else item
            else:
                result[key] = redact_sensitive(item)
        return result
    if isinstance(value, list):
        return [redact_sensitive(item) for item in value]
    if isinstance(value, tuple):
        return [redact_sensitive(item) for item in value]
    return value


_SAFE_ENV = {".env.example", ".env.sample", ".env.template", ".env.dist", ".env.defaults"}
_SECRET_NAMES = {
    ".env", ".netrc", ".npmrc", ".pypirc", ".yarnrc.yml", "pip.conf",
    "credentials", "credentials.json", "secrets.json",
    "service-account.json", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
    "authorized_keys", "known_hosts", "master.key",
}
_SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
_SECRET_DIRS = {".ssh", ".aws", ".azure", ".gnupg", ".kube", ".docker"}


def is_sensitive_path(path: str | PurePath) -> bool:
    """Identify common credential stores and private-key files by path/name."""
    parts = [part.lower() for part in PurePath(str(path)).parts]
    if any(part == ".git" for part in parts):
        return True
    if any(part in _SECRET_DIRS for part in parts):
        return True
    if any(parts[i] == ".config" and parts[i + 1] in {"gcloud", "gh", "huggingface", "rclone"}
           for i in range(len(parts) - 1)):
        return True
    name = parts[-1] if parts else ""
    if name in _SAFE_ENV:
        return False
    if name in _SECRET_NAMES or name.startswith(".env.") and name not in _SAFE_ENV:
        return True
    return any(name.endswith(suffix) for suffix in _SECRET_SUFFIXES)
