# CreditPath

CreditPath helps Indian borrowers understand their credit score (CIBIL-style, 300–900), take the actions that improve it most, and see what a better score saves them on loans.

> **The score is an estimate.** CreditPath uses its own explainable model, not the CIBIL algorithm. All data is mock data for fictional personas.

## Quick start

Requires Docker Desktop.

```sh
docker compose up -d --build --wait
```

| What | URL |
|---|---|
| App | http://localhost:5173 |
| API docs | http://localhost:8000/docs |
| Health (through the frontend proxy) | http://localhost:5173/api/v1/health |
| RabbitMQ management | http://localhost:15672 (user `creditpath`, password `creditpath`) |

A `.env` file is optional. Copy `.env.example` to change ports or credentials.

With `make` installed: `make up`, `make test`, `make lint`, `make down`, and `make help` for the rest.

## Architecture

- **frontend/**: React, TypeScript, Vite, Tailwind, TanStack Query. The Vite dev server proxies `/api` to the backend.
- **backend/**: FastAPI, SQLAlchemy, Pydantic, on PostgreSQL.
- **worker/**: RabbitMQ consumer for reminders. Rejected messages go to a dead-letter queue.

`GET /api/v1/health` reports the database, the broker, and whether the worker is consuming. The sidebar shows the result.

See [CLAUDE.md](CLAUDE.md) for the full design, conventions and roadmap.

## Score model assumptions

The score is `300 + 600 × Σ(weight × factor score)`, where each factor score is between 0 and 1. The weights are our assumptions, loosely based on publicly described bureau practice:

| Factor | Weight |
|---|---|
| Payment history | 35% |
| Credit utilisation | 30% |
| Credit age | 15% |
| Credit mix | 10% |
| Hard enquiries | 10% |

Loan interest rates by score tier are illustrative, not lender offers.

## Development

```sh
docker compose run --rm --no-deps backend pytest -q
docker compose run --rm --no-deps worker pytest -q
cd frontend && npm install && npm test
```

Regenerate the frontend API types after changing a backend schema (the backend must be running): `cd frontend && npm run gen:api`.
