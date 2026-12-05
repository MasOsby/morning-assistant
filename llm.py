import requests
import json
import logging

from config import OLLAMA_URL, MODEL

logger = logging.getLogger(__name__)

BRIEFING_SCHEMA = {
    "type": "object",
    "properties": {
        "priority_indices": {
            "type": "array",
            "items": {
                "type": "integer"
            },
            "maxItems": 3
        },
        "productivity_tip": {
            "type": "string"
        }
    },
    "required": [
        "priority_indices",
        "productivity_tip"
    ],
    "additionalProperties": False
}


def ask_ai(prompt):
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a task prioritization assistant. "
                    "Rank tasks based on urgency and importance. "
                    "Only use the supplied task indices. "
                    "Provide one actionable productivity tip. "
                    "Never invent tasks or deadlines."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "think": False,
        "format": BRIEFING_SCHEMA
    }

    logger.info(f"Requesting AI response from {MODEL}")

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    data = response.json()["message"]["content"]
    result = json.loads(data)

    logger.info("AI response received and parsed")
    logger.debug(f"AI result: {result}")

    return result
