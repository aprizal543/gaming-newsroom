# M0.4 Blocker Register

| ID | Severity | Blocker | Evidence / resolution condition |
|---|---|---|---|
| N8N-01 | Critical | Exact n8n 2.50.9 graph contains unresolved Critical/High audit findings | 2,358 entries; 32 Critical, 75 High; applicability is not disproven for all paths. Reassess patched supported graph; do not install before gate PASS. |
| N8N-02 | High | npm distribution remains 2.x; 3.x official installation path requires Docker, prohibited here | Official docs reviewed; no suitable native 3.x npm candidate identified. |
| N8N-03 | High | No scoped n8n-to-FastAPI service identity or enqueue-only API | Existing operator bearer authorizes broad mutations. Implement narrow auth and external execution/run reference before integration. |
| N8N-04 | High | No isolated n8n database/runtime role | Not provisioned because security gate is blocked. Future separate role/db requires administrator action and validated migration semantics. |
| N8N-05 | High | Worker does not renew its 90-second lease during handler execution | WF-00 short checks do not establish long-run safety; implement/verify renewal and cancellation/timeout semantics before long handlers. |
| N8N-06 | High | Static WF-00 JSON not validated/imported/executed | No installed runtime; active false; no credentials. |
| N8N-07 | Medium | Native scheduler and proposed n8n schedules could duplicate occurrences if ownership overlaps | Require per-workflow exclusive owner transition and idempotency/correlation tests before activation. |
| N8N-08 | Medium | PG17 compatibility, Windows runtime, commercial/client-facing license scenario unverified | Documentation review only; runtime and any client-facing terms need verification. |

No Windows Task Scheduler task was registered, no systemd timer activated, and no database or role was provisioned. Native fallback implementations remain intact.
