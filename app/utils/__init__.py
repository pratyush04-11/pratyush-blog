from datetime import date

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.services.portfolio import PROFILE, SITE_URL, STATS, is_todo

templates = Jinja2Templates(directory="app/templates")
templates.env.globals.update(
    profile=PROFILE,
    site_url=SITE_URL,
    stats=STATS,
    year=date.today().year,
)
templates.env.tests["todo"] = is_todo

DEFAULT_DESCRIPTION = (
    f"{PROFILE['name']}, {PROFILE['title']} with {PROFILE['years']} years of "
    "experience building REST APIs, microservices and automation platforms."
)


def render(
    request: Request,
    template: str,
    title: str,
    description: str | None = None,
    status_code: int = 200,
    **context,
):
    return templates.TemplateResponse(
        request=request,
        name=template,
        status_code=status_code,
        context={
            "title": title,
            "description": description or DEFAULT_DESCRIPTION,
            "path": request.url.path,
            **context,
        },
    )
