# RenderCV sandbox

Trial of a CV built from a single YAML source, published at
https://timotheepestel.github.io/online-cv/sandbox/ (not indexed by search engines).

| File | Role |
|---|---|
| `cv/cv.en.yaml` | Single source of truth (RenderCV schema, English master version) |
| `web/index.html.j2` | Sober web page template |
| `scripts/build_web.py` | YAML → `index.html` |
| `build.sh` | Builds the PDF (RenderCV) and the web page into a folder |
| `.github/workflows/pages.yml` | Publishes `main` at the root and this branch under `/sandbox/` |

## Branches

Only two long-lived branches:

- `main`: production. Its files are published as-is at the site root
  (RenderCV sources excluded).
- `sandbox`: where every change is tested first, published under `/sandbox/`.
  Each run also keeps the build as a `sandbox-preview` artifact (PDF + HTML).

Flow: commit on `sandbox` → check `/sandbox/` → pull request `sandbox` → `main`,
merged with a **merge commit** (not squash or rebase, so both branches keep a
shared history), and **without deleting** `sandbox`. Then bring `sandbox` up to
date: `git switch sandbox && git merge --ff-only origin/main`.

A push on `sandbox` redeploys the whole site, root included, with the
`pages.yml` of `sandbox`: a workflow change tested here also applies to the
root. The guard in `pages.yml` stops the deployment if the root `index.html`
no longer matches `main`.

Build locally (Python 3.12+):

```bash
bash build.sh _out          # then open _out/index.html and _out/Timothee-Pestel-CV-EN.pdf
rendercv render cv/cv.en.yaml --watch   # live PDF preview while editing the YAML
```
