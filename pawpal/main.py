from datetime import date

from pawpal_system import Owner, Pet, Scheduler, Task


def _print_schedule(plan: dict) -> None:
    """Simple CLI output so I could verify behavior before touching Streamlit."""
    print(f"\nToday's Schedule ({plan['day']}):")
    print("-" * 60)

    tasks = plan["tasks"]
    if not tasks:
        print("No tasks scheduled.")
        return

    for pet, task in tasks:
        # I used ASCII here so it prints cleanly on Windows terminals (no encoding errors).
        status = "[x]" if task.completed else "[ ]"
        print(
            f"{task.time}  {status}  {pet.name}  |  {task.title} "
            f"({task.duration_minutes} min, {task.priority}, {task.frequency})"
        )

    print("-" * 60)
    print(f"Total planned time: {plan['total_minutes']} minutes")

    if plan["conflicts"]:
        print("\nWarnings:")
        for w in plan["conflicts"]:
            print(f"- {w}")


def main() -> None:
    # I used two pets so I could test the "owner has many pets" relationship.
    owner = Owner(name="Nia")
    mochi = Pet(name="Mochi", species="dog")
    luna = Pet(name="Luna", species="cat")
    owner.add_pet(mochi)
    owner.add_pet(luna)

    today = date.today()

    # Intentionally added out-of-order times to verify sorting works.
    mochi.add_task(
        Task(
            title="Morning walk",
            time="07:30",
            duration_minutes=25,
            priority="high",
            frequency="daily",
            due_date=today,
        )
    )
    mochi.add_task(
        Task(
            title="Breakfast",
            time="08:00",
            duration_minutes=10,
            priority="high",
            frequency="daily",
            due_date=today,
        )
    )
    luna.add_task(
        Task(
            title="Litter box",
            time="08:00",  # Same time as Mochi's breakfast -> should trigger conflict warning.
            duration_minutes=5,
            priority="medium",
            frequency="daily",
            due_date=today,
        )
    )
    luna.add_task(
        Task(
            title="Play time",
            time="18:30",
            duration_minutes=15,
            priority="low",
            frequency="once",
            due_date=today,
        )
    )

    scheduler = Scheduler(owner)
    plan = scheduler.build_daily_plan(day=today, time_budget_minutes=90, prioritize=True)
    _print_schedule(plan)


if __name__ == "__main__":
    main()

