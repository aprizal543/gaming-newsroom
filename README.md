# AI Gaming Newsroom V2

Workspace native Windows untuk newsroom game dengan FastAPI, dashboard React/TypeScript, dan workflow runner Python yang sederhana.

## Status M0.3

- Automation: `M0_3_PARTIAL_WITH_VERIFIED_BLOCKERS`.
- Frontend: `FE_M1_PARTIAL_WITH_VERIFIED_BLOCKERS` (prototype only).
- Backend FastAPI dan dashboard interaktif tersedia.
- APScheduler 3.11.3 **tidak dipasang** karena advisory upstream HIGH GHSA-2r6w-vc63-g3hx belum memiliki patch yang ditemukan pada 2026-12-11. Gate tercatat di `infrastructure/automation/security-gate.json`.
- Native PostgreSQL polling scheduler and single worker have dispatched and completed scheduled plus manually queued WF-00 runs. Mutation API requires `AUTOMATION_API_TOKEN` with at least 32 characters and fails closed when absent/weak. Dashboard write controls remain disabled. APScheduler stays inactive/blocked.
- Database `gaming_newsroom_db` dan least-privilege role `gaming_newsroom_app` sudah diverifikasi. Alembic head adalah `20261211_0004`; liveness dan readiness live HTTP 200.
- Dashboard has explicit DEMO and LIVE modes. LIVE reads health and PostgreSQL-backed automation state; errors never fall back to demo fixtures. See [M0.3 report](docs/milestones/M0_3_VERIFICATION_REPORT.md).
- Laporan milestone terdahulu tetap menjadi bukti historis: [M0](docs/milestones/M0_VERIFICATION_REPORT.md), [M0.1](docs/milestones/M0_1_VERIFICATION_REPORT.md).

## Lingkungan lokal

Windows 11 native, Python 3.12 melalui `uv`, dan Node.js 24 portable di `.runtime/node`. Node global tidak diubah. Docker, WSL, Kubernetes, n8n dan Prefect tidak digunakan.

Persiapkan runtime terisolasi:

```powershell
. .\scripts\activate-runtime.ps1
Push-Location .\apps\backend
uv sync --locked
Pop-Location
Push-Location .\apps\dashboard
pnpm install --frozen-lockfile
Pop-Location
```

Start API dan dashboard pada loopback:

```powershell
.\scripts\preflight.ps1
.\scripts\start-dev.ps1
.\scripts\health-check.ps1
```

API berada di `http://127.0.0.1:8000`, dashboard di `http://127.0.0.1:5173`. Allowlisted WF-00 dapat dieksekusi oleh worker native dengan state tersimpan di PostgreSQL. Scheduler belum aktif; gate APScheduler mencegah recurring schedules. `stop-automation.ps1` menggunakan stop-file terverifikasi untuk menghentikan worker proyek secara graceful.

Opt-in native runtime (APScheduler tidak digunakan):

```powershell
.\scripts\start-dev.ps1 -IncludeAutomation
.\scripts\health-check.ps1
.\scripts\stop-dev.ps1
```

The scheduler supports fixed intervals only and coalesces missed intervals to one due occurrence. Run/cancel/schedule mutation endpoints require the local bearer token; dashboard controls remain disabled. Native Linux invocation and its environment requirements are documented in [NATIVE_WORKFLOW_ENGINE.md](docs/architecture/NATIVE_WORKFLOW_ENGINE.md), but Linux operation is not verified.

## M0.4 n8n reassessment

n8n reassessment is owner-approved, but the exact dependency audit currently blocks installation and execution (`N8N_SECURITY_GATE_BLOCKED`). n8n is not installed, no listener or n8n database exists, and no workflows were imported or run. The native dispatcher, scheduler, worker, database state and API remain preserved fallbacks. See [security reassessment](docs/security/N8N_SECURITY_REASSESSMENT.md), [architecture decision](docs/decisions/ADR-008-N8N-HYBRID-ORCHESTRATION.md), and [M0.4 report](docs/milestones/M0_4_VERIFICATION_REPORT.md).

Database readiness mengembalikan 503 bila koneksi proyek tidak tersedia. Provisioning aktif dan statusnya diverifikasi di [M0.2 verification report](docs/milestones/M0_2_VERIFICATION_REPORT.md). Petunjuk provisioning tetap di [M0_DATABASE_SETUP.md](docs/milestones/M0_DATABASE_SETUP.md); jangan mengirim password melalui chat.

## Dashboard

- `/dashboard`: pulse editorial dan status layanan.
- `/discovery`: fixture pencarian, filter game/kategori dan sortir.
- `/articles` dan `/articles/:id`: daftar dan detail fixture.
- `/visuals`: preview layout lokal; tidak menghasilkan aset gambar.
- `/editorial`: keputusan hanya mengubah tampilan demo lokal.
- `/workflows`: registry prototype; tidak ada workflow yang benar-benar dijalankan dari UI.
- Route lain tersedia sebagai halaman terbatas dengan status implementasi yang jelas.

Mode LIVE tidak pernah beralih diam-diam ke fixture. Automation API menyediakan pembacaan status/workflow/run/schedule; mutation API memerlukan bearer authentication, sedangkan kontrol perubahan di dashboard tetap nonaktif. Token operator yang ada tidak digunakan untuk n8n.

## Verifikasi

```powershell
.\scripts\test-all.ps1
```

Dokumentasi teknis dan keputusan ada di `docs/architecture`, `docs/decisions`, `docs/design`, dan `docs/milestones`. Batas backend dan frontend serta blocker terverifikasi tercatat pada [laporan M0.2](docs/milestones/M0_2_VERIFICATION_REPORT.md) dan [handoff M1](docs/milestones/M1_HANDOFF.md).
