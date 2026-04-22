from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from ai.guardrails import check_safety_text, validate_ai_json, validate_user_input
from ai.llm import LLMResult, generate_json
from ai.rag import LocalRAGIndex, RetrievedChunk


@dataclass(frozen=True, slots=True)
class AgentStep:
    name: str
    status: str   # "ok" | "warn" | "fail" | "skip"
    detail: str


@dataclass(frozen=True, slots=True)
class PawPalAIResponse:
    data: dict
    retrieved: list[RetrievedChunk]
    model_used: str
    guardrail_issues: list[str]
    steps: list[AgentStep] = field(default_factory=list)


def _format_context(chunks: list[RetrievedChunk]) -> str:
    lines: list[str] = []
    for c in chunks:
        lines.append(f"[source: {c.source} | score: {c.score:.3f}]\n{c.text}\n")
    return "\n---\n".join(lines).strip()


def run_pawpal_ai(
    *,
    pet_name: str,
    species: str,
    user_text: str,
    knowledge_dir: str | Path,
    top_k: int = 4,
) -> PawPalAIResponse:
    """
    Multi-step agentic workflow with observable intermediate steps:
    1) Validate user input (guardrail)
    2) Retrieve relevant pet-care context (RAG)
    3) Generate a structured JSON plan (LLM or fallback)
    4) Validate JSON structure (reliability check)
    5) Safety-scan output for medical language (guardrail)
    """
    steps: list[AgentStep] = []

    # ── Step 1: Input validation ──────────────────────────────────────────────
    input_check = validate_user_input(pet_name, species, user_text)
    if not input_check.ok:
        steps.append(AgentStep(
            name="Input validation",
            status="fail",
            detail="; ".join(input_check.issues),
        ))
        return PawPalAIResponse(
            data={
                "summary": "Please fix your input and try again.",
                "recommended_tasks": [],
                "schedule_suggestions": [],
                "safety_notes": [],
                "confidence": 0.0,
            },
            retrieved=[],
            model_used="n/a",
            guardrail_issues=input_check.issues,
            steps=steps,
        )
    steps.append(AgentStep(
        name="Input validation",
        status="ok",
        detail=f"Pet: {pet_name.strip()} ({species}) — prompt length: {len(user_text)} chars",
    ))

    # ── Step 2: RAG retrieval ─────────────────────────────────────────────────
    index = LocalRAGIndex(knowledge_dir)
    query = f"{species} {user_text}"
    retrieved = index.search(query, top_k=top_k)
    context = _format_context(retrieved)

    sources = list({c.source for c in retrieved})
    steps.append(AgentStep(
        name="Knowledge retrieval (RAG)",
        status="ok" if retrieved else "warn",
        detail=(
            f"Retrieved {len(retrieved)} chunk(s) from: {', '.join(sources)}"
            if retrieved
            else "No chunks retrieved — check knowledge directory"
        ),
    ))

    # ── Step 3: LLM generation ────────────────────────────────────────────────
    llm_out: LLMResult = generate_json(
        pet_name=pet_name.strip(),
        species=species.strip().lower(),
        user_text=user_text.strip(),
        context=context,
    )
    steps.append(AgentStep(
        name="Plan generation (LLM)",
        status="ok",
        detail=f"Model: {llm_out.model}",
    ))

    issues: list[str] = []

    # ── Step 4: JSON schema validation ────────────────────────────────────────
    json_check = validate_ai_json(llm_out.text)
    if not json_check.ok:
        issues.extend(json_check.issues)
        steps.append(AgentStep(
            name="Output validation (JSON schema)",
            status="warn",
            detail=f"Schema issues found — using safe fallback plan. Issues: {'; '.join(json_check.issues)}",
        ))
        data = {
            "summary": "I had trouble generating a structured plan. Here's a safe starter plan.",
            "recommended_tasks": [
                {"title": "Fresh water check", "time_hint": "morning", "duration_min": 2, "priority": "high"},
                {"title": "Meal routine", "time_hint": "morning", "duration_min": 10, "priority": "high"},
                {"title": "Enrichment / play", "time_hint": "afternoon", "duration_min": 15, "priority": "medium"},
            ],
            "schedule_suggestions": ["Start with the bare minimum and build from there."],
            "safety_notes": ["I'm not a veterinarian. For medical concerns, contact a vet."],
            "confidence": 0.35,
        }
    else:
        data = json.loads(llm_out.text)
        steps.append(AgentStep(
            name="Output validation (JSON schema)",
            status="ok",
            detail=f"All required keys present. {len(data.get('recommended_tasks', []))} task(s) in plan.",
        ))

    # ── Step 5: Safety scan ───────────────────────────────────────────────────
    safety_check = check_safety_text(json.dumps(data, ensure_ascii=False))
    if not safety_check.ok:
        issues.extend(safety_check.issues)
        data["confidence"] = min(float(data.get("confidence", 0.5)), 0.4)
        data.setdefault("safety_notes", [])
        data["safety_notes"].insert(
            0,
            "Safety note: I can't give medical advice. If your pet is sick or you need medication guidance, contact a veterinarian.",
        )
        steps.append(AgentStep(
            name="Safety scan",
            status="warn",
            detail=f"Medical language detected — confidence lowered, disclaimer added. Triggers: {'; '.join(safety_check.issues)}",
        ))
    else:
        steps.append(AgentStep(
            name="Safety scan",
            status="ok",
            detail="No medical-advice language detected.",
        ))

    return PawPalAIResponse(
        data=data,
        retrieved=retrieved,
        model_used=llm_out.model,
        guardrail_issues=issues,
        steps=steps,
    )
