import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    test_activities = {
        "Robotics Club": {
            "description": "Build robots",
            "schedule": "Mondays, 3:30 PM",
            "max_participants": 10,
            "participants": ["student@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)
    return TestClient(app_module.app)


def test_get_activities_returns_activity_data(client: TestClient) -> None:
    # Arrange

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "Robotics Club": {
            "description": "Build robots",
            "schedule": "Mondays, 3:30 PM",
            "max_participants": 10,
            "participants": ["student@example.com"],
        }
    }


def test_signup_adds_participant(client: TestClient) -> None:
    # Arrange
    email = "new-student@example.com"

    # Act
    response = client.post(
        "/activities/Robotics%20Club/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Robotics Club"
    }
    assert email in client.get("/activities").json()["Robotics Club"]["participants"]


def test_signup_rejects_duplicate_participant(client: TestClient) -> None:
    # Arrange
    email = "student@example.com"

    # Act
    response = client.post(
        "/activities/Robotics%20Club/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert client.get("/activities").json()["Robotics Club"]["participants"] == [email]


def test_signup_returns_not_found_for_unknown_activity(client: TestClient) -> None:
    # Arrange
    email = "new-student@example.com"

    # Act
    response = client.post(
        "/activities/Unknown%20Club/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client: TestClient) -> None:
    # Arrange
    email = "student@example.com"

    # Act
    response = client.delete(
        "/activities/Robotics%20Club/participants", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Robotics Club"
    }
    assert client.get("/activities").json()["Robotics Club"]["participants"] == []


def test_unregister_removes_all_duplicate_entries(client: TestClient) -> None:
    # Arrange
    email = "student@example.com"
    app_module.activities["Robotics Club"]["participants"].append(email)

    # Act
    response = client.delete(
        "/activities/Robotics%20Club/participants", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert email not in client.get("/activities").json()["Robotics Club"]["participants"]


def test_unregister_returns_not_found_for_unregistered_participant(
    client: TestClient,
) -> None:
    # Arrange
    email = "unknown-student@example.com"

    # Act
    response = client.delete(
        "/activities/Robotics%20Club/participants", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_returns_not_found_for_unknown_activity(
    client: TestClient,
) -> None:
    # Arrange
    email = "student@example.com"

    # Act
    response = client.delete(
        "/activities/Unknown%20Club/participants", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
