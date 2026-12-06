import asyncio
from io import BytesIO

import cloudinary.uploader
from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from core.logger import logger
from modules.configuracion.configuracion_schema import ConfiguracionUpdate


class ConfiguracionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_configuracion(self) -> dict:
        result = await self.db.execute(text("""
            SELECT id, propina, valor_propina, alerta_bajo_stock, logo_url
            FROM configuracion
            WHERE id = 1;
        """))
        row = result.mappings().first()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="La configuración general no está inicializada en la base de datos.",
            )
        return dict(row)

    async def get_logo(self) -> dict:
        result = await self.db.execute(text("""
            SELECT logo_url
            FROM configuracion
            WHERE id = 1;
        """))
        row = result.mappings().first()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="La configuración general no está inicializada en la base de datos.",
            )
        return dict(row)

    async def update_logo(self, image_data: bytes) -> dict:
        result = await self.db.execute(text("""
            SELECT logo_public_id
            FROM configuracion
            WHERE id = 1
            FOR UPDATE;
        """))
        current = result.mappings().first()
        if not current:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="La configuración general no está inicializada en la base de datos.",
            )

        try:
            uploaded = await asyncio.to_thread(
                cloudinary.uploader.upload,
                BytesIO(image_data),
                folder="branding",
                resource_type="image",
            )
            logo_url = uploaded.get("secure_url")
            logo_public_id = uploaded.get("public_id")
            if not logo_url or not logo_public_id:
                raise ValueError("Cloudinary no devolvió la URL o el identificador de la imagen.")
        except Exception as error:
            await self.db.rollback()
            logger.error(f"No se pudo subir el logo principal a Cloudinary: {error}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="No fue posible subir el logo principal.",
            ) from error

        try:
            updated = await self.db.execute(text("""
                UPDATE configuracion
                SET logo_url = :logo_url,
                    logo_public_id = :logo_public_id
                WHERE id = 1
                RETURNING logo_url;
            """), {"logo_url": logo_url, "logo_public_id": logo_public_id})
            row = updated.mappings().first()
            if not row:
                await self.db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="La configuración general no está inicializada en la base de datos.",
                )
            await self.db.commit()
        except HTTPException:
            try:
                await asyncio.to_thread(
                    cloudinary.uploader.destroy,
                    logo_public_id,
                    resource_type="image",
                )
            except Exception as cleanup_error:
                logger.error(f"No se pudo limpiar el logo no guardado {logo_public_id}: {cleanup_error}")
            raise
        except Exception as error:
            await self.db.rollback()
            try:
                await asyncio.to_thread(
                    cloudinary.uploader.destroy,
                    logo_public_id,
                    resource_type="image",
                )
            except Exception as cleanup_error:
                logger.error(f"No se pudo limpiar el logo no guardado {logo_public_id}: {cleanup_error}")
            logger.error(f"No se pudo guardar el logo principal en la base de datos: {error}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No fue posible guardar el logo principal.",
            ) from error

        old_public_id = current["logo_public_id"]
        if old_public_id:
            try:
                deletion = await asyncio.to_thread(
                    cloudinary.uploader.destroy,
                    old_public_id,
                    resource_type="image",
                )
                if deletion.get("result") != "ok":
                    logger.warning(f"Cloudinary no confirmó la eliminación del logo anterior {old_public_id}.")
            except Exception as error:
                logger.warning(f"No se pudo eliminar el logo anterior {old_public_id}: {error}")

        return dict(row)

    async def update_configuracion(self, configuracion: ConfiguracionUpdate) -> dict:
        try:
            result = await self.db.execute(text("""
                UPDATE configuracion
                SET propina = :propina,
                    valor_propina = :valor_propina,
                    alerta_bajo_stock = :alerta_bajo_stock
                WHERE id = 1
                RETURNING id, propina, valor_propina, alerta_bajo_stock, logo_url;
            """), configuracion.model_dump())
            row = result.mappings().first()
            if not row:
                await self.db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="La configuración general no está inicializada en la base de datos.",
                )
            await self.db.commit()
            return dict(row)
        except HTTPException:
            raise
        except Exception as error:
            await self.db.rollback()
            logger.error(f"Error al actualizar la configuración general: {error}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="No fue posible guardar la configuración general.",
            ) from error
