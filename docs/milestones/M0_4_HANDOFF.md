# M0.4 Handoff

## Decision

`M0_4_N8N_SECURITY_BLOCKED`. The exact candidate dependency audit does not satisfy the required Critical/High gate. n8n is not installed or running. Reassessment authorization did not waive the gate.

## Current state

- Native scheduler/dispatcher/worker and durable PostgreSQL automation remain preserved. The R1 report records actual one-shot dispatch and 42 backend tests passing; these are prior evidence, not rerun here.
- No n8n database, runtime credential, owner account, imported workflow, listener, or service credential was created.
- The workflow JSON is a draft only, inactive and credentialless. The current management API has no n8n-scoped enqueue credential or external execution reference.
- No persistent Windows or Linux scheduler was activated.

## Next safe actions

1. Reassess when an exact compatible distribution/lock graph clears the policy or a native supported release becomes available.
2. Before installation, validate Windows runtime support, PostgreSQL 17 support, licensing use case, settings and instance security controls.
3. Implement scoped enqueue authentication and durable n8n execution correlation, then verify exclusive per-workflow provider ownership.
4. Address worker lease renewal and cancellation/timeout semantics before adding long handlers.
5. Only after the gate passes: prepare isolated DB, secure loopback configuration, install exact audited lock, run instance audit, import inactive WF-00 and perform controlled end-to-end tests.

No owner action is required now. Do not provide credentials or override the gate.
