from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Iterable, Literal

Priority = Literal["low", "medium", "high"]
Frequency = Literal["once", "daily", "weekly"]


def _parse_hhmm(time_str: str) -> datetime:
    """
    Convert an 'HH:MM' string into a datetime purely for sorting.

    I kept the public API as strings because it's easier for a beginner UI/CLI,
    but internally I still want reliable ordering and validation.
    """
    return datetime.strptime(time_str, "%H:%M")


def _priority_rank(priority: Priority) -> int:
    """Higher priority = smaller rank number (so it sorts first)."""
    return {"high": 0, "medium": 1, "low": 2}[priority]


@dataclass(slots=True)
class Task:
    """
    A single pet-care activity that should happen at a certain time.

    Example: "Give insulin", time='08:00', duration_minutes=5, priority='high'
    """

    title: str
    time: str  # I’m using 'HH:MM' strings since that's what the UI collects.
    duration_minutes: int
    priority: Priority = "medium"
    frequency: Frequency = "once"
    due_date: date = field(default_factory=date.today)
    completed: bool = False

    def __post_init__(self) -> None:
        # Small validation so bugs show up early (instead of silently breaking sorting later).
        if self.duration_minutes <= 0:
            raise ValueError("duration_minutes must be a positive integer")
        _parse_hhmm(self.time)  # will raise if format is wrong

    def mark_complete(self) -> Task | None:
        """
        Mark this task complete and return a follow-up task if it recurs.

        Recurrence rule I chose for this project:
        - daily  -> new task due tomorrow
        - weekly -> new task due in 7 days
        - once   -> no follow-up
        """
        self.completed = True

        if self.frequency == "once":
            return None

        if self.frequency == "daily":
            next_due = self.due_date + timedelta(days=1)
        elif self.frequency == "weekly":
            next_due = self.due_date + timedelta(days=7)
        else:
            # Defensive: if I ever extend Frequency, I want tests to catch missing logic.
            raise ValueError(f"Unsupported frequency: {self.frequency}")

        return Task(
            title=self.title,
            time=self.time,
            duration_minutes=self.duration_minutes,
            priority=self.priority,
            frequency=self.frequency,
            due_date=next_due,
            completed=False,
        )


@dataclass(slots=True)
class Pet:
    """A pet with identifying info and a list of care tasks."""

    name: str
    species: str
    tasks: list[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        """Add a new task to this pet."""
        self.tasks.append(task)

    def tasks_for_date(self, day: date, *, include_completed: bool = False) -> list[Task]:
        """Return tasks due on the given date (optionally including completed tasks)."""
        if include_completed:
            return [t for t in self.tasks if t.due_date == day]
        return [t for t in self.tasks if t.due_date == day and not t.completed]

    def mark_task_complete(self, task: Task) -> Task | None:
        """
        Mark a task complete and automatically add the next one if recurring.

        I chose to return the follow-up task (or None) so the Scheduler/UI can show feedback.
        """
        follow_up = task.mark_complete()
        if follow_up is not None:
            self.tasks.append(follow_up)
        return follow_up


@dataclass(slots=True)
class Owner:
    """The person using PawPal+. Owners can have multiple pets."""

    name: str
    pets: list[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet) -> None:
        """Register a new pet under this owner."""
        self.pets.append(pet)

    def get_pet(self, pet_name: str) -> Pet | None:
        """Find a pet by name (case-insensitive)."""
        pet_name_lower = pet_name.strip().lower()
        for pet in self.pets:
            if pet.name.lower() == pet_name_lower:
                return pet
        return None

    def all_tasks_for_date(self, day: date, *, include_completed: bool = False) -> list[tuple[Pet, Task]]:
        """
        Flatten all pets' tasks into a single list of (pet, task) tuples.

        I used (pet, task) so the Scheduler can still show where a task came from.
        """
        pairs: list[tuple[Pet, Task]] = []
        for pet in self.pets:
            for task in pet.tasks_for_date(day, include_completed=include_completed):
                pairs.append((pet, task))
        return pairs


class Scheduler:
    """
    The 'brain' of PawPal+.

    For this class project, I focused on:
    - sorting tasks by time (and optionally priority)
    - filtering by pet and completion status
    - basic conflict detection (exact same time)
    - recurring task creation when a recurring task is completed
    """

    def __init__(self, owner: Owner):
        self.owner = owner

    def get_tasks(self, day: date | None = None, *, include_completed: bool = False) -> list[tuple[Pet, Task]]:
        """Return all tasks for a day across all pets."""
        if day is None:
            day = date.today()
        return self.owner.all_tasks_for_date(day, include_completed=include_completed)

    def sort_by_time(self, items: Iterable[tuple[Pet, Task]]) -> list[tuple[Pet, Task]]:
        """Sort tasks by their 'HH:MM' time."""
        return sorted(items, key=lambda pair: _parse_hhmm(pair[1].time))

    def sort_by_priority_then_time(self, items: Iterable[tuple[Pet, Task]]) -> list[tuple[Pet, Task]]:
        """
        Sort tasks by priority first (high->low), then by time.

        I added this because priority is part of the project requirements,
        and it helps the schedule feel more 'smart' than time-only ordering.
        """
        return sorted(
            items,
            key=lambda pair: (_priority_rank(pair[1].priority), _parse_hhmm(pair[1].time)),
        )

    def filter_by_pet(self, items: Iterable[tuple[Pet, Task]], pet_name: str) -> list[tuple[Pet, Task]]:
        """Filter tasks to just one pet (case-insensitive)."""
        name_lower = pet_name.strip().lower()
        return [pair for pair in items if pair[0].name.lower() == name_lower]

    def filter_by_completed(self, items: Iterable[tuple[Pet, Task]], completed: bool) -> list[tuple[Pet, Task]]:
        """Filter tasks by completion status."""
        return [pair for pair in items if pair[1].completed == completed]

    def detect_conflicts(self, items: Iterable[tuple[Pet, Task]]) -> list[str]:
        """
        Detect exact-time conflicts and return warning messages.

        Tradeoff (intentional): I only check for exact matching times, not overlapping durations.
        That keeps the algorithm simple enough for this module.
        """
        by_time: dict[str, list[tuple[Pet, Task]]] = {}
        for pet, task in items:
            by_time.setdefault(task.time, []).append((pet, task))

        warnings: list[str] = []
        for time_str, pairs in sorted(by_time.items(), key=lambda kv: _parse_hhmm(kv[0])):
            if len(pairs) >= 2:
                pet_task_names = ", ".join(f"{p.name}: {t.title}" for p, t in pairs)
                warnings.append(f"Conflict at {time_str}: {pet_task_names}")
        return warnings

    def mark_task_complete(self, pet_name: str, task_title: str, *, day: date | None = None) -> Task | None:
        """
        Mark the first matching task complete for a specific pet (and handle recurrence).

        I match by title because it's easy for a beginner UI, but in a 'real' app I'd use IDs.
        """
        if day is None:
            day = date.today()

        pet = self.owner.get_pet(pet_name)
        if pet is None:
            raise ValueError(f"Pet not found: {pet_name}")

        for task in pet.tasks_for_date(day, include_completed=True):
            if task.title.strip().lower() == task_title.strip().lower():
                return pet.mark_task_complete(task)

        raise ValueError(f"Task not found for {pet.name} on {day}: {task_title}")

    def build_daily_plan(
        self,
        *,
        day: date | None = None,
        time_budget_minutes: int | None = None,
        prioritize: bool = True,
    ) -> dict[str, object]:
        """
        Build a schedule for the day and return a structured result.

        Output shape is intentionally UI-friendly (tables + warnings).
        """
        if day is None:
            day = date.today()

        items = self.get_tasks(day)
        ordered = self.sort_by_priority_then_time(items) if prioritize else self.sort_by_time(items)

        selected: list[tuple[Pet, Task]] = []
        total = 0
        for pet, task in ordered:
            if time_budget_minutes is not None and total + task.duration_minutes > time_budget_minutes:
                continue
            selected.append((pet, task))
            total += task.duration_minutes

        conflicts = self.detect_conflicts(selected)
        return {
            "day": day,
            "tasks": selected,
            "total_minutes": total,
            "conflicts": conflicts,
        }

