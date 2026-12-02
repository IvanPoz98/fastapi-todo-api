from app.core.security import hash_password, verify_password


def test_same_password_matches() -> None:
    hashed = hash_password("secret")
    assert verify_password("secret", hashed) is True

def test_other_password_does_not_match() -> None:
    hashed = hash_password("secret")
    assert verify_password("wrong", hashed) is False