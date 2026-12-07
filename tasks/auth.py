"""TaskForge's app-level account authentication and session helpers."""
import base64
import binascii
import hashlib
import hmac
import secrets

from django.db import connection


def hash_password(password):
    salt = secrets.token_bytes(16)
    n, r, p = 2**14, 8, 1
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=32)
    return f"scrypt${n}${r}${p}${salt.hex()}${derived.hex()}"


def verify_password(password, stored_hash):
    try:
        algorithm, *parts = stored_hash.split("$")
        if algorithm == "scrypt":
            n, r, p = map(int, parts[:3])
            salt = bytes.fromhex(parts[3])
            expected = bytes.fromhex(parts[4])
            actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=len(expected))
            return hmac.compare_digest(actual, expected)
        if algorithm == "pbkdf2_sha256" and len(parts) == 3:
            iterations = int(parts[0])
            salt = parts[1]
            expected = base64.b64decode(parts[2])
            actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
            return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, IndexError, binascii.Error):
        return False
    return False


def authenticate_account(identifier, password):
    """Look up credentials with parameterized PostgreSQL SQL, then verify the hash."""
    identifier = identifier.strip()
    with connection.cursor() as cursor:
        cursor.execute(
            """SELECT id, password_hash, is_active
               FROM tasks_useraccount
               WHERE LOWER(username) = LOWER(%s) OR LOWER(email) = LOWER(%s)
               ORDER BY CASE WHEN LOWER(username) = LOWER(%s) THEN 0 ELSE 1 END
               LIMIT 1""",
            [identifier, identifier, identifier],
        )
        row = cursor.fetchone()
    if not row or not row[2] or not verify_password(password, row[1]):
        return None
    from .models import UserAccount
    account = UserAccount.objects.get(pk=row[0])
    if row[1].startswith("pbkdf2_sha256$"):
        account.password_hash = hash_password(password)
        account.save(update_fields=["password_hash"])
    return account


def login_account(request, account, remember=True):
    request.session.cycle_key()
    request.session["taskforge_account_id"] = account.pk
    request.session.set_expiry(60 * 60 * 24 * 14 if remember else 0)
    request.user = account


def logout_account(request):
    request.session.flush()

