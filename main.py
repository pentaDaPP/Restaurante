from fastapi import FastAPI, Request, HTTPException , Depends, Header, status
from fastapi.responses import HTMLResponse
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

app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)



@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    try:
       
        categorias = await mostrar_platos.all_categorias()
    except:
        categorias = []
    return templates.TemplateResponse("index2.html", {
        "request": request,
        
        "categorias": categorias,
        "categoria_actual": "todos",
        "cart_count": 0   # puedes calcularlo si ya tienes la sesión
    })


@app.get("/admin",response_class=HTMLResponse)
async def admin(request : Request ):
    return templates.TemplateResponse("admin.html",{
        "request" : request
    })

