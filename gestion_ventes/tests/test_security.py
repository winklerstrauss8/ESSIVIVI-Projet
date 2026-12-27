from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash():
    password = "Test12345!"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert verify_password(
        password,
        hashed_password,
    )
    assert not verify_password(
        "MauvaisMotDePasse",
        hashed_password,
    )


def test_jwt_token():
    subject = "user-test-id"

    token = create_access_token(subject)
    payload = decode_access_token(token)

    assert payload["sub"] == subject
    assert "exp" in payload