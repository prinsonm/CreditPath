# CreditPath

**Live demo: https://credit-path-dun.vercel.app/**

> The first load can take up to a minute: the free backend sleeps when idle and needs time to wake up. After that it responds normally.

A working prototype that helps Indian borrowers improve their credit score and shows what a better score saves them on loans.

> **The score is an estimate.** CreditPath uses its own explainable model, not the CIBIL algorithm. All data belongs to four fictional personas. No real PAN, Aadhaar or credit report is used anywhere.

## The problem

*"Create a solution that helps users improve their credit score."*

Most people only see a number. They don't know which part of their behaviour is holding it back, what to do first, how much it would help, or what it's worth in rupees. CreditPath answers those four questions.

## Approach

One pure-Python score engine (`backend/app/domain/`) produces every number in the app:

1. **Explain:** the score is split into five factors, each with points earned out of points available and a plain-language explanation that uses the user's own figures.
2. **Simulate:** the simulator applies a change (pay down a card, apply for credit, miss a payment, let time pass) to a copy of the profile and re-scores it.
3. **Plan:** rules propose candidate actions with exact rupee amounts. The simulator measures each one, and the top 3–5 are ranked by estimated point gain. Impacts are never hard-coded. When actions are combined they are simulated together, because their effects don't simply add up.
4. **Show the value:** the projected score maps to an indicative interest-rate tier, so the app can show EMI and total interest at today's score and at the projected score.

The frontend only displays these numbers; it never calculates them.

## How to run

You need Docker Desktop.

```sh
docker compose up -d --build --wait
```

Then open **http://localhost:5173** and pick a persona in the sidebar.

| What | URL |
|---|---|
| App | http://localhost:5173 |
| API docs | http://localhost:8000/docs |
| RabbitMQ management | http://localhost:15672 (user `creditpath`, password `creditpath`) |

To run the tests:

```sh
docker compose run --rm --no-deps backend pytest -q    # 43 tests
docker compose run --rm --no-deps worker pytest -q     # 7 tests
cd frontend && npm install && npm test                 # 4 tests
```

To print every persona's score and plan: `docker compose run --rm --no-deps backend python -m scripts.persona_report`.

## Live demo deployment

The hosted demo runs only the frontend (Vercel) and backend (Render). Personas come from JSON, so Postgres, RabbitMQ and the worker aren't deployed. `DEMO_MODE=true` makes `/health` report `"mode": "demo"`, and the sidebar shows "API healthy (demo mode)" instead of "degraded".

- **Backend:** [`render.yaml`](render.yaml) runs `uvicorn` on Render's `$PORT`, with `/health` as the health check.
- **Frontend:** [`frontend/vercel.json`](frontend/vercel.json) rewrites `/api/*` to the Render URL, so no CORS setup is needed. It also serves `index.html` for every route, so refreshing any page works.

On Render's free plan the API sleeps after about 15 minutes idle, and the first request can then take up to a minute.

## What's built

| Page | What it does |
|---|---|
| **Dashboard** | Persona picker, a 300–900 score gauge, five factor cards (points, rating, explanation, tip) and the estimate disclaimer |
| **Action plan** | 3–5 ranked actions, each with an exact rupee amount where relevant, steps, a timeframe, effort and a point range. Also shows the combined "if you follow the plan" score |
| **What-if simulator** | Pay down a card, apply for new credit, or miss a payment. Shows the before and after score and the change for each factor |
| **Loan savings** | Personal, car or home loan: indicative rate, EMI, total interest and total repaid at today's score vs the projected score, plus the amount saved |
| **Credit coach** | A rule-based chat that answers questions such as "why is my score low?" and "what should I do first?" from the user's own score and plan |

The four personas:

| Persona | Story | Estimated score now | After the plan |
|---|---|---|---|
| Rahul | High card utilisation (80%) | ~696 | ~832 |
| Priya | Thin file: one 9-month-old card | ~736 | ~779 |
| Amit | Two late payments this year | ~731 | ~804 |
| Sneha | Six credit applications in under a year | ~761 | ~849 |

Scores change slightly from day to day, because account ages are calculated relative to today.

**Infrastructure:** FastAPI backend, React + TypeScript + Tailwind frontend, PostgreSQL, RabbitMQ and a worker, all run with Docker Compose. The worker consumes from a durable `reminders` queue with a dead-letter queue. `/api/v1/health` reports the database, broker and worker, and the sidebar shows that status. GitHub Actions lints, type-checks and tests each package, then runs a `docker compose` smoke test.

## Scoring assumptions

The model is `score = 300 + sum of factor points`, where each factor earns `weight × 600 × value` and value is between 0 and 1. All weights, thresholds and rate tiers are in [`backend/app/domain/config.py`](backend/app/domain/config.py).

| Factor | Weight | How it's measured |
|---|---|---|
| Payment history | 35% | Late payments by severity (days past due) and age. They stop counting after 3 years |
| Credit utilisation | 30% | 70% overall card usage plus 30% the highest single card. Under 10% earns full marks; 30%+ starts to hurt |
| Credit age | 15% | Average account age (full marks at 7 years) and oldest account (full marks at 10 years) |
| Credit mix | 10% | Best with a secured loan (home, car, gold) alongside cards or unsecured loans |
| Hard enquiries | 10% | Applications in the last 6 months count fully; those 6–12 months ago count half |

These weights are **our assumptions**, loosely based on how bureaus publicly describe factor importance. They are not CIBIL's real weights. Point impacts are shown as a ±25% range to avoid false precision. Loan rates are **indicative** examples by score tier, not offers from any lender.

## What's next

- **Postgres persistence:** personas are currently read from [`backend/app/data/personas.json`](backend/app/data/personas.json). Next: SQLAlchemy models, Alembic migrations, report history and score snapshots.
- **Reminders:** the RabbitMQ worker and queues run, but nothing publishes to them yet. Next: a scheduler for "pay before statement date" and due-date reminders, in-app notifications and a "send now" demo button.
- **AI coach:** replace the rule-based answers with Claude, grounded in the same score and plan data and using the simulator as a tool, and keep the rule-based coach as a fallback.
- Closing a card in the simulator, an existing-loan refinance comparison with switching costs, an end-to-end browser test, and optional upload of synthetic PDF credit reports.
