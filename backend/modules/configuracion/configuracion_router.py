from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.security import get_current_user
from modules.configuracion.configuracion_schema import (
    ConfiguracionLogoResponse,
    ConfiguracionResponse,
    ConfiguracionUpdate,
)
from modules.configuracion.configuracion_service import ConfiguracionService

router = APIRouter(prefix="/configuracion", tags=["Configuración"])

MAX_LOGO_SIZE = 5 * 1024 * 1024
LOGO_SIGNATURES = {
    "image/png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    "image/jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "image/webp": lambda data: data.startswith(b"RIFF") and data[8:12] == b"WEBP",
}


@router.get(
    "/logo",
    response_model=ConfiguracionLogoResponse,
    status_code=status.HTTP_200_OK,
)
async def read_logo(db: AsyncSession = Depends(get_db)):
    service = ConfiguracionService(db)
    return await service.get_logo()


@router.post(
    "/logo",
    response_model=ConfiguracionLogoResponse,
    status_code=status.HTTP_200_OK,
)
async def upload_logo(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if current_user["role_name"] != "Administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo un administrador puede modificar el logo principal.",
        )

    if file.content_type not in LOGO_SIGNATURES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El logo debe ser una imagen PNG, JPG o WEBP.",
        )

    image_data = await file.read(MAX_LOGO_SIZE + 1)
    if not image_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo del logo está vacío.",
        )
    if len(image_data) > MAX_LOGO_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="El logo no puede superar los 5 MB.",
        )
    if not LOGO_SIGNATURES[file.content_type](image_data):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El contenido del archivo no coincide con su formato de imagen.",
        )

    service = ConfiguracionService(db)
    return await service.update_logo(image_data)


@router.get("/", response_model=ConfiguracionResponse, status_code=status.HTTP_200_OK)
async def read_configuracion(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if current_user["role_name"] not in ["Administrador", "Cajero", "Mesero"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado. Rol insuficiente.",
        )
    service = ConfiguracionService(db)
    return await service.get_configuracion()


@router.put("/", response_model=ConfiguracionResponse, status_code=status.HTTP_200_OK)
async def update_configuracion(
    configuracion: ConfiguracionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if current_user["role_name"] != "Administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo un administrador puede modificar la configuración.",
        )
    service = ConfiguracionService(db)
    return await service.update_configuracion(configuracion)
