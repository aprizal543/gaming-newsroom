# M0 Execution Plan — Native Foundation

**Goal:** Siapkan dan verifikasi fondasi AI Gaming Newsroom V2 pada Windows native.

**Architecture:** FastAPI memegang business logic dan persistence melalui PostgreSQL. n8n mengorkestrasi panggilan HTTP dan menyimpan state internal di SQLite lokal. Runtime dan cache proyek berada di drive D. M0 ditutup parsial karena audit n8n dan credential PostgreSQL menjadi blocker terverifikasi.

**Technology:** Windows 11, Python 3.12, uv, FastAPI, SQLAlchemy, Alembic, PostgreSQL 17, Node.js 24 portable, n8n npm 2.x, pytest, Ruff.

**Spec:** Instruksi M0 utama di permintaan pengguna, dieksekusi berurutan M0-A sampai M0-J.

## Global constraints

- Tidak memakai Docker, Docker Compose, WSL, Kubernetes, npm global, administrator privilege, atau public tunnel.
- Tidak mengubah Node.js global, environment Windows permanen, instalasi PostgreSQL yang ada, atau file di luar project root.
- Node portable disimpan di `D:\gaming-newsroom\.runtime\node`.
- Service development listen pada `127.0.0.1`.
- Drive C harus tetap memiliki minimal 3 GiB bebas; drive D minimal 8 GiB setelah dependency terpasang.
- n8n 2.x native adalah kandidat development sampai lifecycle/security gate tetap terpenuhi.
- Tidak ada API AI berbayar, publikasi artikel, atau remote Git push pada M0.

## Work breakdown

- [x] M0-A: rebaseline workspace, Git, toolchain, port, PostgreSQL, resource, cache, dan network.
- [x] M0-B: buat struktur repository, `.gitignore`, `.env.example`, dan `AGENTS.md`.
- [x] M0-C: Node.js 24.24.0 LTS Windows x64 diverifikasi SHA256 resmi, diekstrak portable, dan process-local activator diuji idempotent.
- [x] M0-D: metadata/release/advisory/engine dan dependency graph `n8n@2.50.9` diverifikasi. **Security gate BLOCKED**: audit mencatat 163 vulnerable package entries, tanpa perbaikan aman; install dan eksekusi sengaja tidak dilakukan.
- [x] M0-E: implementasi FastAPI minimal, konfigurasi, structured logging, request ID, health/system endpoints, error handling, dan 10 tes.
- [x] M0-F: utilitas PostgreSQL ditemukan; role/database belum diprovisi karena credential admin tidak tersedia. SQL interaktif, setup notes, dan migrasi schema minimal telah disiapkan; live migration BLOCKED.
- [x] M0-G: WF-00 dibuat dan syntax/graph divalidasi. Import, integrasi n8n, dan eksekusi positive/negative BLOCKED sampai security gate lulus.
- [x] M0-H: skrip preflight, aktivasi runtime, start/stop backend/n8n/dev, health, dan test dibuat; backend start/stop diuji. n8n start fail-closed.
- [x] M0-I: pytest, Ruff, uv audit, workflow/static, Git ignore, secret scan, PowerShell parse, dan resource checks dijalankan. Bukti serta blocker dicatat.
- [x] M0-J: arsitektur, ADR, evidence, acceptance matrix, blocker register, serta M1 handoff tersedia.

## Review focus and checks

- DB credential tidak tersedia: readiness harus gagal tertutup.
- Port ditempati proses lain: script harus gagal tanpa menghentikan pemilik port.
- Backend mati: workflow harus melaporkan FAIL dengan timeout terbatas.
- Environment rahasia parsial: system info dan log tidak boleh membocorkan URL atau secret.
- Node global berbeda dari runtime proyek: aktivator hanya mengubah PATH child process, bukan environment persisten.

## Resource evidence

Baseline awal pada 2026-12-11: C: 3.58 GiB bebas, D: 14.88 GiB bebas. Setelah portable Node: C 3.54 GiB dan D 14.72 GiB. Penutupan setelah tes lengkap: C 3.49 GiB dan D 13.75 GiB; kedua guardrail masih terpenuhi. n8n full install tidak dilakukan karena B-02.

## Closure decision

M0 tidak berstatus READY. Lihat [verification report](M0_VERIFICATION_REPORT.md) untuk AC-01 sampai AC-25. B-01 memerlukan tindakan lokal authorized PostgreSQL admin. B-02 memerlukan n8n candidate yang lolos security/lifecycle gate sebelum install dan integrasi.
