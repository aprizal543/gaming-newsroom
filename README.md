# AI Gaming Newsroom V2

Foundasi lokal untuk sistem produksi berita gaming berbasis AI. Backend FastAPI menjadi fondasi aktif. M0.1 mengevaluasi engine workflow baru; saat ini belum ada orchestrator yang aman dan aktif.

## Status

M0 ditutup secara **partial dengan blocker terverifikasi**. M0.1 berstatus **orchestrator reassessment blocked**: Prefect 3.9.7 lock resolution menemukan empat advisory yang belum diperbaiki pada dependency `orjson==3.13.0`, sehingga instalasi dan eksekusi dihentikan. PostgreSQL proyek juga belum diprovisi karena credential administrator lokal yang diotorisasi belum tersedia. Rincian: [assessment](docs/milestones/M0_1_ORCHESTRATOR_ASSESSMENT.md), [verification report](docs/milestones/M0_1_VERIFICATION_REPORT.md), dan [blocker register](docs/milestones/M0_1_BLOCKER_REGISTER.md).

## Lingkungan

- Windows 11 native; Docker, WSL, dan Kubernetes tidak digunakan.
- Python 3.12 dikelola dengan `uv`; backend tetap memakai `apps/backend/uv.lock`.
- Node.js 24 LTS portable ada di `.runtime/node`; Node global tidak diubah dan runtime ini dipertahankan untuk dashboard masa depan.
- n8n 2.50.9 tidak dipasang atau dijalankan; file JSON, lockfile, dan security gate adalah bukti historis yang inactive.
- Prefect 3.9.7 hanya memiliki project manifest/lock hasil resolusi dan audit; runtime belum dipasang karena security gate gagal.
- PostgreSQL 17 service tersedia; database dan role proyek menunggu provisioning lokal melalui [setup guide](docs/milestones/M0_DATABASE_SETUP.md).
- Service proyek wajib loopback-only.

## Backend lokal

Python dependencies tersedia dalam lockfile backend. Jalankan dari PowerShell:

```powershell
. .\scripts\activate-runtime.ps1
Push-Location .\apps\backend
uv sync --locked
Pop-Location
.\scripts\preflight.ps1
.\scripts\start-backend.ps1
.\scripts\health-check.ps1
.\scripts\stop-dev.ps1
```

Liveness dapat dijalankan tanpa database. Readiness mengembalikan HTTP 503 sampai database proyek terisolasi tersedia.

## Orchestration reassessment

`infrastructure/prefect/pyproject.toml` dan `uv.lock` menyimpan hasil resolver/audit saja. Jangan menjalankan `uv sync` pada project tersebut atau memulai Prefect sampai blocker dependency ditutup dan ada instruksi pembaruan. `start-dev.ps1` tidak lagi menjalankan n8n; untuk saat ini jalankan backend saja.

Historical n8n workflow dan security gate tidak boleh digunakan sebagai runtime bypass. Jangan mengirim kredensial PostgreSQL lewat chat; jalankan setup secara interaktif lokal.

## Struktur utama

- `apps/backend`: API, konfigurasi, database, dan modul bisnis.
- `infrastructure/n8n`: kandidat lama dan audit security historis (inactive).
- `infrastructure/prefect`: manifest/lock Prefect yang gagal security gate, tanpa runtime.
- `workflows`: kontrak dan workflow tersimpan; WF-00 JSON n8n tetap berstatus historical, belum dieksekusi.
- `docs`: arsitektur, ADR, milestone, bukti, dan blocker.
