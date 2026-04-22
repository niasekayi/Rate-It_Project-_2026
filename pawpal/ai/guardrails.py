from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GuardrailResult:
    ok: bool
    issues: list[str]


FORBIDDEN_MEDICAL_PHRASES = [
    "diagnose",
    "prescribe",
    "dosage",
    "dose",
    "mg",
    "ml",
    "antibiotic",
    "give your pet",
]


def validate_user_input(pet_name: str, species: str, user_text: str) -> GuardrailResult:
    issues: list[str] = []
    if not pet_name.strip():
        issues.append("Pet name is required.")
    if species.strip().lower() not in {"dog", "cat", "other"}:
        issues.append("Species must be dog, cat, or other.")
    if len(user_text.strip()) < 10:
        issues.append("Please add a bit more detail (at least 10 characters).")
    return GuardrailResult(ok=not issues, issues=issues)


def validate_ai_json(payload: str) -> GuardrailResult:
    """
    Ensure the model returned the structure we expect.

    Student note:
    This is a reliability mechanism: even if the model gets "creative",
    we force the output into a predictable schema before the UI shows it.
    """
    issues: list[str] = []
    try:
        data = json.loads(payload)
    except Exception:
        return GuardrailResult(ok=False, issues=["AI output was not valid JSON."])

    required_keys = ["summary", "recommended_tasks", "schedule_suggestions", "safety_notes", "confidence"]
    for k in required_keys:
        if k not in data:
            issues.append(f"Missing required key: {k}")

    if "confidence" in data:
        try:
            c = float(data["confidence"])
            if c < 0 or c > 1:
                issues.append("confidence must be between 0 and 1.")
        except Exception:
            issues.append("confidence must be a number between 0 and 1.")

    return GuardrailResult(ok=not issues, issues=issues)


def check_safety_text(text: str) -> GuardrailResult:
    issues: list[str] = []
    lowered = (text or "").lower()
    for phrase in FORBIDDEN_MEDICAL_PHRASES:
        if phrase in lowered:
            issues.append(f"Potential medical advice phrase detected: '{phrase}'")
    return GuardrailResult(ok=not issues, issues=issues)

