# vc-ver2-html-20261221 — Ver2 全論文 HTML 閲覧版

Ver2 研究シリーズの全論文・読み物を、人が読みやすい HTML に書き出した閲覧用パッケージ（2026-12-21 生成、2026-12-22 図 99 本を組み込み）。
正本は各パッケージの Markdown・Lean・verify.sh であり、この HTML は正本を書き換えない。

- `index.html` — 索引（本体 20 本・読み物・拡張へのリンク）
- `html/` — Markdown から変換した全 28 本の HTML（RW-01〜09、OC-01〜06、SP-01/02、XC-01/02、IF-01、XC-03 読み物 4 本、HANDOFF、MFES 2 版、Ver2 構造追補）
- `reading/` — 統合総説・概観（日英）・コラム（既存 HTML のコピー、11 本）
- `figures/` — 全 99 図（release 02, 2026-12-22: PNG 2240×1260・SVG・EN/JA キャプション・`MANIFEST.json`・`index.html`・元ギャラリー）。各ページの末尾に全部組み込み済み（107 箇所・39 ページ）
- `tools/build_html.py` — 変換器（Markdown → 1 ファイル完結の HTML、CSS 内蔵）
- `tools/embed_figures.py` — `figures/MANIFEST.json` に従い図を各ページへ組込（`build_html.py` から毎回実行）
- `verify.sh` — 生成の再現一致・ローカルリンク/アンカー・残骸記号の機械検査

拡張（CL-01・CL-02・橋渡し）の HTML は `~/Downloads/ver2-extension/papers/`（公開バンドルでは `ver2-extension/papers/`）にある。

検証: `bash verify.sh`（exit 0）。

## DOI（Zenodo, 2026-12-24 公開）

- 全版（concept DOI）: [10.5281/zenodo.25587309](https://doi.org/10.5281/zenodo.25587309)
- Ver1 コーパス（v1）: [10.5281/zenodo.25587310](https://doi.org/10.5281/zenodo.25587310)
- Ver2 リサーチシリーズ（v2）: [10.5281/zenodo.25587331](https://doi.org/10.5281/zenodo.25587331)

Licence CC-BY-4.0. Creator: Uota, Shin (ORCID 0009-0001-5732-8256).
