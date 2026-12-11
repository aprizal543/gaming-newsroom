# ADR-004: Workflow Engine Lifecycle

- **Status:** Accepted as a development-only decision for M0.
- **Context:** n8n 3.x and later are not published to npm; npm installation remains on the last 2.x release.
- **Decision:** If security and compatibility gates pass, pin the current patched 2.x npm release for local M0 development. Keep core logic in FastAPI and contracts in Git. Do not make a production lifecycle commitment for native n8n 2.x.
- **Consequences:** The project can verify orchestration locally while retaining a migration boundary. Security advisories and npm release availability must be rechecked before each update.
- **Review trigger:** Reassess before production planning, if 2.x support ends, or if n8n's npm distribution policy changes.
