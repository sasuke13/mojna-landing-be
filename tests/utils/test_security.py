from src.utils.security import hash_password, verify_password


class TestSecurityUtils:
    def test_hash_and_verify_password_round_trip(self) -> None:
        password = "super-secret-password"

        password_hash = hash_password(password)

        assert password_hash != password
        assert verify_password(password, password_hash) is True

    def test_verify_password_rejects_wrong_password(self) -> None:
        password_hash = hash_password("correct-password")

        assert verify_password("wrong-password", password_hash) is False
