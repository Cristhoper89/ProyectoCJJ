from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from typing import Literal


class MesaIngredienteAccion(BaseModel):
    id_ingrediente: int = Field(..., gt=0)
    accion: Literal["agregar", "quitar", "mantener"]

class MesaCBase(BaseModel):
    id_producto: Optional[int] = Field(None, description="ID del producto asociado a la mesa")
    id_mov: Optional[int] = Field(None, description="ID del movimiento asociado")
    cantidad: Optional[int] = Field(None, gt=0, description="Cantidad de productos asociados a la mesa")
    precio_unitario: Optional[float] = Field(None, description="Precio unitario del producto asociado a la mesa")
    descuento: Optional[float] = Field(None, description="Descuento aplicado al producto")
    subtotal: Optional[float] = Field(None, description="Subtotal del producto asociado a la mesa")
    preparado: Optional[bool] = Field(None, description="Indica si el producto está preparado")
    notas: Optional[str] = Field(None, description="Notas del consumo")

class MesaCreate(MesaCBase):
    ingredientes: list[MesaIngredienteAccion] = Field(default_factory=list)

class MesaResponse(MesaCBase):
    id: int
    cantidad_completada: int = 0

    model_config = ConfigDict(from_attributes=True)

class MesaUpdate(BaseModel):
    id_producto: Optional[int] = Field(None, description="ID del producto asociado a la mesa")
    id_mov: Optional[int] = Field(None, description="ID del movimiento asociado")
    cantidad: Optional[int] = Field(None, gt=0, description="Cantidad de productos asociados a la mesa")
    precio_unitario: Optional[float] = Field(None, description="Precio unitario del producto asociado a la mesa")
    descuento: Optional[float] = Field(None, description="Descuento aplicado al producto")
    subtotal: Optional[float] = Field(None, description="Subtotal del producto asociado a la mesa")
    preparado: Optional[bool] = Field(None, description="Indica si el producto está preparado")
    notas: Optional[str] = Field(None, description="Notas del consumo")
    # None = no modificar los ingredientes; lista = reemplazar el juego completo.
    ingredientes: Optional[list[MesaIngredienteAccion]] = None

class PreparadoUpdate(BaseModel):
    preparado: Optional[bool] = Field(None, description="Indica si el producto está preparado")