# pratyush-chaturvedi.com

Portfolio and technical blog. FastAPI + Jinja2, file-based content, no database.

## Run locally

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirments.txt
.venv/bin/uvicorn app.main:app --reload        # http://127.0.0.1:8000
```

Tests: `.venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest -q`

## Content

| What | Where |
| --- | --- |
| Profile, skills, education | `data/profile.json` |
| Jobs (newest first, `"end": null` = current) | `data/experience.json` |
| Projects (`"featured": true` shows on home) | `data/projects.json` |
| Project diagrams | `app/static/image-assets/projects/<slug>.svg` |
| Blog posts (Markdown + frontmatter; `projects: [slug]` links a post to a project) | `content/posts/*.md` |

`portfolio_content.md` is the source of truth the data files are based on.

## Deploy

Hosted on Render via `render.yaml` (Docker). Every push to `main` redeploys automatically.
