from html import escape
import textwrap

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from app.services import blog_service
from app.services.portfolio import PROFILE
from app.utils import render

router = APIRouter(prefix="/blog")

# Accent per category so thumbnails stay consistent but distinguishable.
CATEGORY_ACCENTS = ["#a99bff", "#67d4f8", "#7ee2b8", "#f5b97a", "#f29ac4"]


@router.get("")
async def blog_index(
    request: Request,
    q: str | None = None,
    category: str | None = None,
):
    return render(
        request,
        "blog.html",
        f"Blog | {PROFILE['name']}",
        "Technical articles on Python, FastAPI, distributed systems, "
        "Kafka, Celery and cloud infrastructure.",
        posts=blog_service.list_posts(q, category),
        categories=blog_service.categories(),
        q=q or "",
        active_category=category or "",
    )


@router.get("/{slug}")
async def blog_post(request: Request, slug: str):
    post = blog_service.get_post(slug)
    if not post:
        raise HTTPException(status_code=404)
    newer, older = blog_service.adjacent(slug)
    return render(
        request,
        "post.html",
        f"{post.title} | {PROFILE['name']}",
        post.summary,
        post=post,
        newer=newer,
        older=older,
    )


@router.get("/{slug}/cover.svg", include_in_schema=False)
async def blog_cover(slug: str):
    post = blog_service.get_post(slug)
    if not post:
        raise HTTPException(status_code=404)

    cats = blog_service.categories()
    accent = CATEGORY_ACCENTS[cats.index(post.category) % len(CATEGORY_ACCENTS)]
    lines = textwrap.wrap(post.title, width=26)[:3]
    title = "".join(
        f'<tspan x="64" dy="{0 if i == 0 else 62}">{escape(line)}</tspan>'
        for i, line in enumerate(lines)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" role="img" aria-label="{escape(post.title)}">
<defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity=".05"/></pattern></defs>
<rect width="1200" height="630" fill="#0b0b0e"/><rect width="1200" height="630" fill="url(#g)"/>
<radialGradient id="r" cx="85%" cy="10%" r="60%"><stop offset="0" stop-color="{accent}" stop-opacity=".28"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient><rect width="1200" height="630" fill="url(#r)"/>
<rect x="64" y="64" width="8" height="8" fill="{accent}"/>
<text x="84" y="73" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="20" letter-spacing="3" fill="{accent}">{escape(post.category.upper())}</text>
<text y="{340 - 31 * (len(lines) - 1)}" font-family="Space Grotesk,Inter,-apple-system,Segoe UI,sans-serif" font-size="58" font-weight="700" fill="#f4f4f0" letter-spacing="-1">{title}</text>
<text x="64" y="566" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="20" fill="#8a8a84">{escape(PROFILE['name'])} · {post.reading_time} min read</text>
</svg>"""
    return Response(
        svg,
        media_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )
