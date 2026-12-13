from fastapi import APIRouter, Depends, HTTPException
from pymongo import ReturnDocument
from pymongo.errors import PyMongoError

from db.models.producto import Product
from db.cliente import db
from db.schemas.plato import plato_schema
from db.auth import verificar_api_key


router = APIRouter(
    prefix="/update_plato",
    tags=["update_plato"],
    responses={404: {"message": "no encontrado"}},
)


@router.put("/", status_code=200)
async def update_plato(plato: Product, api_key: str = Depends(verificar_api_key)):
    user_dict = plato.model_dump(exclude={"id"}, exclude_none=True)

    try:
        res = db["platos"].find_one_and_update(
            {"name": plato.name},
            {"$set": user_dict},
            return_document=ReturnDocument.AFTER,
        )
    except PyMongoError:
        raise HTTPException(
            status_code=500,
            detail="No se pudo actualizar el plato",
        )

    if res is None:
        raise HTTPException(status_code=404, detail="El plato no existe")

    return Product(**plato_schema(res))
