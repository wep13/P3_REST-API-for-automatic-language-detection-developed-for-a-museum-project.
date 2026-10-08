import pickle

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import uvicorn

import logging
from logging.handlers import RotatingFileHandler

# Importing the model from a Pickle file
filename = 'language_detection_pipeline.pkl'

with open(filename, 'rb') as file:
    model = pickle.load(file)

# Define a Pydantic model for the input and output of the endpoint
# For the input we are also restricting the text to 500 characters
class TextInput(BaseModel):
    text: str = Field(..., max_length=500, description="Text to predict", )

class TextOutput(BaseModel):
    language_code: str = Field(..., description="Predicted class")
    confidence: float = Field(..., description="Probability of the predicted class")

# Configuration for the logging messages
# We are using a rotating system to create a new log file when the current log
# the current log exceeds 1 MB
# We keep 3 backup log files

handler = RotatingFileHandler(
    "app.log",
    maxBytes=1_000_000,
    backupCount=3
)

logging.basicConfig(
    handlers=[handler],
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    level=logging.INFO) # We are gonna see all log whose level is higher or equal to INFO

logger = logging.getLogger(__name__)

app = FastAPI()

# Creating the endpoint
@app.post('/identify-language',
          description="Identify language from the text. The model is able to identify IT, EN, DE",
          response_description='Language code and predicted probability')

def identify_language(input: TextInput) -> TextOutput:

    """
    language_code contains the language predicted by the model (DE/EN/IT)
    confidence_array contains the probability for each language
    confidence contains the probability of the predicted language
    If the confidence is below 0.5, the API raises an exception
    instead of returning the prediction
    """

    # Handling of empty input
    # We add .strip() to detect also " " as an empty input
    if input.text.strip() == "":
        logger.warning("REQUEST - Empty text")
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    text_to_predict = input.text
    confidence_array = model.predict_proba([text_to_predict])

    best = confidence_array[0].argmax()

    language_code = model.classes_[best]

    confidence = confidence_array[0][best]

    response = TextOutput(language_code=language_code,
                        confidence=confidence)

    # Handling of uncertain language prediction
    # If the model predicts the language with less than 0.5 probability,
    # the API returns an error instead of providing an unreliable prediction
    # The log still records the prediction made by the model
    if confidence < 0.5:
        logger.warning(f"REQUEST - {text_to_predict} | Language could not be determined - {response}")
        raise HTTPException(
            status_code=422,
            detail="Language could not be determined"
        )

    # Logging the request and the response
    logger.info(f"REQUEST - {text_to_predict}")
    logger.info(f"RESPONSE - {response}")

    return response

# Running the app on 3 workers to improve scalability
if __name__ == "__main__":
    uvicorn.run("main:app", workers=3)