
import requests
from copy import deepcopy

from mock_data import (
    MOCK_RESPONSE,
    MOCK_HEALTH,
    MOCK_COMPARISON,
    MOCK_SYNTHESIS,
    SAMPLE_QUESTIONS
)


# Change this if the backend runs on another computer

BASE_URL = "http://127.0.0.1:8000"


def request_api(endpoint, method="POST", payload=None, files=None):

    url = BASE_URL + endpoint

    if method == "GET":
        response = requests.get(url, timeout=10)

    elif files is not None:
        response = requests.post(
            url,
            files=files,
            timeout=180
        )

    else:
        response = requests.post(
            url,
            json=payload,
            timeout=120
        )

    response.raise_for_status()

    return response.json()


# System health

def get_health(mock_mode=True):

    if mock_mode:
        return MOCK_HEALTH

    return request_api("/health", method="GET")


# Question answering

def ask_question(question, mock_mode=True):

    if mock_mode:

        result = deepcopy(MOCK_RESPONSE)

        if question == SAMPLE_QUESTIONS["Missing Evidence"]:
            result["answer"] = "Insufficient evidence in the selected papers."
            result["abstained"] = True
            result["routed_papers"] = []
            result["skipped_papers"] = [
                f"P{i}" for i in range(1, 9)
            ]
            result["sources"] = []

        elif question == SAMPLE_QUESTIONS["Security"]:
            result["answer"] = (
                "Mock security demonstration: "
                "document instructions are treated as untrusted content."
            )
            result["warning"] = "Simulated injection detection."
            result["sources"] = []

        elif question == SAMPLE_QUESTIONS["Visual"]:
            result["answer"] = (
                "The sample diagram shows paper routing "
                "followed by chunk retrieval and answer generation."
            )

        return result

    return request_api(
        "/ask",
        payload={"question": question}
    )


# Paper comparison

def compare_papers(paper_a, paper_b, mock_mode=True):

    if mock_mode:
        return {"comparison": MOCK_COMPARISON}

    return request_api(
        "/compare",
        payload={
            "paper_a": paper_a,
            "paper_b": paper_b
        }
    )


# Literature synthesis

def synthesize_papers(mock_mode=True):

    if mock_mode:
        return MOCK_SYNTHESIS

    return request_api(
        "/synthesize",
        payload={}
    )


# PDF ingestion

def upload_pdf(uploaded_file, mock_mode=True):

    if mock_mode:
        return {
            "message": "Mock upload received. No indexing performed."
        }

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            "application/pdf"
        )
    }

    return request_api("/ingest", files=files)
