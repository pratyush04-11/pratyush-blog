from fastapi import APIRouter, HTTPException, Request

from app.services import blog_service
from app.services.portfolio import (
    DOMAINS,
    PROFILE,
    PROJECTS,
    TECH,
    adjacent_projects,
    filter_projects,
    get_project,
)
from app.utils import render

router = APIRouter(prefix="/projects")


@router.get("")
async def project_list(
    request: Request,
    domain: str | None = None,
    tech: str | None = None,
):
    return render(
        request,
        "projects.html",
        f"Projects | {PROFILE['name']}",
        "Backend and automation projects across Telecom, Retail, Energy and Airline: "
        "async FastAPI microservices, Kafka, Celery, ServiceNow integrations and Azure AKS.",
        projects=filter_projects(domain, tech),
        total=len(PROJECTS),
        domains=DOMAINS,
        tech_options=TECH,
        active_domain=domain or "",
        active_tech=tech or "",
    )


@router.get("/{slug}")
async def project_detail(request: Request, slug: str):
    project = get_project(slug)
    if not project:
        raise HTTPException(status_code=404)
    prev_project, next_project = adjacent_projects(slug)
    return render(
        request,
        "project.html",
        f"{project.title} | {PROFILE['name']}",
        f"{project.overview} {project.role} at {project.company} ({project.domain}).",
        project=project,
        related_posts=blog_service.posts_for_project(slug),
        prev_project=prev_project,
        next_project=next_project,
    )
