
import pytest

from app import create_app, db
from app.models import User


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "test-secret-key"
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_registration_success(client, app):
    response = client.post("/register", data={
        "username": "teststudent",
        "email": "test@example.com",
        "password": "TestPassword123"
    }, follow_redirects=True)

    assert response.status_code == 200

    with app.app_context():
        user = User.query.filter_by(email="test@example.com").first()

        assert user is not None
        assert user.username == "teststudent"
        assert user.password_hash != "TestPassword123"
        assert user.check_password("TestPassword123")


def test_duplicate_email_rejected(client, app):
    with app.app_context():
        user = User(
            username="student1",
            email="duplicate@example.com"
        )
        user.set_password("Password123")
        db.session.add(user)
        db.session.commit()

    response = client.post("/register", data={
        "username": "student2",
        "email": "duplicate@example.com",
        "password": "AnotherPassword123"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"already exists" in response.data

    with app.app_context():
        assert User.query.filter_by(
            email="duplicate@example.com"
        ).count() == 1


def test_login_success(client, app):
    with app.app_context():
        user = User(
            username="loginstudent",
            email="login@example.com"
        )
        user.set_password("CorrectPassword123")
        db.session.add(user)
        db.session.commit()

    response = client.post("/login", data={
        "email": "login@example.com",
        "password": "CorrectPassword123"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Welcome," in response.data
    assert b"loginstudent" in response.data


def test_login_wrong_password_rejected(client, app):
    with app.app_context():
        user = User(
            username="wrongpasswordstudent",
            email="wrong@example.com"
        )
        user.set_password("CorrectPassword123")
        db.session.add(user)
        db.session.commit()

    response = client.post("/login", data={
        "email": "wrong@example.com",
        "password": "IncorrectPassword123"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data
    assert b"Welcome, wrongpasswordstudent!" not in response.data

def test_logout_success(client, app):
    with app.app_context():
        user = User(
            username="logoutstudent",
            email="logout@example.com"
        )
        user.set_password("Password123")
        db.session.add(user)
        db.session.commit()

    # Sign in first
    client.post("/login", data={
        "email": "logout@example.com",
        "password": "Password123"
    })

    # Sign out
    response = client.get("/logout", follow_redirects=True)

    assert response.status_code == 200
    assert b"You have been signed out." in response.data

    # Verify protected page is no longer accessible
    response = client.get("/experiments/new")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def create_logged_in_user(client, app):
    with app.app_context():
        user = User(
            username="passwordstudent",
            email="password@example.com"
        )
        user.set_password("OldPassword123")
        db.session.add(user)
        db.session.commit()

    client.post("/login", data={
        "email": "password@example.com",
        "password": "OldPassword123"
    })

    return client


def test_password_change_success(client, app):
    create_logged_in_user(client, app)

    response = client.post("/account/password", data={
        "current_password": "OldPassword123",
        "new_password": "NewPassword456",
        "confirm_password": "NewPassword456"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Your password has been changed successfully!" in response.data

    with app.app_context():
        user = User.query.filter_by(email="password@example.com").first()
        assert user.check_password("NewPassword456")
        assert not user.check_password("OldPassword123")


def test_password_change_wrong_current_password(client, app):
    create_logged_in_user(client, app)

    response = client.post("/account/password", data={
        "current_password": "WrongPassword123",
        "new_password": "NewPassword456",
        "confirm_password": "NewPassword456"
    }, follow_redirects=True)

    assert b"Your current password is incorrect." in response.data

    with app.app_context():
        user = User.query.filter_by(email="password@example.com").first()
        assert user.check_password("OldPassword123")


def test_password_change_short_password(client, app):
    create_logged_in_user(client, app)

    response = client.post("/account/password", data={
        "current_password": "OldPassword123",
        "new_password": "short",
        "confirm_password": "short"
    }, follow_redirects=True)

    assert b"Your new password must be at least 8 characters." in response.data


def test_password_change_passwords_do_not_match(client, app):
    create_logged_in_user(client, app)

    response = client.post("/account/password", data={
        "current_password": "OldPassword123",
        "new_password": "NewPassword456",
        "confirm_password": "DifferentPassword789"
    }, follow_redirects=True)

    assert b"Your new passwords do not match." in response.data


def test_signed_out_user_cannot_access_password_change(client):
    response = client.get("/account/password")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]



def test_account_settings_update_username(client, app):
    create_logged_in_user(client, app)

    response = client.post("/account", data={
        "username": "updatedstudent"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Your username has been updated successfully!" in response.data

    with app.app_context():
        user = User.query.filter_by(email="password@example.com").first()
        assert user.username == "updatedstudent"


def test_account_settings_rejects_duplicate_username(client, app):
    create_logged_in_user(client, app)

    with app.app_context():
        second_user = User(
            username="takenusername",
            email="second@example.com"
        )
        second_user.set_password("SecondPassword123")
        db.session.add(second_user)
        db.session.commit()

    response = client.post("/account", data={
        "username": "takenusername"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"That username is already taken." in response.data

    with app.app_context():
        user = User.query.filter_by(email="password@example.com").first()
        assert user.username == "passwordstudent"



def test_password_change_invalidates_other_sessions(client, app):
    # Sign in using the first browser.
    create_logged_in_user(client, app)

    # Sign in to the same account using a second browser.
    second_client = app.test_client()

    second_login = second_client.post(
        "/login",
        data={
            "email": "password@example.com",
            "password": "OldPassword123"
        },
        follow_redirects=True
    )

    assert second_login.status_code == 200
    assert b"Welcome back!" in second_login.data

    # Confirm the second browser can access the dashboard.
    response = second_client.get("/dashboard")
    assert response.status_code == 200

    # Change the password using the first browser.
    response = client.post(
        "/account/password",
        data={
            "current_password": "OldPassword123",
            "new_password": "NewPassword456",
            "confirm_password": "NewPassword456"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Your password has been changed successfully!" in response.data

    # Check the session versions in both browsers.
    with client.session_transaction() as first_session:
        first_version = first_session.get("session_version")

    with second_client.session_transaction() as second_session:
        second_version = second_session.get("session_version")

    # Check the version stored in the database.
    with app.app_context():
        user = User.query.filter_by(
            email="password@example.com"
        ).first()
        database_version = user.session_version

    print("First browser version:", first_version)
    print("Second browser version:", second_version)
    print("Database version:", database_version)

    # The first browser should remain signed in.
    response = client.get("/dashboard")
    assert response.status_code == 200

    # The second browser should now be signed out.
    response = second_client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
