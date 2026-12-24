"""Print each persona's score, factors and plan: `python -m scripts.persona_report`."""

from app.domain.action_plan import build_action_plan
from app.domain.scoring import score
from app.services.personas import list_personas, load_profile, today_ist


def main() -> None:
    today = today_ist()
    for persona in list_personas():
        profile = load_profile(persona.id, today)
        result = score(profile, today)
        plan = build_action_plan(profile, today)
        factors = ", ".join(f"{f.key} {f.points}/{f.max_points}" for f in result.factors)
        print(f"{persona.name}: {result.score} ({result.band}) | {factors}")
        for action in plan.actions:
            print(f"   +{action.points:>3}  {action.title}")
        print(f"   projected: {plan.projected.score} in {plan.projected_months} months")


if __name__ == "__main__":
    main()
