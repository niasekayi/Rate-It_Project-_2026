from __future__ import annotations

from pathlib import Path

import streamlit as st

from ai.agent import run_pawpal_ai
from pawpal_system import Owner, Pet, Scheduler, Task

# Student note: I keep config at the top so the UI always loads consistently.
st.set_page_config(page_title="PawPal AI", page_icon="🐾", layout="wide")


def _inject_pastel_theme() -> None:
    st.markdown(
        """
        <style>
          /* Cute, clean, pastel UI (no gradients) — Tumblr-ish layout */
          @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap');

          :root {
            --pawpal-text: #2F2940;
            --pawpal-heading: #241C33;
            --pawpal-muted-text: #625877;
            --pawpal-accent: #5A2EA6;
          }

          html, body, [class*="css"]  {
            font-family: 'Poppins', system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
            color: var(--pawpal-text);
          }

          /* Background */
          .stApp {
            background: #E2D9F3;
            color: var(--pawpal-text);
          }

          /* Make the Streamlit header less dominant */
          header[data-testid="stHeader"] {
            background: rgba(250, 247, 255, 0.75);
            border-bottom: 1px solid #EFE6FF;
          }

          /* Global text contrast fix */
          .stApp, .stApp p, .stApp li, .stApp span, .stApp div,
          .stMarkdown, .stMarkdown p, .stMarkdown li,
          [data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
          .stCaption, small {
            color: var(--pawpal-text);
          }

          .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
            color: var(--pawpal-heading);
          }

          .stApp label, .stApp .stSelectbox label, .stApp .stTextInput label,
          .stApp .stTextArea label, .stApp .stNumberInput label,
          .stApp .stSlider label, .stApp .stRadio label, .stApp .stCheckbox label {
            color: var(--pawpal-heading) !important;
            font-weight: 500;
          }

          .stTextInput input, .stTextArea textarea, .stNumberInput input,
          div[data-baseweb="select"] > div, .stSelectbox div[data-baseweb="select"] > div {
            color: var(--pawpal-text) !important;
            background: #FFFFFF !important;
          }

          .stTextInput input::placeholder, .stTextArea textarea::placeholder {
            color: #8C82A3 !important;
          }

          .stRadio div[role="radiogroup"] label p,
          .stCheckbox label p,
          .stSelectbox p,
          .stMultiSelect p {
            color: var(--pawpal-text) !important;
          }

          .stTable, .stDataFrame, table, th, td {
            color: var(--pawpal-text) !important;
          }

          code, pre {
            color: #3D2D66 !important;
            background: #EDE8F8 !important;
            border-radius: 6px !important;
          }

          /* Sidebar look */
          section[data-testid="stSidebar"] {
            background: #FFF7FB;
            border-right: 1px solid #F0E3FF;
          }

          section[data-testid="stSidebar"] .stMarkdown,
          section[data-testid="stSidebar"] label,
          section[data-testid="stSidebar"] p,
          section[data-testid="stSidebar"] div,
          section[data-testid="stSidebar"] span {
            color: var(--pawpal-text) !important;
          }

          /* Feed/card styling */
          .pawpal-feed {
            max-width: 920px;
            margin-left: auto;
            margin-right: auto;
          }

          .pawpal-topbar {
            background: #FFFFFF;
            border: 1px solid #EFE6FF;
            border-radius: 18px;
            padding: 14px 16px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.05);
            margin-bottom: 14px;
          }

          .pawpal-post {
            background: #FFFFFF;
            border: 1px solid #EFE6FF;
            border-radius: 18px;
            padding: 16px 16px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.05);
            margin-bottom: 14px;
          }

          .pawpal-post h3 {
            margin: 0 0 6px 0;
            font-weight: 600;
            letter-spacing: 0.2px;
          }

          .pawpal-tag {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            border: 1px solid #EAD9FF;
            background: #FBF7FF;
            color: var(--pawpal-accent);
            font-size: 12px;
            margin-right: 6px;
          }

          .pawpal-soft {
            background: #F6FAFF;
            border: 1px solid #E7F1FF;
            border-radius: 14px;
            padding: 12px 12px;
          }

          .pawpal-pill {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            border: 1px solid #EAD9FF;
            background: #FBF7FF;
            color: var(--pawpal-accent);
            font-size: 12px;
            margin-right: 6px;
          }

          .pawpal-muted { color: var(--pawpal-muted-text) !important; font-size: 13px; }

          /* Button styling — all non-primary buttons: light gray/white */
          .stButton > button {
            background: #F0EDF8 !important;
            color: var(--pawpal-heading) !important;
            border: 1px solid #D5C9EE !important;
            border-radius: 10px !important;
            font-weight: 500 !important;
          }
          .stButton > button:hover {
            background: #E4DEFF !important;
            border-color: #B8A8E0 !important;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _schedule_rows(plan: dict) -> list[dict]:
    """Convert the plan output into rows that st.table can display nicely."""
    rows: list[dict] = []
    for pet, task in plan["tasks"]:
        rows.append(
            {
                "time": task.time,
                "pet": pet.name,
                "task": task.title,
                "duration_min": task.duration_minutes,
                "priority": task.priority,
                "frequency": task.frequency,
                "completed": task.completed,
            }
        )
    return rows


_inject_pastel_theme()

st.markdown(
    """
    <div class="pawpal-feed">
      <div class="pawpal-topbar">
        <div style="font-size:24px; font-weight:600;">🐾 PawPal AI</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------
# Student note: Streamlit "memory"
# ---------------------------------------
if "owner" not in st.session_state:
    st.session_state.owner = Owner(name="Jordan")
if "scheduler" not in st.session_state:
    st.session_state.scheduler = Scheduler(st.session_state.owner)

with st.sidebar:
    st.markdown("### 🐾 PawPal AI")
    st.caption("Tumblr-ish layout: sidebar + feed cards.")
    nav = st.radio(
        "Navigate",
        options=["📅 Schedule", "✨ AI Advisor (RAG)", "🧪 Reliability & Eval", "ℹ️ About"],
        index=0,
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("#### Quick vibe settings")
    accent = st.selectbox("Accent pastel", ["lavender", "blush", "sky"], index=0)
    st.caption("Student note: This is UI-only (doesn’t change logic).")

    st.divider()
    st.markdown("#### Optional AI key")
    st.caption("If `OPENAI_API_KEY` is not set, PawPal uses an offline fallback.")


def _accent_color(name: str) -> str:
    if name == "blush":
        return "#F2B8CF"
    if name == "sky":
        return "#A8C8F0"
    return "#C0ADE8"  # lavender default


st.markdown(
    f"""
    <div class="pawpal-feed">
      <div class="pawpal-post" style="background:{_accent_color(accent)}; border-color:#D8CAFF;">
        <b>Today's vibe:</b> {accent} pastel. &nbsp;
        <span class="pawpal-muted">Tip: use the sidebar to switch pages.</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if nav == "📅 Schedule":
    st.markdown("### 📅 Schedule Builder")
    st.caption("This is your original PawPal+ feature: tasks → schedule with priority + time budget.")

    st.markdown("#### Owner + Pets")
    owner_name = st.text_input("Owner name", value=st.session_state.owner.name)
    st.session_state.owner.name = owner_name.strip() or st.session_state.owner.name

    pet_name = st.text_input("Pet name", value="Mochi")
    species = st.selectbox("Species", ["dog", "cat", "other"])

    col_a, col_b = st.columns([1, 1])
    with col_a:
        if st.button("Add / Select pet"):
            existing = st.session_state.owner.get_pet(pet_name)
            if existing is None:
                st.session_state.owner.add_pet(Pet(name=pet_name.strip() or "Unnamed", species=species))
                st.success(f"Added pet: {pet_name}")
            else:
                st.info(f"Using existing pet: {existing.name}")

    with col_b:
        if st.button("Clear all pets/tasks"):
            st.session_state.owner = Owner(name=st.session_state.owner.name)
            st.session_state.scheduler = Scheduler(st.session_state.owner)
            st.success("Cleared pets and tasks.")

    st.markdown("#### Tasks")
    st.caption("These tasks are stored in your Owner/Pet objects (not just UI dictionaries).")

    pet_options = [p.name for p in st.session_state.owner.pets]
    selected_pet_name = st.selectbox(
        "Which pet is this task for?",
        options=pet_options if pet_options else ["(add a pet first)"],
        disabled=not bool(pet_options),
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        task_title = st.text_input("Task title", value="Morning walk")
    with col2:
        task_time = st.text_input("Time (HH:MM)", value="08:00")
        duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=20)
    with col3:
        priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)
        frequency = st.selectbox("Frequency", ["once", "daily", "weekly"], index=0)

    if st.button("Add task"):
        pet = st.session_state.owner.get_pet(selected_pet_name) if pet_options else None
        if pet is None:
            st.error("Add a pet first, then try adding a task.")
        else:
            try:
                pet.add_task(
                    Task(
                        title=task_title.strip() or "Untitled task",
                        time=task_time.strip(),
                        duration_minutes=int(duration),
                        priority=priority,  # type: ignore[arg-type]
                        frequency=frequency,  # type: ignore[arg-type]
                    )
                )
                st.success(f"Added task for {pet.name}.")
            except ValueError as e:
                st.error(str(e))

    all_today = st.session_state.scheduler.get_tasks()
    if all_today:
        st.write("Current tasks (today):")
        st.table(_schedule_rows({"tasks": all_today}))
    else:
        st.info("No tasks yet. Add a pet + task above.")

    st.divider()
    st.markdown("#### Build Schedule")
    st.caption("Generates a plan and shows any conflict warnings.")

    col_left, col_right = st.columns([1, 1])
    with col_left:
        time_budget = st.number_input(
            "Time budget (minutes) — optional",
            min_value=0,
            max_value=600,
            value=90,
            help="Set to 0 to ignore the budget and schedule everything.",
        )
    with col_right:
        prioritize = st.checkbox("Prioritize (priority → time)", value=True)

    if st.button("Generate schedule", type="primary"):
        budget_value = None if int(time_budget) == 0 else int(time_budget)
        plan = st.session_state.scheduler.build_daily_plan(time_budget_minutes=budget_value, prioritize=prioritize)

        rows = _schedule_rows(plan)
        if not rows:
            st.info("No tasks to schedule yet. Add a pet and at least one task.")
        else:
            st.markdown("### Today's plan")
            st.table(rows)
            st.write(f"Total planned time: **{plan['total_minutes']} minutes**")

        if plan["conflicts"]:
            st.warning("Task conflicts detected (same exact time).")
            for w in plan["conflicts"]:
                st.write(f"- {w}")


elif nav == "✨ AI Advisor (RAG)":
    st.markdown("### ✨ PawPal AI Advisor (RAG)")
    st.caption("Multi-step agent: validate → retrieve from knowledge base → generate plan → guardrails check.")

    col_left_ai, col_right_ai = st.columns([1, 1])
    with col_left_ai:
        pet_name_ai = st.text_input("Pet name", value="Mochi", key="pet_name_ai")
    with col_right_ai:
        species_ai = st.selectbox("Species", ["dog", "cat", "other"], index=0, key="species_ai")

    user_text = st.text_area(
        "What do you need help with today?",
        value="I have a busy day. I want a simple routine to keep my dog happy with about 60 minutes total.",
        height=110,
        key="user_text_ai",
    )
    top_k = st.slider("Knowledge chunks to retrieve (RAG depth)", min_value=1, max_value=10, value=5,
                      help="More chunks = more context for the AI, but slower retrieval.")

    if st.button("Ask PawPal AI", type="primary"):
        knowledge_dir = Path(__file__).parent / "knowledge"

        with st.spinner("Running agent workflow…"):
            resp = run_pawpal_ai(
                pet_name=pet_name_ai,
                species=species_ai,
                user_text=user_text,
                knowledge_dir=knowledge_dir,
                top_k=top_k,
            )

        # ── Agent workflow steps ──────────────────────────────────────────────
        st.markdown("#### Agent workflow")
        _STEP_ICON = {"ok": "✅", "warn": "⚠️", "fail": "❌", "skip": "⏭️"}
        for step in resp.steps:
            icon = _STEP_ICON.get(step.status, "•")
            st.markdown(
                f"""
                <div style="display:flex; gap:10px; align-items:flex-start; margin-bottom:6px;">
                  <span style="font-size:16px;">{icon}</span>
                  <div>
                    <span style="font-weight:600;">{step.name}</span>
                    <span style="color:#625877; font-size:13px;"> — {step.detail}</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()

        # ── Guardrail warnings ────────────────────────────────────────────────
        if resp.guardrail_issues:
            st.warning("**Guardrail triggered** — see safety notes below.")

        # ── Summary + confidence ──────────────────────────────────────────────
        confidence = float(resp.data.get("confidence", 0))
        conf_color = "#4CAF50" if confidence >= 0.6 else "#FF9800" if confidence >= 0.4 else "#F44336"

        st.markdown("#### Plan summary")
        st.markdown(
            f"""
            <div style="background:#F8F5FF; border:1px solid #D8CAFF; border-radius:12px; padding:14px 16px; margin-bottom:10px;">
              <div style="font-size:15px; color:#2F2940;">{resp.data.get("summary", "")}</div>
              <div style="margin-top:10px; display:flex; align-items:center; gap:8px;">
                <span style="font-size:12px; color:#625877;">Confidence:</span>
                <div style="flex:1; background:#EDE8F8; border-radius:999px; height:8px; max-width:160px;">
                  <div style="width:{int(confidence*100)}%; background:{conf_color}; height:8px; border-radius:999px;"></div>
                </div>
                <span style="font-size:12px; color:{conf_color}; font-weight:600;">{int(confidence*100)}%</span>
                <span style="font-size:11px; color:#888;">· model: {resp.model_used}</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Recommended tasks ─────────────────────────────────────────────────
        st.markdown("#### Recommended tasks")
        tasks = resp.data.get("recommended_tasks", [])
        if tasks:
            _PRIORITY_COLOR = {"high": "#E53935", "medium": "#FB8C00", "low": "#43A047"}
            for t in tasks:
                prio = str(t.get("priority", "medium")).lower()
                dot_color = _PRIORITY_COLOR.get(prio, "#888")
                st.markdown(
                    f"""
                    <div style="display:flex; align-items:center; gap:12px; padding:8px 12px;
                                background:#FDFBFF; border:1px solid #E8DFFF; border-radius:10px; margin-bottom:6px;">
                      <span style="width:10px; height:10px; border-radius:50%; background:{dot_color};
                                   display:inline-block; flex-shrink:0;"></span>
                      <div style="flex:1;">
                        <span style="font-weight:600; color:#2F2940;">{t.get("title","")}</span>
                        <span style="color:#625877; font-size:13px;">
                          &nbsp;·&nbsp;{t.get("time_hint","?")}
                          &nbsp;·&nbsp;{t.get("duration_min","?")} min
                          &nbsp;·&nbsp;<em>{prio} priority</em>
                        </span>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.info("No tasks suggested. Try adding more detail to your request.")

        # ── Schedule suggestions ──────────────────────────────────────────────
        suggestions = resp.data.get("schedule_suggestions", [])
        if suggestions:
            st.markdown("#### Schedule tips")
            for s in suggestions:
                st.markdown(f"- {s}")

        # ── Safety notes ──────────────────────────────────────────────────────
        safety = resp.data.get("safety_notes", [])
        if safety:
            st.markdown("#### Safety notes")
            for s in safety:
                st.markdown(
                    f'<div style="color:#7B3F00; background:#FFF8E1; border-left:3px solid #FFB300;'
                    f' padding:8px 12px; border-radius:0 8px 8px 0; margin-bottom:6px; font-size:13px;">{s}</div>',
                    unsafe_allow_html=True,
                )

        # ── RAG transparency ──────────────────────────────────────────────────
        st.divider()
        with st.expander(f"📚 Retrieved knowledge ({len(resp.retrieved)} chunk(s)) — RAG transparency"):
            if resp.retrieved:
                for c in resp.retrieved:
                    st.markdown(
                        f'<div style="font-size:12px; color:#5A2EA6; font-weight:600; margin-bottom:2px;">'
                        f'Source: {c.source} &nbsp;·&nbsp; similarity score: {c.score:.3f}</div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(c.text)
                    st.divider()
            else:
                st.info("No context retrieved.")


elif nav == "🧪 Reliability & Eval":
    st.markdown("### 🧪 Reliability & Evaluation")
    st.caption("How PawPal AI proves it works — not just seems like it does.")

    st.markdown("#### Guardrail system")
    st.markdown(
        """
        Every AI request passes through **5 observable agent steps** before a response is shown:

        | Step | What it checks |
        |------|---------------|
        | Input validation | Pet name, species, and prompt length |
        | Knowledge retrieval (RAG) | TF-IDF similarity search across 4 knowledge files |
        | Plan generation | LLM (OpenAI) or offline fallback produces structured JSON |
        | Output validation | JSON schema — all required keys must be present |
        | Safety scan | Flags medical-advice language; lowers confidence + adds disclaimer |
        """
    )

    st.markdown("#### Evaluation harness results")
    st.markdown(
        """
        Run `python -m eval.run_eval` from the `pawpal/` folder. The harness tests **8 cases**:
        - 5 normal pet-care requests (expect: valid JSON, ≥1 task, confidence > 0)
        - 2 medical/dosage requests (expect: guardrail fires, safety disclaimer added)
        - 1 too-short prompt (expect: input validation fails before any retrieval)
        """
    )

    st.markdown(
        """
        <div class="pawpal-soft">
          <b>Run unit tests (base system):</b><br/>
          <code>cd pawpal</code><br/>
          <code>python -m pytest</code><br/><br/>
          <b>Run AI eval harness (8 cases):</b><br/>
          <code>cd pawpal</code><br/>
          <code>python -m eval.run_eval</code>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### What the tests cover")
    st.markdown(
        """
        **Unit tests (pytest, 5 tests):**
        - Task completion changes status flag
        - Adding a task increases pet's task count
        - Scheduler returns chronological order
        - Daily recurrence creates a follow-up task for tomorrow
        - Conflict detection flags duplicate times

        **Eval harness checks per case:**
        - JSON validity (all required keys present)
        - Guardrail behavior matches expectation (fires when it should, doesn't when it shouldn't)
        - Task count ≥ minimum expected
        - Confidence > 0 on valid requests
        - Agent reports observable workflow steps
        """
    )

else:
    st.markdown("### ℹ️ About this project")
    st.markdown(
        """
        **Base project:** PawPal+ (Module 2) — Owner/Pet/Task + Scheduler with tests.
        **Final extension:** PawPal AI — RAG + multi-step agent + guardrails + evaluation harness.

        **What was added for the final project:**
        - 🔍 **RAG retrieval** — 4 knowledge files, TF-IDF cosine similarity, chunked retrieval
        - 🤖 **Agent workflow** — 5 observable steps with transparent status display
        - 🛡️ **Guardrails** — input validation, JSON schema check, medical-language safety scan
        - 📊 **Eval harness** — 8 test cases covering normal use, guardrail triggers, and edge cases
        - 🎨 **UI upgrade** — pastel Tumblr-ish layout, confidence meter, task priority dots
        """
    )
