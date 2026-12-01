"""Small, testable helpers for checking model output."""

from dataclasses import dataclass
import json
from typing import Any


ALLOWED_ACTIONS = {"new_email", "reply", "categorize"}
ALLOWED_CATEGORIES = {"Work", "Personal", "Urgent"}
ALLOWED_REQUESTED_ACTIONS = {"auto", *ALLOWED_ACTIONS}


class InvalidModelResponse(ValueError):
    """Raised when a model response cannot safely be shown as a result."""


@dataclass(frozen=True)
class AgentResult:
    """A validated result returned by the assistant."""

    action: str
    subject: str = ""
    body: str = ""
    category: str = ""
    reason: str = ""
    clarifying_question: str = ""


def parse_json_response(raw_text: str) -> dict[str, Any]:
    """Parse a JSON object, including one wrapped in a Markdown code fence."""

    if not isinstance(raw_text, str) or not raw_text.strip():
        raise InvalidModelResponse("The model returned an empty response.")

    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    # Some local models add a short sentence around the JSON. Keep only the
    # object so the validator can still check its contents.
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end < start:
        raise InvalidModelResponse("The model response did not contain a JSON object.")

    try:
        value = json.loads(cleaned[start : end + 1])
    except json.JSONDecodeError as exc:
        raise InvalidModelResponse("The model response was not valid JSON.") from exc

    if not isinstance(value, dict):
        raise InvalidModelResponse("The model response must be a JSON object.")
    return value


def validate_result(
    data: dict[str, Any], requested_action: str = "auto"
) -> AgentResult:
    """Check required fields and make sure the model followed the action choice."""

    if requested_action not in ALLOWED_REQUESTED_ACTIONS:
        raise ValueError("Choose auto, new_email, reply, or categorize.")

    action = data.get("action")
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        raise InvalidModelResponse("The model selected an unsupported action.")

    if requested_action != "auto" and action != requested_action:
        raise InvalidModelResponse("The model did not follow the selected action.")

    def read_text(name: str) -> str:
        value = data.get(name, "")
        if value is None:
            return ""
        if not isinstance(value, str):
            raise InvalidModelResponse(f"The model's {name} field must be text.")
        return value.strip()

    subject = read_text("subject")
    body = read_text("body")
    category = read_text("category")
    reason = read_text("reason")
    clarifying_question = read_text("clarifying_question")

    if clarifying_question:
        return AgentResult(action=action, clarifying_question=clarifying_question)

    if action in {"new_email", "reply"}:
        if not subject or not body:
            raise InvalidModelResponse("The email draft needs both a subject and a body.")
        return AgentResult(action=action, subject=subject, body=body)

    category = category.title()
    if category not in ALLOWED_CATEGORIES:
        raise InvalidModelResponse("The category must be Work, Personal, or Urgent.")
    if not reason:
        raise InvalidModelResponse("The category result needs a short reason.")
    return AgentResult(action=action, category=category, reason=reason)
