from src.core.excepciones import Prohibido


def es_admin(usuario) -> bool:
    return usuario.rol == "admin"


def exigir_dueno_o_admin(usuario, dueno_id: int) -> None:
    """Un usuario solo accede a lo suyo; el admin accede a todo. Si no, 403."""
    if not es_admin(usuario) and usuario.id != dueno_id:
        raise Prohibido()
