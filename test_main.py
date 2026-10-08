from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Testing the endpoint when the response should be correct
def test_identify_language_correct():
    response = client.post(
        "/identify-language",
        json={"text": "Questo è un testo in italiano."}
    )

    assert response.status_code == 200

# Testing the endpoint when the text field is empty
def test_identify_language_text_field_empty1():
    response = client.post(
        "/identify-language",
        json={"text": ""}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Text cannot be empty"

def test_identify_language_text_field_empty2():
    response = client.post(
        "/identify-language",
        json={"text": "   "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Text cannot be empty"

# Testing the endpoint when the text field is missing
def test_identify_language_text_field_missing():
    response = client.post(
        "/identify-language",
        json={}
    )

    assert response.status_code == 422

# Testing the confidence interval
# For this test we using a phrase that we have empirically found to have a confidence below 0.5
def test_identify_language_confidence():
    response = client.post(
        "/identify-language",
        json={"text": "kkkkkk"}
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Language could not be determined"

def test_identify_language_text_too_long():
    response = client.post(
        "/identify-language",
        json={"text": "a" * 501}
    )

    assert response.status_code == 422