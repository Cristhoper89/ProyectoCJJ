from pydantic import BaseModel, ConfigDict, Field


class ConfiguracionResponse(BaseModel):
    id: int
    propina: bool
    valor_propina: float = Field(ge=0, le=100)
    alerta_bajo_stock: bool
    logo_url: str | None = None

    model_config = ConfigDict(from_attributes=True)


class ConfiguracionLogoResponse(BaseModel):
    logo_url: str | None = None


class ConfiguracionUpdate(BaseModel):
    propina: bool
    valor_propina: float = Field(ge=0, le=100)
    alerta_bajo_stock: bool
