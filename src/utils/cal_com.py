import hashlib
import hmac


def compute_cal_com_signature(body: bytes, secret: str) -> str:
    return hmac.new(
        secret.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()


def verify_cal_com_signature(
    body: bytes,
    signature: str | None,
    secret: str,
) -> bool:
    if not signature:
        return False

    expected = compute_cal_com_signature(body, secret)
    return hmac.compare_digest(expected, signature)
