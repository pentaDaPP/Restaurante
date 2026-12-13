from fastapi import HTTPException
from bson import ObjectId


def parse_object_id(value: str) -> ObjectId:
    """Convierte un texto en ObjectId o responde 404 si no es un id válido."""
    if not isinstance(value, str) or not ObjectId.is_valid(value):
        raise HTTPException(status_code=404, detail="El plato no existe")
    return ObjectId(value)
