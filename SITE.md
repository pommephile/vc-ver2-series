# Deploy notes — Ver2 Research Series site (GitHub Pages)

- Live: https://pommephile.github.io/vc-ver2-series/ (custom domain vc.ku-llc.net is deferred)
- Repo: https://github.com/pommephile/vc-ver2-series (public)
- Source: `~/papers/vc-ver2-html-20261221/` (copied 2026-12-22; re-copied 2026-12-24 after the 2026-12-23 citation fixes: 27 html + SHA256SUMS; byte-identical, `verify.sh` PASS)
- Deployment: push to `main` → GitHub Actions (`.github/workflows/pages.yml`) → GitHub Pages.
- Published DOIs (2026-12-24): concept `10.5281/zenodo.25587309` / v1 `10.5281/zenodo.25587310` / v2 `10.5281/zenodo.25587331` — see `~/papers/vc-ver2-zenodo-20261222/DOIS.md`.
- `.nojekyll` is present so no Jekyll processing.
- Added in this repo only: `LICENSE` (CC BY 4.0), `.nojekyll`, `.github/workflows/pages.yml`,
  `SITE.md`, `SHA256SUMS_SITE`. Original `SHA256SUMS` and `verify.sh` are unchanged.

Pending (not in this deploy):
- `db/index.html` (static database page) — after the DB v0.1 public release.
- founder story page — after review of `vc-ver2-founder-story-20261222/sample/index-kids.html`.
