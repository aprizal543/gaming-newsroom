# ADR-002: Native Windows Development

- **Status:** Accepted for M0.
- **Context:** The workstation constraints prohibit Docker, Docker Compose, WSL, and Kubernetes.
- **Decision:** Run Python, PostgreSQL client tools, and n8n directly on Windows. Use the existing PostgreSQL 17 service without changing its configuration.
- **Consequences:** Scripts must handle Windows process ownership and local paths. Native n8n lifecycle and packaging risks remain explicit and are not a production decision.
- **Review trigger:** Reassess only when deployment constraints change and the owner authorizes a new execution environment.
