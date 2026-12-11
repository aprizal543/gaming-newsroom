# M1 Handoff

M1 must not start until M0 is closed with evidence for every required acceptance criterion. The current M0 status is `M0_NATIVE_FOUNDATION_PARTIAL_WITH_VERIFIED_BLOCKERS`.

## Gates to close before M1

1. Resolve B-01 in a local interactive session: use an authorized PostgreSQL admin role to run `scripts/provision-db.sql`; set the app `DATABASE_URL` only in the ignored local `.env`; verify app-role identity, `SELECT 1`, live Alembic upgrade, and API readiness.
2. Resolve B-02: select an npm-published n8n candidate that passes fresh Node compatibility, release/lifecycle, advisory, exact-lockfile, and dependency audit review. Install only after the gate passes, start on `127.0.0.1`, complete owner setup locally, import WF-00 through the supported workflow import, then save positive and negative execution evidence.
3. Rerun blocked acceptance criteria AC-05 through AC-07, AC-10 through AC-15, and AC-22. Update the M0 report and only then close the milestone.

After M0 closure, agree the first business slice. Recommended scope: source catalog and discovery contracts for Mobile Legends: Bang Bang, Free Fire, and PUBG Mobile. When defining future publishing contracts, confirm the target CMS fields against the product reference index (search, category, date, featured status, and view count); do not assume all index fields are writable CMS fields.

No scraping, AI provider, image provider, frontend, object storage, or CMS dependencies are installed as part of M0. Keep future dependencies out until their milestone is approved and designed.
