from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler as default_handler
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.routes import blogs, pages, projects
from app.utils import render


app = FastAPI(
    title="Pratyush Chaturvedi",
    description="Portfolio and technical blog of Pratyush Chaturvedi",
    version="1.0.0",
    # A public portfolio has no API to document.
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

app.add_middleware(GZipMiddleware, minimum_size=1024)

# Long cache for assets that rarely change; short cache for CSS/JS (not fingerprinted).
STATIC_CACHE = {
    "/static/fonts/": "public, max-age=31536000, immutable",
    "/static/image-assets/": "public, max-age=2592000",
    "/static/": "public, max-age=3600",
}

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "X-Frame-Options": "DENY",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


@app.middleware("http")
async def headers_middleware(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    for prefix, value in STATIC_CACHE.items():
        if path.startswith(prefix) and response.status_code == 200:
            response.headers["Cache-Control"] = value
            break
    for name, value in SECURITY_HEADERS.items():
        response.headers.setdefault(name, value)
    return response


# Static files
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)

# Application routes
app.include_router(pages.router)
app.include_router(projects.router)
app.include_router(blogs.router)


@app.get("/healthz", include_in_schema=False)
async def healthz():
    """Liveness check used by the hosting platform."""
    return {"status": "ok"}


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return render(
            request,
            "404.html",
            "Page not found | Pratyush Chaturvedi",
            status_code=404,
        )
    return await default_handler(request, exc)
