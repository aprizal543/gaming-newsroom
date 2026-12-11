# AI Gaming Newsroom V2

Fondasi lokal untuk sistem produksi berita gaming berbasis AI. M0 menyiapkan runtime native Windows, backend FastAPI, PostgreSQL terisolasi, serta n8n sebagai orkestrator lokal.

## Status

M0 foundation berstatus **partial dengan dua blocker terverifikasi**: n8n npm audit memblokir install/start/import, dan PostgreSQL belum diprovisi karena credential admin proyek belum tersedia. Lihat [laporan verifikasi](docs/milestones/M0_VERIFICATION_REPORT.md), [daftar blocker](docs/milestones/M0_BLOCKER_REGISTER.md), dan [handoff M1](docs/milestones/M1_HANDOFF.md).

## Lingkungan

- Windows 11 native; Docker, WSL, dan Kubernetes tidak digunakan.
- Python 3.12 dikelola dengan `uv`.
- Node.js 24 LTS portable berada di `.runtime/node`; Node global tidak diubah.
- Kandidat n8n `2.50.9` dipin dalam manifest/lockfile, tetapi belum dipasang karena security gate.
- FastAPI disiapkan untuk PostgreSQL 17 melalui role aplikasi terisolasi; database belum diprovisi.
- Service development hanya listen pada loopback.

## Backend lokal

Python dependencies sudah terkunci di `apps/backend/uv.lock`. Jalankan backend tanpa n8n:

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

Live liveness merespons tanpa database. Readiness akan tetap HTTP 503 sampai database proyek tersedia. Gunakan [panduan provisioning database](docs/milestones/M0_DATABASE_SETUP.md) di sesi admin lokal. `start-dev.ps1` sengaja melaporkan status parsial dan tidak menjalankan n8n selama gate masih BLOCKED.

Jika `.env` diperlukan, buat lokal dari `.env.example` tanpa menimpa konfigurasi yang sudah ada. Jangan memasukkan nilai rahasia ke Git atau chat.

## Struktur

- `apps/backend`: API, konfigurasi, database, dan modul domain.
- `infrastructure/n8n`: manifest dan lockfile untuk instalasi lokal n8n.
- `workflows`: definisi workflow berversi; workflow pertama berada di `foundation`.
- `contracts`: kontrak integrasi API/workflow.
- `prompts`: prompt terkontrol untuk milestone AI mendatang.
- `docs`: arsitektur, keputusan, dan laporan milestone.
- `.runtime` dan `storage`: data lokal yang diabaikan oleh Git.
