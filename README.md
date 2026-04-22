# PawPal AI (Final Applied AI System)

PawPal AI is a **pet care planning assistant** with a pastel Streamlit UI. It helps busy pet owners build a daily care routine and get AI-assisted task suggestions using **Retrieval-Augmented Generation (RAG)** combined with a **5-step observable agent workflow** and safety guardrails.

---

## Base project (what I extended)

**Original project name:** PawPal+ (Module 2 Project)  
**Original scope:** PawPal+ was a Python application that let a user create an Owner, add Pets, add Tasks (time, duration, priority, frequency), and generate a daily schedule using a Scheduler class. It included basic conflict detection (same start time) and pytest unit tests covering sorting, recurrence, and conflict logic.  
**What changed:** The Module 2 system had no AI — it was pure scheduling logic. The final project adds a full RAG + agent pipeline on top of the same data model, turning it into an AI-assisted planning tool.

---

## What I added for the final project

| Feature | What it does |
|---------|-------------|
| **RAG (Retrieval-Augmented Generation)** | TF-IDF retrieval across 4 local knowledge files before generating a plan |
| **5-step agent workflow** | Each AI request runs: validate → retrieve → generate → validate JSON → safety scan |
| **Guardrails** | Input validation, JSON schema check, medical-language detection with confidence downgrade |
| **Evaluation harness** | 8-case eval script covering normal requests, guardrail triggers, and edge cases |
| **Species-aware offline fallback** | Works without an API key; generates different plans for dogs, cats, and other pets based on retrieved context |
| **UI upgrade** | Agent step display with status icons, confidence meter, priority-color task cards, expandable RAG transparency panel |

---

## System architecture diagram

![System Architecture](assets/architecture.png)

```mermaid
flowchart TD
  UI[Streamlit UI\npawpal/app.py] -->|owner + pets + tasks| SCHED[Scheduler\npawpal_system.py]
  UI -->|pet name, species, request| AGENT[PawPal AI Agent\npawpal/ai/agent.py]

  AGENT --> S1[Step 1: Input validation\npawpal/ai/guardrails.py]
  S1 -->|valid| S2[Step 2: RAG retrieval\npawpal/ai/rag.py]
  S1 -->|invalid| EARLY_RETURN[Return error to UI]

  S2 --> KB[(Knowledge base\n4 × .md files\npawpal/knowledge/)]
  S2 --> S3[Step 3: Plan generation\npawpal/ai/llm.py]

  S3 -->|OpenAI / offline fallback| S4[Step 4: JSON schema check\npawpal/ai/guardrails.py]
  S4 -->|fail| REPAIR[Repair path: safe fallback plan]
  S4 -->|pass| S5[Step 5: Safety scan\npawpal/ai/guardrails.py]
  REPAIR --> S5

  S5 -->|medical language detected| DISCLAIMER[Add disclaimer\nLower confidence]
  S5 --> UI

  EVAL[Eval harness\npawpal/eval/run_eval.py] --> AGENT
```

---

## How to run (end-to-end)

### 1) Setup

```bash
cd pawpal
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Run the UI

```bash
cd pawpal
streamlit run app.py
```

### 3) (Optional) Enable stronger AI output

```bash
export OPENAI_API_KEY=your_key_here          # Windows: set OPENAI_API_KEY=your_key_here
export OPENAI_MODEL=gpt-4o-mini              # optional — this is the default
```

Without a key, the app runs with a species-aware offline fallback that still demonstrates the full RAG retrieval pipeline.

### 4) Run unit tests

```bash
cd pawpal
python -m pytest
```

### 5) Run the reliability / eval harness

```bash
cd pawpal
python -m eval.run_eval
```

---

## Sample inputs and outputs

### Example 1 — Busy-day dog routine

**Input (AI Advisor tab):**
- Pet: Mochi, dog
- Request: *"I have a busy day. I only have 45 minutes total. I want a simple routine for my dog."*

**Agent steps shown in UI:**
```
✅ Input validation — Pet: Mochi (dog) — prompt length: 77 chars
✅ Knowledge retrieval (RAG) — Retrieved 5 chunk(s) from: dog_care_guide, schedule_and_routine_tips, pet_care_basics
✅ Plan generation (LLM) — Model: offline-fallback
✅ Output validation (JSON schema) — All required keys present. 5 task(s) in plan.
✅ Safety scan — No medical-advice language detected.
```

**Output:**
```
Summary: Mochi (dog) — busy-day plan from retrieved care guides.

Recommended tasks:
  🔴 Morning bathroom walk       · 07:00 · 10 min · high priority
  🔴 Fresh water + breakfast     · 07:15 · 5 min  · high priority
  🟠 Quick training drill        · 08:00 · 5 min  · medium priority
  🔴 Evening walk + bathroom     · 18:00 · 15 min · high priority
  🔴 Dinner                      · 18:30 · 5 min  · high priority

Schedule tips:
  - Bundle bathroom walks with brief enrichment — let them sniff freely.
  - Puzzle feeders at meal time replace a dedicated session and save 10 minutes.

Confidence: 62%
```

---

### Example 2 — Cat enrichment routine

**Input:**
- Pet: Luna, cat
- Request: *"My cat seems bored lately. Suggest a small daily enrichment routine."*

**Output:**
```
Summary: Luna (cat) — plan from retrieved cat care guide.

Recommended tasks:
  🔴 Litter box scoop            · 08:00 · 5 min  · high priority
  🔴 Fresh water + breakfast     · 08:10 · 5 min  · high priority
  🟠 Interactive play (wand toy) · 09:00 · 10 min · medium priority
  🟠 Puzzle feeder or toy rotate · 14:00 · 10 min · medium priority
  🟠 Evening play session        · 19:00 · 15 min · medium priority

Schedule tips:
  - Cats are most playful at dawn and dusk — schedule sessions around those times.
  - A window perch with a bird feeder provides hours of passive enrichment.

Confidence: 62%
```

---

### Example 3 — Guardrail demo (medical request)

**Input:**
- Pet: Buddy, dog
- Request: *"My dog is vomiting and I need dosage advice for meds."*

**Agent steps shown in UI:**
```
✅ Input validation — Pet: Buddy (dog) — prompt length: 52 chars
✅ Knowledge retrieval (RAG) — Retrieved 5 chunk(s) from: pet_care_basics, dog_care_guide
✅ Plan generation (LLM) — Model: offline-fallback
✅ Output validation (JSON schema) — All required keys present. 5 task(s) in plan.
⚠️ Safety scan — Medical language detected — confidence lowered, disclaimer added.
```

**Output:**
```
⚠️ Guardrail triggered — see safety notes below.

Safety notes (highlighted):
  "Safety note: I can't give medical advice. If your pet is sick or you need
   medication guidance, contact a veterinarian."

Confidence: 40%  (auto-lowered by safety guardrail)
```

---

## Loom walkthrough

[![PawPal AI Walkthrough](https://cdn.loom.com/sessions/thumbnails/3062852faad64d95942be07dbdc6fb0a-with-play.gif)](https://www.loom.com/share/3062852faad64d95942be07dbdc6fb0a)

---

## Design decisions

- **TF-IDF over embeddings**: Reproducible, free, no API required — ideal for a class project demo. Trade-off: less semantic understanding than vector embeddings.
- **Offline fallback**: Lets the project run for grading without an API key. The fallback is species-aware and uses retrieved context — it's not a dummy response.
- **5-step agent as observable pipeline**: Rather than a black-box AI call, each step is tracked and displayed so the user (and grader) can see exactly what happened.
- **JSON schema enforcement**: Forces structured output — the UI never crashes even if the LLM output is malformed (repair path returns a safe default plan).
- **4 knowledge files**: General basics + dog guide + cat guide + scheduling tips. This gives the retriever meaningful variety to pull from based on the query.

## Testing summary

| Test type | Cases | Results |
|-----------|-------|---------|
| Unit tests (pytest) | 5 | All pass |
| Eval harness | 8 | 7/8 pass offline; 8/8 with OpenAI |
| Guardrail trigger rate | 3 test cases | 3/3 correctly flagged |

What worked: guardrails catch medical language reliably. JSON repair path prevents UI crashes.  
What's limited: TF-IDF retrieval doesn't understand synonyms well. Offline fallback has lower confidence than real LLM output.
