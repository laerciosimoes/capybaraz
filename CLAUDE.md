# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Purpose

Biohacking.AI is a **Ubiquitous Telehealth** platform — health as a continuous state, not episodic clinical events. It integrates AI agents, connected devices, and continuous data analysis delivered across web, Android, and iOS.

**Capybaraz** is a secondary product: a Brazilian social health network (`apps/capybaraz-web`, `apps/capybaraz-mobile`, `services/capybaraz-community`), targeting pt-BR users exclusively.

---

## Repository Structure

```
apps/
  capybaraz-web/       # Next.js 16 + TypeScript — Capybaraz social health web (:3001)
  capybaraz-mobile/    # Flutter 3.x + Riverpod 2.x — Capybaraz Android & iOS

services/
  capybaraz-community/   # :8011 — Capybaraz social features (DB: biohacking_capybaraz)

docs/DECISIONS.md            # ADR log — read before proposing architectural changes
```

---

## Commands

### Full Stack (Docker)

```bash
cp .env.example .env
docker compose up -d                   # infra + all microservices (nginx gateway :80)
docker compose --profile full up -d    # + biohacking-web :3000 and capybaraz-web :3001
```

See `apps/capybaraz-web/CLAUDE.md`, `apps/capybaraz-mobile/CLAUDE.md`, and `services/capybaraz-community/CLAUDE.md` for per-app/service commands.

---

## Architecture

### Data Flow

**Next.js never connects to a database.** All data flows:

```
Browser → Next.js (UI/routing) → nginx gateway (:80) → microservices (FastAPI + PostgreSQL)
```

- `app/api/` routes: validate input → call a microservice → return JSON. No business logic.
- Server Actions: validate with Zod → forward JWT → call microservice → `revalidatePath()`. Nothing else.
- Client fetching: TanStack Query v5 (`useQuery`/`useMutation`). Wrap tree with `QueryProvider`.
- Auth: Firebase Authentication
- `API_URL` points to `http://localhost/api/v1` (nginx gateway, not a service directly).

### Backend — Hexagonal Architecture + DDD

Every microservice under `services/` follows this structure:

```
<bounded-context>/
  domain/
    entities/          # Aggregates — pure Python, zero framework imports
    value_objects/     # Immutable value types
    ports/             # abc.ABC interfaces (in/out ports)
    services/          # Domain services — orchestrate entities, no I/O
  application/
    use_cases/         # One class per use case; imports domain + ports only
    dtos/              # Plain dataclasses or Pydantic DTOs
  infrastructure/
    repositories/      # Implements output ports with SQLModel/SQLAlchemy
    external/          # Third-party adapters (Stripe, OpenAI, etc.)
  presentation/
    routers/           # FastAPI route handlers — thin, call use cases only
    schemas/           # Pydantic request/response schemas
```

**Dependency rule:** domain ← application ← infrastructure/presentation. Inner layers never import outer layers.

- `domain/` has zero imports from `infrastructure/` or `presentation/`.
- Only `infrastructure/repositories/` imports SQLModel.
- Use SQLAlchemy `text()` for analytics, window functions, or PostgreSQL-specific queries.
- **Async database:** All services use `create_async_engine` with `asyncpg`. `DATABASE_URL` must use the `postgresql+asyncpg://` scheme. Never use `psycopg2` with the async engine.

### Frontend — Feature-Sliced Design (FSD)

Both `biohacking-web` and `capybaraz-web` follow FSD:

```
app/              # App Router — thin routing/layout only
features/         # Self-contained feature modules
  <feature>/
    components/
    hooks/
    api/
    types/
shared/           # Cross-feature primitives: UI, hooks, utils, types
```

### Capybaraz — Bounded Context Rules

- **`capybaraz-web`**: pt-BR only. Single locale prefix `/pt/`. No locale switcher. `messages/pt.json` is the only locale file. Deviates intentionally from biohacking-web i18n.
- **`capybaraz-community`**: Separate microservice (:8011, DB `biohacking_capybaraz`). Integrates with firebase authentication for JWT and `biohacking-finance` for subscription tiers. Lead quota: STARTER=10, PRO=30, CLINIC=∞. Feed scoring: `recency=1/(hours+2)^1.5 + 0.1*(likes+2*comments+3*answers) + 0.3*has_professional_answer`.
- **`capybaraz-mobile`**: Flutter 3.x + Riverpod 2.x (StateNotifier) + GoRouter + Dio. Single Dart codebase for Android and iOS. `webview_flutter` for subscription/payment screens.

### Service Port Map

| Service | Port | Database |
|---|---|---|
| capybaraz-community | 8011 | biohacking_capybaraz |
| capybaraz-web | 3001 | — (no DB) |

`capybaraz-community` requires Redis (:6379).

---

## Coding Rules

### Universal: One Class Per File

Every file across TypeScript, Python, Kotlin, Swift, and Dart contains exactly **one class**. The filename must match the class name (`UserRepository.py`, `LoginForm.tsx`, `AssistantViewModel.kt`).

- Exception: utility modules with only free functions.
- `Screen`/`ViewModel` and `View`/`ViewModel` are always separate files.

### TypeScript

- Strict mode required. No `any` — if unavoidable, add an inline comment explaining why.
- `interface` for object shapes; `type` for unions/intersections.
- Define Zod schemas first; infer types: `z.infer<typeof schema>`.
- API response types come from `contracts/openapi/` — do not hand-write them.
- Path aliases always: `@/components`, `@/lib`, `@/hooks`, `@/features`. Never `../../` across directories.
- Default to Server Components. Add `'use client'` only for state, effects, or event listeners.
- UI components: `pnpm dlx shadcn@latest add <component>`. Do not hand-roll Radix UI wrappers.
- Tailwind utility classes only. No inline `style={{}}`.

### Python

- Linter/formatter: **ruff** (not flake8/black).
- Domain classes must be plain Python — no SQLModel, no FastAPI, no httpx.
- Port interfaces use `abc.ABC` with `@abstractmethod`.
- Use cases inject ports via constructor (no infrastructure imports).

### SonarLint (Python + TypeScript)

Claude must generate code that passes SonarLint clean. Key rules enforced in this project:

**Python**
- `datetime.now(timezone.utc)` — never `datetime.utcnow()` (S6903 / deprecated)
- Pydantic models use `model_config = ConfigDict(...)` — never inner `class Config` (S1874 / deprecated API)
- Never `raise Exception(...)` — always raise a specific exception type (S112)
- No `assert` statements outside `tests/` — use explicit `if / raise` instead (S101)
- Keep per-function cognitive complexity ≤ 15 — extract private helpers when needed (S3776)
- No unused local variable assignments (S1854)
- FastAPI routes: always use `Annotated[Type, Depends(...)]` — never `param: Type = Depends(...)` (S6901)
  ```python
  # correct
  async def endpoint(session: Annotated[AsyncSession, Depends(get_async_session)]): ...
  # wrong
  async def endpoint(session: AsyncSession = Depends(get_async_session)): ...
  ```

**TypeScript**
- No unreachable code after `return` / `throw` (S1763)
- No unused variable assignments (S1854)
- No empty `catch` blocks — at minimum re-throw or log (S108)

**Workflow — fixing existing warnings**
When SonarLint flags a file in VS Code, open the file and ask:
> "Fix the SonarLint warnings in this file"
Claude will read the file and apply the rules above. For bulk fixes across multiple files, paste the SonarLint issue list from the VS Code Problems panel.

### Design System

Shared across `biohacking-web` and `capybaraz-web`:

- Font: **Aldrich** (Google Fonts).
- Primary: Deep Navy `#172554` (`blue-950`), Tech Blue `#4E68B7`.
- `spinY` animation (DNA rotation) is defined in `tailwind.config.ts`.
- i18n in **biohacking-web**: `next-intl` with path-based routing. Locales: `pt`, `en` (default), `es`. Strings in `messages/{locale}.json`.
- i18n in **capybaraz-web**: `next-intl` is installed but only `/pt/` locale is used. No switcher.

### Mobile — Capybaraz (`apps/capybaraz-mobile/`)

See `apps/capybaraz-mobile/CLAUDE.md`.

---

## Security

- **NEVER use React 19.0.0–19.2.0.** Always use `react >= 19.2.1` (CVE-2025-55182 / React2Shell).
- Any `'use server'` directive must be audited for input validation before merging.
- `pnpm audit` must pass on every PR.

---

## ADR Log

Architectural decisions are recorded in `docs/DECISIONS.md`. Read it before proposing architectural changes.

Do not suggest packages not found in `package.json`, `pyproject.toml`, or `pubspec.yaml`.

---

## Active Specification

Feature work is planned under `specs/<NNN-feature-slug>/` (each directory holds a `plan.md` with feature-specific technologies, structure, and shell commands). CLAUDE.md intentionally never names a specific feature directory — that would go stale the moment the feature shipped or a teammate started the next one in a parallel worktree. Instead, resolve the active spec dynamically, in this order:

1. **Explicit override** — if `.claude/state/active-spec` exists, its contents name the active spec directory (set/cleared via `/spec use <name>` / `/spec clear`).
2. **Git branch** — if the current branch name matches, or is a prefix/suffix of, a directory name under `specs/`, use that spec.
3. **Discovery** — if exactly one directory exists under `specs/`, use it. If several exist and neither of the above resolved one, ask the user which to use (or suggest `/spec use <name>`).

Once resolved, read that spec's `plan.md` for feature-specific context before starting work. If no spec resolves and none is needed for the task, proceed without one.
