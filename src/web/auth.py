"""
RBAC Authentication & Signed Session Token Manager for SENTINEL-AI SOC Console.
Roles:
  - engineer : Full read/write access (firewall unblock/block, whitelist, policy hot-reload)
  - analyst  : Read-only SOC monitoring (dashboards, live telemetry, Wazuh SIEM viewer)
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Dict, Optional, Tuple


PBKDF2_ITERATIONS = 120_000
SESSION_TTL_SECONDS = 8 * 3600  # 8 hours


def hash_password(password: str, salt_hex: Optional[str] = None) -> str:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algo, iters_s, salt_hex, expected_hex = stored_hash.split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iters_s),
        )
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


class AuthStore:
    def __init__(self, users_file: str):
        self.users_file = users_file
        self._secret_key: bytes = self._load_or_create_secret()
        self.users: Dict[str, dict] = self._load_or_init_users()

    def _load_or_create_secret(self) -> bytes:
        env_secret = os.environ.get("SENTINEL_SESSION_SECRET", "").strip()
        if env_secret:
            return env_secret.encode("utf-8")
        secret_path = os.path.join(os.path.dirname(self.users_file), ".web_session_secret")
        try:
            if os.path.exists(secret_path):
                with open(secret_path, "r", encoding="utf-8") as f:
                    raw = f.read().strip()
                if len(raw) >= 32:
                    return raw.encode("utf-8")
            os.makedirs(os.path.dirname(secret_path), exist_ok=True)
            generated = secrets.token_hex(32)
            with open(secret_path, "w", encoding="utf-8") as f:
                f.write(generated)
            try:
                os.chmod(secret_path, 0o600)
            except OSError:
                pass
            return generated.encode("utf-8")
        except OSError:
            return secrets.token_hex(32).encode("utf-8")

    def _load_or_init_users(self) -> Dict[str, dict]:
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict) and data:
                    return data
            except Exception:
                pass

        eng_pass = os.environ.get("SENTINEL_ADMIN_PASS", "sentinel-admin")
        ana_pass = os.environ.get("SENTINEL_ANALYST_PASS", "sentinel-analyst")
        defaults = {
            "admin": {
                "username": "admin",
                "display_name": "Güvenlik Mühendisi",
                "role": "engineer",
                "password_hash": hash_password(eng_pass),
            },
            "analyst": {
                "username": "analyst",
                "display_name": "SOC Analisti",
                "role": "analyst",
                "password_hash": hash_password(ana_pass),
            },
        }
        self._save_users(defaults)
        return defaults

    def _save_users(self, users: Dict[str, dict]):
        try:
            os.makedirs(os.path.dirname(self.users_file), exist_ok=True)
            with open(self.users_file, "w", encoding="utf-8") as f:
                json.dump(users, f, indent=2, ensure_ascii=False)
            try:
                os.chmod(self.users_file, 0o600)
            except OSError:
                pass
        except OSError:
            pass

    def set_password(self, username: str, new_password: str, role: Optional[str] = None) -> bool:
        uname = username.strip().lower()
        if not uname or len(new_password) < 6:
            return False
        existing = self.users.get(uname, {
            "username": uname,
            "display_name": uname,
            "role": role or "analyst",
        })
        if role:
            existing["role"] = role
        existing["password_hash"] = hash_password(new_password)
        self.users[uname] = existing
        self._save_users(self.users)
        return True

    def authenticate(self, username: str, password: str) -> Optional[dict]:
        uname = (username or "").strip().lower()
        rec = self.users.get(uname)
        if not rec:
            return None
        if not verify_password(password or "", rec.get("password_hash", "")):
            return None
        return {
            "username": rec["username"],
            "display_name": rec.get("display_name", rec["username"]),
            "role": rec.get("role", "analyst"),
        }

    def issue_token(self, user_info: dict) -> str:
        payload = {
            "u": user_info["username"],
            "d": user_info.get("display_name", user_info["username"]),
            "r": user_info.get("role", "analyst"),
            "exp": int(time.time()) + SESSION_TTL_SECONDS,
        }
        raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        b64 = base64.urlsafe_b64encode(raw).decode("ascii")
        sig = hmac.new(self._secret_key, b64.encode("ascii"), hashlib.sha256).hexdigest()
        return f"{b64}.{sig}"

    def verify_token(self, token: str) -> Optional[dict]:
        if not token or "." not in token:
            return None
        try:
            b64, sig = token.rsplit(".", 1)
            expected = hmac.new(self._secret_key, b64.encode("ascii"), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig, expected):
                return None
            payload = json.loads(base64.urlsafe_b64decode(b64.encode("ascii")).decode("utf-8"))
            if int(payload.get("exp", 0)) < int(time.time()):
                return None
            return {
                "username": payload["u"],
                "display_name": payload.get("d", payload["u"]),
                "role": payload.get("r", "analyst"),
            }
        except Exception:
            return None
