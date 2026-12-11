# Project Rules

## Scope and milestones

- This repository is AI Gaming Newsroom V2. Work only inside this repository unless the owner explicitly authorizes another path.
- Follow the active milestone scope. Do not implement future scraping, AI generation, image generation, frontend, object storage, or publishing features early.
- Do not use Docker, Docker Compose, WSL, Kubernetes, administrator privileges, public tunnels, or globally installed project tools.
- Do not change global Node.js, persistent Windows environment variables, or services/configuration belonging to other projects.
- Do not publish articles, push Git changes, or use paid AI APIs without explicit authorization.

## Architecture boundaries

- FastAPI owns business logic, validation, persistence, and stable API contracts.
- The current n8n 2.x candidate is inactive and must not be installed or executed. Prefect is only an evaluated candidate until its dependency security gate passes; keep business rules and durable domain state out of workflows.
- PostgreSQL objects must be namespaced to this project. Runtime application access must use a least-privilege application role, never a superuser.
- Any future orchestrator metadata store must be project-local and separate from authoritative application data.
- Keep API and workflow contracts explicit and versioned where needed.

## Security requirements

- Bind development services to `127.0.0.1` unless an approved requirement says otherwise.
- Never commit credentials, real `.env` files, encryption keys, n8n SQLite data, exports containing credentials, or generated/private assets.
- Never print secrets, put them in command-line arguments/history, disable TLS verification, or weaken host security controls.
- Pin direct tool versions and retain lockfiles. Review advisories before installing or upgrading runtime dependencies.
- Scripts must check port ownership and stop only processes that the project started and recorded.
- Do not run n8n or untrusted workflow code while its recorded gate is blocked. Public tunnels remain prohibited.

## Code and verification

- Keep modules small and dependencies minimal. Add dependencies only for an in-scope requirement.
- Write behavior tests before implementation code and verify expected failures before making them pass.
- Run focused checks while working and the complete requested verification set before closing a milestone. Report skipped and blocked checks honestly.
- Never weaken or remove an assertion to make a failing check pass.
- Keep migrations small, reversible where practical, and limited to designed foundation metadata.

## Milestone execution policy

- Execute milestones in dependency order and keep an evidence-backed status for each acceptance criterion.
- A blocker in one subsystem does not stop safe independent work.
- Stop an install or service execution when a relevant unresolved security issue or resource guardrail breach is found.
- Reassess exact dependency lockfiles and advisories before installing a workflow runtime; do not bypass a failed gate with overrides, force flags, or unverified forks.
- Ask for manual local actions when credentials or account setup are required; do not request passwords in chat.
- Do not start M1 until M0 has been closed with a verified report.
