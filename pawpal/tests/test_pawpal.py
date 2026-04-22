from datetime import date, timedelta

import pytest

from pawpal_system import Owner, Pet, Scheduler, Task


def test_task_mark_complete_changes_status():
    task = Task(title="Feed", time="09:00", duration_minutes=5, priority="high")
    assert task.completed is False
    task.mark_complete()
    assert task.completed is True


def test_add_task_increases_pet_task_count():
    pet = Pet(name="Mochi", species="dog")
    assert len(pet.tasks) == 0
    pet.add_task(Task(title="Walk", time="07:30", duration_minutes=20))
    assert len(pet.tasks) == 1


def test_sorting_returns_chronological_order():
    owner = Owner(name="Nia")
    pet = Pet(name="Mochi", species="dog")
    owner.add_pet(pet)

    today = date.today()
    pet.add_task(Task(title="Late", time="18:00", duration_minutes=5, due_date=today))
    pet.add_task(Task(title="Early", time="08:00", duration_minutes=5, due_date=today))
    pet.add_task(Task(title="Middle", time="12:00", duration_minutes=5, due_date=today))

    scheduler = Scheduler(owner)
    items = scheduler.get_tasks(today)
    ordered = scheduler.sort_by_time(items)
    assert [t.title for _, t in ordered] == ["Early", "Middle", "Late"]


def test_daily_recurrence_creates_follow_up_task_tomorrow():
    today = date.today()
    pet = Pet(name="Mochi", species="dog")
    daily = Task(
        title="Meds",
        time="08:15",
        duration_minutes=2,
        priority="high",
        frequency="daily",
        due_date=today,
    )
    pet.add_task(daily)

    follow_up = pet.mark_task_complete(daily)
    assert daily.completed is True
    assert follow_up is not None
    assert follow_up.completed is False
    assert follow_up.due_date == today + timedelta(days=1)


def test_conflict_detection_flags_duplicate_times():
    owner = Owner(name="Nia")
    mochi = Pet(name="Mochi", species="dog")
    luna = Pet(name="Luna", species="cat")
    owner.add_pet(mochi)
    owner.add_pet(luna)

    today = date.today()
    mochi.add_task(Task(title="Breakfast", time="08:00", duration_minutes=5, due_date=today))
    luna.add_task(Task(title="Litter box", time="08:00", duration_minutes=5, due_date=today))

    scheduler = Scheduler(owner)
    items = scheduler.get_tasks(today)
    warnings = scheduler.detect_conflicts(items)
    assert any("Conflict at 08:00" in w for w in warnings)

