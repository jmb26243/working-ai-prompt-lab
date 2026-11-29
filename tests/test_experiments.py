
import pytest

from app import create_app, db
from app.models import User, Experiment


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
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


@pytest.fixture
def logged_in_client(client, app):
    with app.app_context():
        user = User(
            username="experimentstudent",
            email="experiment@example.com"
        )
        user.set_password("Password123")
        db.session.add(user)
        db.session.commit()

    client.post("/login", data={
        "email": "experiment@example.com",
        "password": "Password123"
    })

    return client


def post_experiment(client, data, follow_redirects=False):
    # First visit the form to generate a submission token.
    client.get("/experiments/new")

    # Retrieve the token from the client's session.
    with client.session_transaction() as session:
        data = data.copy()
        data["submission_token"] = session["submission_token"]

    # Submit the experiment with the token.
    return client.post(
        "/experiments/new",
        data=data,
        follow_redirects=follow_redirects
    )


def test_signed_in_user_can_save_experiment(logged_in_client, app):
    response = post_experiment(logged_in_client, {
        "title": "Testing a Prompt",
        "prompt": "Explain photosynthesis.",
        "ai_response": "Photosynthesis is how plants convert light into energy.",
        "relevance_score": "5",
        "clarity_score": "4",
        "completeness_score": "3",
        "notes": "The explanation was clear."
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Your experiment has been saved successfully!" in response.data

    with app.app_context():
        experiment = Experiment.query.first()

        assert experiment is not None
        assert experiment.title == "Testing a Prompt"
        assert experiment.relevance_score == 5
        assert experiment.clarity_score == 4
        assert experiment.completeness_score == 3
        assert experiment.rating == 4.0
        assert experiment.user.username == "experimentstudent"


def test_signed_out_user_cannot_create_experiment(client):
    response = client.get("/experiments/new")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_invalid_rating_is_rejected(logged_in_client, app):
    response = post_experiment(logged_in_client, {
        "title": "Invalid Rating Test",
        "prompt": "Test prompt",
        "ai_response": "Test response",
        "relevance_score": "6",
        "clarity_score": "4",
        "completeness_score": "5",
        "notes": "Testing invalid rating."
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Each evaluation score must be between 1 and 5." in response.data

    with app.app_context():
        assert Experiment.query.count() == 0


def test_missing_required_field_is_rejected(logged_in_client, app):
    response = post_experiment(logged_in_client, {
        "title": "",
        "prompt": "Test prompt",
        "ai_response": "Test response",
        "relevance_score": "4",
        "clarity_score": "4",
        "completeness_score": "4",
        "notes": ""
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Please complete the title, prompt, and AI response." in response.data

    with app.app_context():
        assert Experiment.query.count() == 0


def test_user_cannot_see_another_users_experiments(logged_in_client, app):
    # First user creates an experiment.
    post_experiment(logged_in_client, {
        "title": "Private Experiment",
        "prompt": "Test prompt",
        "ai_response": "Test response",
        "relevance_score": "5",
        "clarity_score": "5",
        "completeness_score": "5",
        "notes": "Private test."
    })

    # Create a second user.
    with app.app_context():
        second_user = User(
            username="student02",
            email="student02@example.com"
        )
        second_user.set_password("Password456")
        db.session.add(second_user)
        db.session.commit()

    # Sign in as the second user.
    second_client = app.test_client()

    second_client.post("/login", data={
        "email": "student02@example.com",
        "password": "Password456"
    })

    # Check the second user's dashboard.
    response = second_client.get("/dashboard")

    assert response.status_code == 200
    assert b"Private Experiment" not in response.data
    assert b"You haven't saved any experiments yet." in response.data
def test_duplicate_submission_is_rejected(logged_in_client, app):
    form_data = {
        "title": "Duplicate Test",
        "prompt": "Test prompt",
        "ai_response": "Test response",
        "relevance_score": "5",
        "clarity_score": "5",
        "completeness_score": "5",
        "notes": "Testing duplicate submission."
    }

    # Visit the form and retrieve its token.
    logged_in_client.get("/experiments/new")

    with logged_in_client.session_transaction() as session:
        token = session["submission_token"]

    form_data["submission_token"] = token

    # Submit the form once.
    first_response = logged_in_client.post(
        "/experiments/new",
        data=form_data
    )

    assert first_response.status_code == 302

    # Submit the exact same form again with the old token.
    second_response = logged_in_client.post(
        "/experiments/new",
        data=form_data,
        follow_redirects=True
    )

    assert second_response.status_code == 200
    assert b"This form has already been submitted or has expired." in second_response.data

    with app.app_context():
        assert Experiment.query.count() == 1
