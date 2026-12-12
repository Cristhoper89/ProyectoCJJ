from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


# ======================================================
# PRODUCTO BASE
# ======================================================

class ProductoBase(BaseModel):

    nombre: Optional[str] = Field(
        None,
        min_length=3,
        max_length=50,
        description="Nombre del producto"
    )

    descripcion: Optional[str] = Field(
        None,
        max_length=200
    )

    cantidad: Optional[int] = Field(
        None,
        gt=0
    )

    stock_minimo: int = Field(
        0,
        ge=0
    )

    precio: Optional[float] = Field(
        None,
        gt=0
    )

    id_categoria: Optional[int] = Field(
        None,
        gt=0
    )

    preparacion: Optional[bool] = Field(
        False
    )

    estado: Optional[bool] = Field(
        True
    )


# ======================================================
# REGISTRAR PRODUCTO
# ======================================================

class ProductoCreate(ProductoBase):
    pass


# ======================================================
# RESPUESTA PRODUCTO
# ======================================================

class ProductoResponse(ProductoBase):

    id: int
    cantidad: Optional[int] = None
    imagen_url: Optional[str] = None
    tiene_grupos_opciones: bool = False

    model_config = ConfigDict(
        from_attributes=True
    )


# ======================================================
# EDITAR PRODUCTO
# ======================================================

class ProductoUpdate(BaseModel):

    nombre: Optional[str] = Field(
        None,
        min_length=3,
        max_length=50
    )

    descripcion: Optional[str] = Field(
        None,
        max_length=200
    )

    cantidad: Optional[int] = Field(
        None
    )

    stock_minimo: Optional[int] = Field(
        None,
        ge=0
    )

    precio: Optional[float] = Field(
        None,
        gt=0
    )

    id_categoria: Optional[int] = Field(
        None,
        gt=0
    )

    preparacion: Optional[bool] = Field(
        None
    )

    estado: Optional[bool] = Field(
        None
    )


class ProductoImagenResponse(BaseModel):

    id: int
    producto_id: int
    url: str
    public_id: str
    es_principal: bool
    orden: int


# ======================================================
# CAMBIAR ESTADO
# ======================================================

class ProductoChangeState(BaseModel):

    id: int

    model_config = ConfigDict(
        from_attributes=True
    )