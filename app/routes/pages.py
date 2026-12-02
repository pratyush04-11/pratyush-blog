from fastapi import APIRouter, Request
from fastapi.responses import PlainTextResponse, RedirectResponse, Response

from app.services import blog_service
from app.services.portfolio import (
    EXPERIENCE,
    PROFILE,
    PROJECTS,
    SITE_URL,
    SKILLS,
    featured_projects,
)
from app.utils import render

router = APIRouter()

NAME = PROFILE["name"]


@router.get("/")
async def home(request: Request):
    return render(
        request,
        "index.html",
        f"{NAME} | {PROFILE['title']}",
        f"{NAME}, {PROFILE['title']}. {PROFILE['tagline']}",
        projects=featured_projects(),
        posts=blog_service.list_posts()[:3],
        experience=EXPERIENCE,
        person_schema=True,
    )


@router.get("/about")
async def about(request: Request):
    return render(
        request,
        "about.html",
        f"About | {NAME}",
        f"About {NAME}: {PROFILE['title']} with {PROFILE['years']} years of experience "
        "in REST APIs, microservices and automation platforms.",
        person_schema=True,
    )


@router.get("/experience")
async def experience(request: Request):
    return render(
        request,
        "experience.html",
        f"Experience | {NAME}",
        f"{NAME}'s experience at Amdocs and Accenture: backend microservices, "
        "automation platforms and Azure AKS deployments, plus a full skills overview.",
        experience=EXPERIENCE,
        skills=SKILLS,
    )


@router.get("/skills", include_in_schema=False)
async def skills():
    return RedirectResponse("/experience#skills", status_code=301)


@router.get("/contact")
async def contact(request: Request):
    return render(
        request,
        "contact.html",
        f"Contact | {NAME}",
        f"Get in touch with {NAME} by email or LinkedIn.",
    )


@router.get("/now")
async def now(request: Request):
    return render(request, "now.html", f"Now | {NAME}")


@router.get("/robots.txt", include_in_schema=False)
async def robots():
    return PlainTextResponse(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    )


@router.get("/sitemap.xml", include_in_schema=False)
async def sitemap():
    paths = ["/", "/about", "/experience", "/projects", "/blog", "/contact"]
    paths += [f"/projects/{p.slug}" for p in PROJECTS]
    paths += [f"/blog/{p.slug}" for p in blog_service.list_posts()]
    urls = "".join(f"<url><loc>{SITE_URL}{p}</loc></url>" for p in paths)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    )
    return Response(xml, media_type="application/xml")
