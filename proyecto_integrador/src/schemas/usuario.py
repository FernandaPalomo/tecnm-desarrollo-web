from pydantic import BaseModel, ConfigDict, Field


class RegistroEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    usuario: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_.-]+$", examples=["ana"])
    # bcrypt solo usa los primeros 72 bytes; 64 caracteres deja margen.
    password: str = Field(min_length=8, max_length=64, examples=["secreta123"])


class LoginEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    usuario: str = Field(min_length=1, max_length=30, examples=["ana"])
    password: str = Field(min_length=1, max_length=64, examples=["secreta123"])


class UsuarioSalida(BaseModel):
    """Nunca incluye la contraseña ni su hash."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario: str
    rol: str


class TokenSalida(BaseModel):
    access_token: str
    token_type: str = "bearer"
    rol: str
