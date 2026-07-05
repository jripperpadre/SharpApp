from django.test import Client
from django.urls import reverse


def test_home_page_renders():
    response = Client().get(reverse("core:home"))

    assert response.status_code == 200
    assert b"AI employees" in response.content


def test_health_check_returns_ok():
    response = Client().get(reverse("core:health_check"))

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "sharp-sharp-app"}
