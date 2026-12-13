from fastapi import APIRouter, HTTPException, Depends, Form, File, UploadFile
from db.models.producto import Product
from db.cliente import db
from db.schemas.plato import plato_schema
from routers.mostrar_platos import all_platos
from db.auth import verificar_api_key
import cloudinary.uploader

# Limites de seguridad para las subidas
MAX_IMAGEN_BYTES = 5 * 1024 * 1024  # 5 MB
TIPOS_IMAGEN = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
    "image/avif",
}
FORMATOS_IMAGEN = ["jpg", "jpeg", "png", "webp", "gif", "avif"]

router = APIRouter(prefix="/agg_platos",
                   tags=["agg_platos"],
                   responses={404: {"message": "no encontrado"}})


@router.post("/", status_code=201)
async def agg_plato(
    nombre: str = Form(...),
    precio: float = Form(...),
    descripcion: str = Form(...),
    categoria: str = Form(...),
    imagen: UploadFile = File(...),
    api_key: str = Depends(verificar_api_key)
):
    nombre = nombre.strip()
    descripcion = descripcion.strip()
    categoria = categoria.strip()

    if not nombre or len(nombre) > 120:
        raise HTTPException(status_code=400, detail="Nombre no valido")
    if not descripcion or len(descripcion) > 2000:
        raise HTTPException(status_code=400, detail="Descripcion no valida")
    if not categoria or len(categoria) > 60:
        raise HTTPException(status_code=400, detail="Categoria no valida")

    if type(search_plato(nombre)) == Product:
        raise HTTPException(status_code=404, detail="el plato ya se encuentra")

    if (imagen.content_type or "").lower() not in TIPOS_IMAGEN:
        raise HTTPException(
            status_code=400,
            detail="Formato no permitido. Usa JPG, PNG, WEBP, GIF o AVIF",
        )

    contenido = await imagen.read()
    await imagen.close()

    if not contenido:
        raise HTTPException(status_code=400, detail="La imagen esta vacia")

    if len(contenido) > MAX_IMAGEN_BYTES:
        raise HTTPException(
            status_code=413,
            detail="La imagen supera el limite de 5 MB",
        )

    try:
        resultado = cloudinary.uploader.upload(
            contenido,
            resource_type="image",
            allowed_formats=FORMATOS_IMAGEN,
        )
        url_imagen = resultado["secure_url"]
        imagen_id = resultado["public_id"]
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="No se pudo subir la imagen",
        )

    product_dict = {
        "name": nombre,
        "precio": precio,
        "descripcion": descripcion,
        "categoria": categoria,
        "imagen": url_imagen,
        "imagen_id": imagen_id,
    }

    id = db["platos"].insert_one(product_dict).inserted_id

    new_plato = plato_schema(db["platos"].find_one({"_id": id}))

    return Product(**new_plato)


def search_plato(name: str):

    try:
        plato = plato_schema(db["platos"].find_one({"name": name}))
        return Product(**plato)
    except Exception:
        return "no se ha encontrado al plato"
