from __future__ import annotations

import json
import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LLMResult:
    text: str
    model: str


def _offline_fallback_response(*, pet_name: str, species: str, user_text: str, context: str) -> LLMResult:
    """
    Fallback "LLM" when no API key is set.

    Species-aware: generates different default tasks for dogs, cats, and other pets.
    Still grounded in the retrieved RAG context so the pipeline is demonstrated end-to-end.
    """
    request_lower = user_text.lower()
    is_busy = any(w in request_lower for w in ["busy", "quick", "short", "limited", "fast", "simple"])
    is_enrichment = any(w in request_lower for w in ["bored", "enrich", "play", "stimul", "active"])

    if species == "dog":
        if is_busy:
            tasks = [
                {"title": "Morning bathroom walk", "time_hint": "07:00", "duration_min": 10, "priority": "high"},
                {"title": "Fresh water + breakfast", "time_hint": "07:15", "duration_min": 5, "priority": "high"},
                {"title": "Quick training drill (sit/stay)", "time_hint": "08:00", "duration_min": 5, "priority": "medium"},
                {"title": "Evening walk + bathroom", "time_hint": "18:00", "duration_min": 15, "priority": "high"},
                {"title": "Dinner", "time_hint": "18:30", "duration_min": 5, "priority": "high"},
            ]
            suggestions = [
                "On busy days, combine bathroom walks with brief enrichment — let them sniff freely.",
                "Puzzle feeders at meal time replace a dedicated enrichment session and save 10 minutes.",
                "Keep walks consistent even if shorter — routine reduces anxiety in dogs.",
            ]
        elif is_enrichment:
            tasks = [
                {"title": "Sniff walk (dog leads, no rush)", "time_hint": "08:00", "duration_min": 20, "priority": "high"},
                {"title": "Puzzle feeder at breakfast", "time_hint": "08:30", "duration_min": 10, "priority": "medium"},
                {"title": "Training session (new trick or review)", "time_hint": "11:00", "duration_min": 10, "priority": "medium"},
                {"title": "Chew time (Kong or bully stick)", "time_hint": "14:00", "duration_min": 20, "priority": "low"},
                {"title": "Evening play / fetch", "time_hint": "17:30", "duration_min": 20, "priority": "medium"},
            ]
            suggestions = [
                "Rotate toys weekly — novelty resets interest without buying new toys.",
                "Sniff walks provide more mental fatigue than brisk walks; 20 minutes can equal 1 hour of exercise.",
                "End enrichment sessions before the dog loses interest to keep engagement high.",
            ]
        else:
            tasks = [
                {"title": "Morning walk", "time_hint": "07:30", "duration_min": 15, "priority": "high"},
                {"title": "Fresh water + breakfast", "time_hint": "08:00", "duration_min": 5, "priority": "high"},
                {"title": "Afternoon play / enrichment", "time_hint": "14:00", "duration_min": 20, "priority": "medium"},
                {"title": "Evening walk", "time_hint": "18:00", "duration_min": 20, "priority": "high"},
                {"title": "Dinner", "time_hint": "18:30", "duration_min": 5, "priority": "high"},
            ]
            suggestions = [
                "Keep meal times consistent to regulate bathroom schedule.",
                "Mix physical and mental enrichment across the day.",
            ]
    elif species == "cat":
        tasks = [
            {"title": "Litter box scoop", "time_hint": "08:00", "duration_min": 5, "priority": "high"},
            {"title": "Fresh water + breakfast", "time_hint": "08:10", "duration_min": 5, "priority": "high"},
            {"title": "Interactive play (wand toy)", "time_hint": "09:00", "duration_min": 10, "priority": "medium"},
            {"title": "Afternoon enrichment (puzzle feeder or toy rotation)", "time_hint": "14:00", "duration_min": 10, "priority": "medium"},
            {"title": "Evening play session", "time_hint": "19:00", "duration_min": 15, "priority": "medium"},
            {"title": "Dinner", "time_hint": "19:30", "duration_min": 5, "priority": "high"},
        ]
        suggestions = [
            "Cats are most playful at dawn and dusk — schedule interactive sessions around those times.",
            "A window perch with an outdoor bird feeder provides hours of passive enrichment.",
            "End each play session with a small treat so the cat has a 'catch' to complete the hunt.",
        ]
    else:
        tasks = [
            {"title": "Fresh water check", "time_hint": "08:00", "duration_min": 3, "priority": "high"},
            {"title": "Feeding routine", "time_hint": "08:10", "duration_min": 5, "priority": "high"},
            {"title": "Habitat check (temperature, cleanliness)", "time_hint": "08:20", "duration_min": 5, "priority": "high"},
            {"title": "Enrichment / interaction time", "time_hint": "17:00", "duration_min": 15, "priority": "medium"},
        ]
        suggestions = [
            "Bundle morning care tasks — water, food, habitat check — into one 10-minute routine.",
            "Research species-specific enrichment needs; many small pets need hiding spots and foraging opportunities.",
        ]

    context_excerpt = context[:300].strip() if context else "No context retrieved."
    summary = (
        f"{pet_name} ({species}) — plan generated from retrieved care guides. "
        f"Situation: {user_text.strip()[:120]}{'...' if len(user_text) > 120 else ''}"
    )

    payload = {
        "summary": summary,
        "recommended_tasks": tasks,
        "schedule_suggestions": suggestions,
        "safety_notes": [
            "I'm not a veterinarian. For illness, injury, or medication questions, contact a vet.",
            "If something seems urgent (trouble breathing, severe vomiting, collapse), seek emergency care.",
        ],
        "confidence": 0.62,
        "used_context_excerpt": context_excerpt,
    }
    return LLMResult(text=json.dumps(payload, ensure_ascii=False), model="offline-fallback")


def generate_json(
    *,
    pet_name: str,
    species: str,
    user_text: str,
    context: str,
    temperature: float = 0.2,
) -> LLMResult:
    """Generate a structured JSON plan using OpenAI if configured, otherwise the offline fallback."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

    if not api_key:
        return _offline_fallback_response(pet_name=pet_name, species=species, user_text=user_text, context=context)

    try:
        from openai import OpenAI  # type: ignore
    except Exception:
        return _offline_fallback_response(pet_name=pet_name, species=species, user_text=user_text, context=context)

    client = OpenAI(api_key=api_key)

    system = (
        "You are PawPal AI, a pet-care planning assistant.\n"
        "You must output ONLY valid JSON with exactly these keys:\n"
        "- summary (string): 1-2 sentence overview of the plan\n"
        "- recommended_tasks (array of {title, time_hint, duration_min, priority}): 3-6 specific, actionable tasks\n"
        "- schedule_suggestions (array of strings): 2-4 practical scheduling tips\n"
        "- safety_notes (array of strings): any relevant safety reminders\n"
        "- confidence (number 0..1): your confidence in this plan\n"
        "Rules:\n"
        "- Do NOT give medical diagnoses, medication names, or dosing amounts.\n"
        "- Ground your answer in the provided context when relevant.\n"
        "- Be specific and actionable — avoid vague advice.\n"
        "- time_hint values should be in HH:MM format (e.g., '08:00', '14:30').\n"
    )

    user = (
        f"Pet name: {pet_name}\n"
        f"Species: {species}\n"
        f"Owner situation / request:\n{user_text}\n\n"
        f"Retrieved care knowledge (use this to ground your answer):\n{context}\n"
    )

    resp = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )

    text = resp.choices[0].message.content or ""
    return LLMResult(text=text, model=model)
