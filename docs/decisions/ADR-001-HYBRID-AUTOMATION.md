# ADR-001: Hybrid Automation

- **Status:** Accepted for M0 architecture.
- **Context:** Workflow coordination and durable application behavior need different change and test boundaries.
- **Decision:** n8n coordinates calls and schedules; FastAPI owns validation, domain behavior, and PostgreSQL access.
- **Consequences:** API behavior is independently testable and workflows remain thin. Integration uses explicit HTTP contracts and each system has separate persistence.
- **Review trigger:** Revisit if workflow-only behavior becomes difficult to observe or if an alternative orchestration engine is selected.
