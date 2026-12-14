from fastapi import FastAPI, Request, HTTPException , Depends, Header, status
from fastapi.responses import HTMLResponse, PlainTextResponse, Response, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from routers import agg_platosdb, mostrar_platos, update_plato, carrito,auth, cloudinary_config, delete_plato
from starlette.middleware.sessions import SessionMiddleware
import os
from db.auth import verificar_api_key

app = FastAPI()

# Incluir routers
app.include_router(agg_platosdb.router)
app.include_router(mostrar_platos.router)
app.include_router(update_plato.router)
app.include_router(carrito.router)
app.include_router(auth.router)
app.include_router(delete_plato.router)


app.mount("/static/css" , StaticFiles(directory="static/css"),name="css")
app.mount("/static/img" , StaticFiles(directory="static/img") , name= "img")
app.mount("/js" , StaticFiles(directory="js"),name="js")

# Plantillas
templates = Jinja2Templates(directory="templates")

# Clave secreta para sesiones
SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise RuntimeError(
        "SECRET_KEY no está definida o es demasiado corta (mínimo 32 caracteres). "
        "configúrala en .env (local) o en las variables de entorno de Vercel."
    )

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="restaurante_sesion",
    max_age=60 * 60 * 24,
    same_site="lax",
    https_only=bool(os.environ.get("VERCEL")),
)

# Cabeceras de seguridad (CSP estricta: no hay scripts ni estilos inline)
CSP = (
    "default-src 'self'; "
    "img-src 'self' data: https://res.cloudinary.com; "
    "script-src 'self'; "
    "style-src 'self'; "
    "font-src 'self'; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'; "
    "upgrade-insecure-requests"
)


# Politica de cache de los archivos estaticos
# Sin hash en la URL no conviene "immutable" eterno: las imagenes duran 7 dias,
# el CSS 1 dia y el JS 1 hora (asi un arreglo llega rapido a los navegadores).
CACHE_ESTATICOS = (
    ("/static/img/", "public, max-age=604800, stale-while-revalidate=86400"),
    ("/static/css/", "public, max-age=86400, stale-while-revalidate=86400"),
    ("/js/", "public, max-age=3600, must-revalidate"),
)


@app.middleware("http")
async def cabeceras_seguridad(request: Request, call_next):
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = CSP
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"

    ruta = request.url.path
    for prefijo, politica in CACHE_ESTATICOS:
        if ruta.startswith(prefijo):
            response.headers["Cache-Control"] = politica
            break

    return response


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(
        "static/img/favicon.ico",
        media_type="image/x-icon",
        headers={"Cache-Control": "public, max-age=604800"},
    )




@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    site_url = os.environ.get("SITE_URL", str(request.base_url).rstrip("/"))
    try:
        categorias = await mostrar_platos.all_categorias()
    except Exception:
        categorias = []
    return templates.TemplateResponse("index2.html", {
        "request": request,
        "categorias": categorias,
        "categoria_actual": "todos",
        "cart_count": 0,
        "site_url": site_url.rstrip("/")
    })


@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots(request: Request):
    site_url = os.environ.get("SITE_URL", str(request.base_url)).rstrip("/")
    return f"User-agent: *\nAllow: /\nDisallow: /admin\nSitemap: {site_url}/sitemap.xml\n"


@app.get("/sitemap.xml")
async def sitemap(request: Request):
    site_url = os.environ.get("SITE_URL", str(request.base_url)).rstrip("/")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f'<url><loc>{site_url}/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>'
        '</urlset>'
    )
    return Response(content=xml, media_type="application/xml")


@app.get("/admin",response_class=HTMLResponse)
async def admin(request : Request ):
    return templates.TemplateResponse("admin.html",{
        "request" : request
    })

