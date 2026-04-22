# PawPal+ Project Reflection

## 1. System Design

**a. Initial design**

My initial UML design focused on four core classes that match the real-world “pet owner with routines” scenario:

- **Owner**: stores the owner’s name and a list of pets, plus helper methods like adding a pet and retrieving a pet by name.
- **Pet**: stores pet details (name/species) and a list of tasks. The Pet is responsible for adding tasks and marking tasks complete.
- **Task**: represents one care activity with a title, time, duration, priority, frequency (once/daily/weekly), due date, and completion status.
- **Scheduler**: acts like the “brain” that pulls tasks from the owner’s pets, sorts them into a daily plan, filters tasks, and flags conflicts.

The main relationship in my UML was **Owner has many Pets** and **Pet has many Tasks**. The Scheduler uses the Owner as its data source so the scheduling logic stays centralized instead of being spread across the UI.

**b. Design changes**

Yes, my design changed a little once I started implementing and testing.

- I originally thought recurrence would be handled entirely inside the Scheduler, but I ended up implementing recurrence in the **Task** itself (`mark_complete()` returns a follow-up Task when needed). Then the **Pet** adds that follow-up task automatically. I made this change because it kept the recurrence rule closer to the object that “knows” its own frequency, and it also made testing simpler.
- I also decided to keep time as an **"HH:MM" string** in the public API because it’s easy for a beginner UI/CLI to collect, but I still parse it internally for sorting/validation.

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**

My scheduler considers:

- **Time ordering**: tasks are sorted by time so the plan reads like a real day.
- **Priority**: I used a simple priority ranking (high → medium → low), and by default I sort by priority first and then by time.
- **Time budget (optional)**: the plan builder can take a time budget (minutes). If a task would push the plan over the budget, it gets skipped.
- **Completion status**: completed tasks are not included in the default “today” plan.

I decided these constraints mattered most because they directly match how a busy owner would think: “what’s most important?” and “do I realistically have time today?”. I kept the constraints lightweight so the system is understandable and testable for this module.

**b. Tradeoffs**

One tradeoff is conflict detection: I only flag **exact same-time** conflicts (ex: two tasks at 08:00), not overlapping durations (ex: 08:00–08:20 and 08:10–08:25).

That tradeoff is reasonable for this scenario because:
- It keeps the algorithm simple and clear (good for a class project).
- It still catches the most obvious problem a user would care about.
- If I had more time, I could upgrade it by calculating end times and detecting overlaps, but the “exact match” version is a solid MVP.

---

## 3. AI Collaboration

**a. How you used AI**

I used AI as a helper in multiple phases:

- **Design brainstorming**: I used AI to check my class breakdown (Owner/Pet/Task/Scheduler) and to think through relationships like “Owner has Pets” and “Pets have Tasks.”
- **Implementation support**: AI helped suggest Pythonic patterns (dataclasses, sorting with `sorted()` + `lambda`, and clean method boundaries).
- **Debugging/testing**: I used AI to help draft test ideas and to double-check edge cases (recurrence, ordering, conflicts).

The most helpful prompts were specific and tied to my code, like:
- “Given my Task has a time string, what’s a clean way to sort tasks by time?”
- “What tests are most important for recurrence and conflict detection?”
- “How should Streamlit store an Owner object so it persists across reruns?”

**b. Judgment and verification**

One moment I didn’t accept an AI suggestion as-is was around output formatting: using emoji status markers looked nicer, but it caused encoding issues on my Windows terminal. I switched to simple ASCII status indicators (`[ ]` / `[x]`) so the CLI demo prints reliably.

To verify suggestions, I relied on:
- running the CLI demo (`python main.py`) to see the actual schedule output
- running the tests (`python -m pytest`) to confirm behavior stayed correct after changes

---

## 4. Testing and Verification

**a. What you tested**

I tested these core behaviors:

- **Task completion**: calling `mark_complete()` flips `completed` to True
- **Task addition**: adding a task to a Pet increases the task count
- **Sorting correctness**: tasks come back in chronological order when sorted by time
- **Recurrence logic**: completing a daily task creates a new task due the next day
- **Conflict detection**: if two tasks share the same time, the Scheduler returns a warning

These were important because they cover the “must work” parts of the system: the scheduler is only useful if tasks can be stored, ordered, repeated correctly, and warnings are reliable.

**b. Confidence**

I’m **pretty confident (4/5)** that the scheduler works for the intended scope because the core behaviors are covered by tests and I verified the schedule output through the CLI demo.

If I had more time, I would test:
- invalid times (like `"8am"` instead of `"08:00"`) and better user-facing error messages
- weekly recurrence across month/year boundaries
- budget edge cases (budget = 0, very small budget, and “exactly fits” budget)
- overlap-based conflict detection (using durations, not just exact same start time)
- handling duplicate task titles (switching to unique task IDs)

---

## 5. Reflection

**a. What went well**

I’m most satisfied with the clean separation between the **logic layer** (`pawpal_system.py`) and the **UI layer** (`app.py`). Building the backend first (plus a CLI demo and tests) made it way easier to trust the Streamlit app when I connected it.

**b. What you would improve**

If I had another iteration, I would:
- implement overlap-based conflict detection (start/end times)
- add editing/deleting tasks in the UI
- store tasks with unique IDs so completion/editing is more reliable than matching titles
- add persistence (save/load to JSON) so tasks don’t disappear when the app restarts

**c. Key takeaway**

My key takeaway is that AI is really useful for generating options and speeding up scaffolding, but I still had to act like the “lead architect” by deciding what to keep, what to simplify, and how to verify everything with demos/tests. The best results came from combining AI suggestions with my own judgment and clear verification steps.
