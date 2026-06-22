import json

from src.utils.cal_com import compute_cal_com_signature, verify_cal_com_signature


class TestCalComSignature:
    def test_compute_signature_is_deterministic(self) -> None:
        body = b'{"triggerEvent":"BOOKING_CREATED"}'
        secret = "test-secret"

        first = compute_cal_com_signature(body, secret)
        second = compute_cal_com_signature(body, secret)

        assert first == second
        assert len(first) == 64

    def test_verify_signature_accepts_valid_signature(self) -> None:
        body = b'{"triggerEvent":"BOOKING_CREATED"}'
        secret = "test-secret"
        signature = compute_cal_com_signature(body, secret)

        assert verify_cal_com_signature(body, signature, secret) is True

    def test_verify_signature_rejects_invalid_signature(self) -> None:
        body = b'{"triggerEvent":"BOOKING_CREATED"}'

        assert verify_cal_com_signature(body, "invalid", "test-secret") is False

    def test_verify_signature_rejects_missing_signature(self) -> None:
        body = b'{"triggerEvent":"BOOKING_CREATED"}'

        assert verify_cal_com_signature(body, None, "test-secret") is False

    def test_verify_signature_rejects_tampered_body(self) -> None:
        body = b'{"triggerEvent":"BOOKING_CREATED"}'
        secret = "test-secret"
        signature = compute_cal_com_signature(body, secret)
        tampered = b'{"triggerEvent":"BOOKING_CANCELLED"}'

        assert verify_cal_com_signature(tampered, signature, secret) is False

    def test_signature_matches_cal_com_json_payload(self) -> None:
        payload = {
            "triggerEvent": "BOOKING_CREATED",
            "createdAt": "2024-03-15T10:00:00Z",
            "payload": {
                "uid": "booking_abc123",
                "title": "30 Minute Meeting",
            },
        }
        body = json.dumps(payload).encode("utf-8")
        secret = "shared-secret"
        signature = compute_cal_com_signature(body, secret)

        assert verify_cal_com_signature(body, signature, secret) is True
