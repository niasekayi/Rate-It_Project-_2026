# Model Card / Reflection (PawPal AI)

## What this system does

PawPal AI is a pet care planning assistant that combines:
- a deterministic scheduling backend (Owner/Pet/Task/Scheduler)
- a Retrieval-Augmented Generation (RAG) advisor that retrieves guidance from local documents before generating a plan
- guardrails + evaluation so outputs are safer and more consistent

## How I collaborated with AI during development

- **How I used AI**: I used AI to brainstorm an architecture (separating RAG, agent workflow, and guardrails), draft a structured JSON output format, and troubleshoot integration issues (Streamlit session state and module imports).
- **A helpful suggestion**: AI recommended returning the AI output as strict JSON and validating it before display. That made the UI more reliable and easier to test.
- **A flawed/incorrect suggestion**: AI initially suggested using `&&` in my PowerShell commands, which failed in my environment. I corrected it by using PowerShell-compatible separators and reran the commands.

## Reliability, testing, and guardrails

- **Guardrails implemented**
  - Input validation: prevents empty pet name / too-short prompts
  - Output validation: ensures required JSON keys exist and `confidence` is 0–1
  - Safety scan: flags phrases that look like medical advice and injects a safety disclaimer + reduces confidence
- **Evaluation script**: `python -m eval.run_eval` runs 3 sample prompts and prints pass/check notes.

## Limitations

- The local knowledge base is small and general-purpose. If the docs are missing a topic, RAG retrieval may be weak.
- The “offline fallback” is not as smart as a real LLM (it exists mainly for reproducible grading).
- This assistant is not a veterinarian and should not be used for medical diagnosis or medication dosing.

## Ethical considerations / misuse risks

- **Risk**: Users could try to get medical advice.
- **Mitigation**: Safety language checks, disclaimers, and confidence reduction. The system is designed to redirect users to a veterinarian for medical concerns.

## Future improvements

- Expand the knowledge base with more vetted sources and add citations by chunk/section.
- Add overlap-based scheduling conflicts (using durations, not just identical start times).
- Add persistence (save/load tasks) so schedules survive app restarts.

