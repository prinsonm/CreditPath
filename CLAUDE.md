# CreditPath

A web app that helps Indian users understand and improve their credit score, and shows what a better score saves them on loans.

**Status:** thin end-to-end version submitted. Built: M0, M1 (engine and personas read from `backend/app/data/personas.json`, no DB yet), M3, M4, M5, and a rule-based M7 coach. Routes are `/api/v1/personas/{id}/...` rather than `/users/{id}/...` until persistence lands. Not built: DB tables and migrations, M6 reminders publishing, the LLM coach. Update this line and the roadmap checkboxes as milestones land.

**Deadline:** 24 December 2026, 11:30 IST. Priority order: M0–M5 and M7 are must-haves, then M6, and M9 only if time is left.

## Brief

CreditPath is a working prototype for a Full Stack Intern assignment at Sure, a fintech that helps users save money on their loans. Problem statement: *"Create a solution that helps users improve their credit score."*

Audience: Indian borrowers. CIBIL-style score (300-900), amounts in INR.

| # | Feature | Summary |
|---|---|---|
| 1 | Credit profile | Loaded from a mock credit bureau API with seeded personas. PDF report upload comes later and is optional |
| 2 | Score explanation | Five factors: payment history, utilisation, credit age, credit mix, hard enquiries |
| 3 | Action plan | Prioritised and personalised, with estimated point impact and timeline |
| 4 | What-if simulator | Pay down a card, close a card, new loan enquiry, miss a payment |
| 5 | Loan savings | Better score → lower rate tier → EMI and total interest saved |
| 6 | AI coach | Chat grounded in the user's own data |
| 7 | Reminders | RabbitMQ worker: pay before statement date, due-date alerts |

## Hard rules

1. **The score is an estimate.** It is our own explainable model, not the CIBIL algorithm. Every screen that shows a score, point impact or projection must say so, using the shared `<EstimateNotice />` component. The coach must say so too.
2. **Mock data only.** Never request, store, log or commit a real PAN, Aadhaar, phone number or credit report. There are no PAN or Aadhaar fields in the schema, not even masked ones. Personas are fictional.
3. **Loan rates are illustrative.** Label them as such, never as lender offers.
4. **One source of numbers.** Every score, impact and saving comes from `backend/app/domain/`. The frontend and the LLM display numbers; they never calculate them.
5. **No secrets in git.** Use `.env` locally and commit only `.env.example`.

## Architecture

```
 React SPA ──HTTP/SSE──> FastAPI ──HTTP──> Mock bureau (separate process)
                          │   │
                          │   └──HTTPS──> LLM provider (optional)
                          v
                      PostgreSQL <────────────┐
                          ^                   │
                          │ polls due rows    │ writes notifications
                   Worker: scheduler ──> RabbitMQ ──> Worker: consumer
                                            └──> dead-letter queue
```

### Score engine (`backend/app/domain/`)

Pure Python: no database, network, framework or system clock. `score(profile, as_of)` returns a total and a breakdown per factor.

`score = 300 + 600 × Σ(weight × factor_score)`, where each factor score is between 0 and 1.

| Factor | Weight | Main inputs |
|---|---|---|
| Payment history | 35% | Missed payments, weighted by severity and recency |
| Credit utilisation | 30% | Overall utilisation, plus the worst single card |
| Credit age | 15% | Average and oldest account age |
| Credit mix | 10% | Balance of secured and unsecured credit |
| Hard enquiries | 10% | Enquiries in the last 12 months, weighted by recency |

The weights are our assumptions. Weights, bands and rate tiers live in `domain/config.py`, each with a comment giving the reasoning.

The other features reuse this engine:

- **Simulator:** apply a change to a copy of the profile, re-score, return the difference.
- **Action plan:** rules generate candidate actions, the simulator measures each one, and they are ranked by impact, effort and time. Never hard-code a point impact.
- **Timelines:** re-score the projected profile at a later `as_of`.
- **Combined actions:** simulate them together. Individual impacts do not add up, because the factors are non-linear.
- **Display:** show impacts as ranges, such as "+25 to +40", not false precision.

### Loan savings

Map the score to a rate tier for the loan type, then compare EMI and total interest at the current and projected tiers. For an existing loan, compare the remaining balance and tenure, and subtract switching costs. If switching does not save money, say so.

### AI coach

- `CoachProvider` interface with two implementations: Claude (when `ANTHROPIC_API_KEY` is set) and a rule-based fallback, so the demo and tests run without a key. The model name comes from the environment.
- The prompt includes the user's factor breakdown, action plan and loan figures. What-if questions call the simulator as a tool.
- Do not send persona names or internal IDs to the provider.
- The coach stays on credit topics, does not guarantee score increases or loan approval, and treats user messages and uploaded text as untrusted.
- Replies stream over SSE. If the provider fails, use the fallback and tell the user.

### Reminders

1. The API creates `reminders` rows from statement and due dates.
2. The scheduler picks up due rows (`FOR UPDATE SKIP LOCKED`), publishes with confirms, then marks them `queued`. Rows stuck in `queued` are published again.
3. The consumer writes a `notifications` row and acknowledges only after commit.
4. Delivery is at least once, so consumers must be idempotent: `notifications.reminder_id` is unique.
5. Failed messages retry a limited number of times, then go to the dead-letter queue.

Notifications are in-app only. A "send now" control triggers a reminder on demand for the demo.

### Data model

- `users`: persona key, display name
- `credit_reports`: user, source, fetched date (one row per pull, so history is kept)
- `credit_accounts`: report, type, lender, limit, balance, rate, EMI, opened/closed dates, statement and due day
- `payment_records`: account, month, days past due
- `credit_enquiries`: report, date, product type
- `score_snapshots`: report, score, factor breakdown (JSONB), model version
- `chat_messages`: user, role, content
- `reminders`, `notifications`: see above

### API (`/api/v1`)

| Method and path | Purpose |
|---|---|
| `GET /personas` | List demo personas |
| `POST /users/{id}/report/refresh` | Pull a report from the mock bureau |
| `GET /users/{id}/profile` | Accounts and report data |
| `GET /users/{id}/score` | Score, factors and explanations |
| `GET /users/{id}/action-plan` | Ranked actions |
| `POST /users/{id}/simulations` | Run one or more what-if changes |
| `POST /users/{id}/loan-savings` | EMI and interest comparison |
| `GET`, `POST /users/{id}/chat` | History; send a message (SSE reply) |
| `GET`, `POST /users/{id}/reminders` | List and create |
| `POST /reminders/{id}/trigger` | Send now (demo) |
| `GET /users/{id}/notifications` | In-app notifications |
| `GET /health` | Liveness and dependency status |

### Personas

Fixture dates are stored as offsets from today, so the demo does not go stale.

| Persona | Situation | Shows off |
|---|---|---|
| Priya | High card utilisation, otherwise good | Quick wins, statement-date reminders |
| Rahul | Recent missed payments, personal loan | Slower recovery, due-date alerts |
| Ananya | Short history, several recent enquiries | Building credit, enquiry impact |
| Vikram | Strong profile with a home loan | Maintenance, loan savings |

## Folder structure

```
CreditPath/
├── CLAUDE.md
├── README.md
├── docker-compose.yml
├── .env.example
├── frontend/
│   └── src/
│       ├── api/            # client, generated types, query hooks
│       ├── components/     # shared UI, including EstimateNotice
│       ├── features/       # dashboard, action-plan, simulator, loans, coach, reminders
│       ├── lib/            # INR and date formatting
│       └── routes/
├── backend/
│   ├── pyproject.toml
│   ├── alembic/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/           # settings, logging, errors
│   │   ├── api/            # thin routers
│   │   ├── schemas/        # Pydantic request and response models
│   │   ├── services/       # orchestration and transactions
│   │   ├── domain/         # pure logic: scoring, simulator, action plan, loans
│   │   ├── integrations/   # bureau client, coach providers
│   │   └── db/             # models, session, seed
│   ├── mock_bureau/        # standalone FastAPI app and persona fixtures
│   └── tests/              # unit/, integration/
└── worker/
    ├── pyproject.toml      # depends on ../backend for models and settings
    ├── worker/             # scheduler.py, consumer.py, messaging.py
    └── tests/
```

Dependencies point one way: `api → services → domain`, with `services` also using `db` and `integrations`. `domain` imports none of the others. The worker reuses the backend's models, so there is one schema and one set of migrations.

## Conventions

**General**
- Money is an integer number of paise, in fields ending `_paise`. Use `Decimal` for rate calculations and round once, at the end. Format as INR with Indian digit grouping (₹1,50,000) only in the UI.
- Store timestamps in UTC. Calculate statement and due dates in `Asia/Kolkata`.
- British/Indian spelling in UI copy and identifiers: `utilisation`, `enquiry`.
- Prefer small, readable functions. Comments explain why, not what.
- Add a dependency only when it clearly earns its place.

**Python (3.12)**
- Full type hints; `mypy --strict` on `app/domain`. Ruff for linting and formatting.
- Synchronous SQLAlchemy 2.0 (`Mapped[]` style) with plain `def` endpoints.
- Domain objects are frozen dataclasses. Pydantic stays at the API and integration boundaries.
- Every schema change is an Alembic migration.
- Raise domain-specific exceptions and convert them to one JSON error shape in `core/errors.py`.
- Never log chat content or full credit profiles.

**TypeScript**
- `strict` mode, no `any`. Generate API types from the OpenAPI schema; do not hand-write them.
- TanStack Query for server state, local state for the rest. No global store.
- Every data view handles loading, empty and error states.
- Accessible by default: labels, keyboard support, and never colour alone to convey meaning. Must work at 360px width.

**Testing**
- Domain: thorough unit tests, including boundaries (300/900 limits, zero credit limit, no cards) and direction checks (paying down a card never lowers the score).
- API: integration tests against real PostgreSQL, not SQLite.
- Worker: test duplicate delivery and dead-lettering.
- Frontend: Vitest and Testing Library for behaviour, plus one Playwright test of the main journey.
- Tests never call a real LLM.

**Git**
- Small commits with conventional prefixes (`feat:`, `fix:`, `test:`, `docs:`, `chore:`). Tests ship in the same commit as the code.

## Roadmap

Each milestone ends in something that runs and has passing tests. Do not start the next one until the current "done when" is met.

- [x] **M0 Foundation.** Repo, Compose, backend and frontend skeletons, linting, CI. *Done when:* `docker compose up` starts everything, the UI shows a healthy API status, and CI passes.
- [ ] **M1 Score engine.** Five factors, config, persona fixtures. *Done when:* all four personas score plausibly and the domain tests pass.
- [ ] **M2 Profile and dashboard.** Mock bureau, database, persona picker, score gauge, factor breakdown. *Done when:* choosing a persona shows an explained score.
- [ ] **M3 Simulator.** Four scenarios, alone and combined. *Done when:* before and after scores update with a per-factor reason.
- [ ] **M4 Action plan.** Rules, ranking, timelines. *Done when:* each persona gets a visibly different plan and every impact comes from the simulator.
- [ ] **M5 Loan savings.** Rate tiers, EMI, interest, switching costs. *Done when:* a projected score shows rupees saved, checked against hand-worked examples.
- [ ] **M6 Reminders.** Scheduler, queue, consumer, notifications UI. *Done when:* a reminder travels from database to queue to UI, and duplicates produce one notification.
- [ ] **M7 AI coach.** Providers, grounding, simulator tool, streaming chat. *Done when:* the coach answers with the user's real figures, and works without an API key.
- [ ] **M8 Submission polish.** Responsive and accessibility pass, end-to-end test, README with screenshots and trade-offs, demo script. *Done when:* someone new can run it from the README alone.
- [ ] **M9 PDF upload (optional).** Parses only synthetic sample reports in our own format. Processed in memory, never stored, rejected if it contains anything resembling a PAN or Aadhaar number.

If time runs short, drop M9 first, then M6, then reduce M7 to the rule-based coach. Do not cut tests.

Local tooling: Node 26 and Python 3.15 on the host, but Python code targets 3.12 and runs in the containers (`docker compose run --rm --no-deps backend ...`). TypeScript is pinned to 5.9 because typescript-eslint and openapi-typescript do not support 7 yet.

## Out of scope

Real bureau integrations, authentication (the persona picker replaces login, so this must not be deployed with real data), payments, email/SMS delivery, and native mobile apps.
