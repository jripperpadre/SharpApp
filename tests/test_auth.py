from django.urls import reverse


def test_signup_creates_user_and_logs_them_in(client, django_user_model):
    response = client.post(
        reverse("accounts:signup"),
        {
            "username": "newuser",
            "email": "newuser@example.com",
            "first_name": "New",
            "last_name": "User",
            "password1": "A-very-strong-passphrase-123",
            "password2": "A-very-strong-passphrase-123",
        },
    )

    assert response.status_code == 302
    user = django_user_model.objects.get(email="newuser@example.com")
    assert user.full_name == "New User"
    assert "_auth_user_id" in client.session


def test_login_page_renders(client):
    response = client.get(reverse("accounts:login"))

    assert response.status_code == 200
    assert b"Welcome back" in response.content


def test_profile_requires_authentication(client):
    response = client.get(reverse("accounts:profile"))

    assert response.status_code == 302
    assert reverse("accounts:login") in response["Location"]


def test_password_reset_page_renders(client):
    response = client.get(reverse("accounts:password_reset"))

    assert response.status_code == 200
    assert b"Reset your password" in response.content
