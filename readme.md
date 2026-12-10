<img width="259" height="101" alt="image" src="https://github.com/user-attachments/assets/85f47684-bad1-42eb-b478-a9edecb2067e" />


> **Project of the Master in AI Development — Module “Language Recognition API”**  
> Student: Michele Assirelli


# Language Recognition API

A REST API developed with **FastAPI** to identify whether a text is written in **Italian (IT), English (EN), or German (DE)** using a pre-trained machine learning model.

## Features

- Language identification using a pre-trained scikit-learn model.
- Returns the predicted language and its confidence score.
- Rejects empty or whitespace-only input.
- Rejects texts longer than **500 characters**.
- Rejects predictions with a confidence below **50%**.
- Logs requests, responses, and warnings.
- Uses **rotating log files** to prevent unlimited log growth.
- Supports multiple Uvicorn workers for improved scalability.
- Includes automated API tests using `pytest`.

## Requirements

The project requires **Python 3.10+**.

All required dependencies and their versions are specified in the `requirements.txt` file.

Install them with:

```bash
pip install -r requirements.txt
```

Main dependencies:

- FastAPI
- Uvicorn
- Pydantic
- scikit-learn
- NumPy
- HTTPX
- pytest

## Project Structure

```text
.
├── main.py
├── test_main.py
├── language_detection_pipeline.pkl
├── requirements.txt
└── README.md
```

## API Endpoint

### `POST /identify-language`

Identifies the language of the provided text.

Supported languages:

- `IT` – Italian
- `EN` – English
- `DE` – German

### Request

```json
{
  "text": "Questo è un testo in italiano."
}
```

### Successful Response

```json
{
  "language_code": "IT",
  "confidence": 0.9999
}
```

The `confidence` value represents the probability assigned by the model to the predicted language.

## Input Validation

The API validates the input before performing the prediction.

The `text` field:

- Is required.
- Cannot be empty.
- Cannot contain only whitespace.
- Has a maximum length of **500 characters**.

FastAPI/Pydantic automatically handles validation errors.

## Confidence Threshold

To avoid returning unreliable predictions, the API uses a confidence threshold of **50%**.

If the highest predicted probability is below `0.5`, the API does not return the prediction and responds with:

```json
{
  "detail": "Language could not be determined"
}
```

with HTTP status code:

```text
422 Unprocessable Entity
```

## Error Handling

| Situation | Status Code | Response |
|---|---:|---|
| Valid text and confident prediction | `200` | Language and confidence |
| Empty text | `400` | `Text cannot be empty` |
| Missing `text` field | `422` | Validation error |
| Text longer than 500 characters | `422` | Validation error |
| Confidence below 50% | `422` | `Language could not be determined` |

## Logging

The API uses Python's `logging` module together with `RotatingFileHandler`.

The logging system:

- Stores logs in `app.log`.
- Creates a new log file when the current file exceeds **1 MB**.
- Keeps **3 backup log files**.
- Records requests, responses, and warnings.

Example log files:

```text
app.log
app.log.1
app.log.2
app.log.3
```

This prevents the log file from growing indefinitely.

## Scalability

The application can be run using multiple Uvicorn workers.

For example, to start the application with **3 workers**:

```bash
uvicorn main:app --workers 3
```

Multiple workers allow the API to handle multiple requests concurrently.

Each worker runs as a separate process and loads its own instance of the machine learning model.

## Running the API

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the API with three workers:

```bash
uvicorn main:app --workers 3
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## Testing

The project includes automated tests using **pytest** and FastAPI's `TestClient`.

Run the tests with:

```bash
pytest
```

The test suite covers:

- Successful language identification.
- Empty text.
- Whitespace-only text.
- Missing `text` field.
- Text exceeding the maximum length.
- Predictions below the 50% confidence threshold.

## Model

The API loads the pre-trained language detection model from:

```text
language_detection_pipeline.pkl
```

The model predicts one of the following language classes:

```text
DE
EN
IT
```

The model's `predict_proba()` method is used to obtain the probability associated with each language. The language with the highest probability is selected as the prediction.

