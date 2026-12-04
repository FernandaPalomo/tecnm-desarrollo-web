from src.schemas.comunes import ErrorRespuesta

ERR_401 = {401: {"model": ErrorRespuesta, "description": "Falta el token o es inválido"}}
ERR_403 = {403: {"model": ErrorRespuesta, "description": "El recurso pertenece a otro usuario"}}
ERR_404 = {404: {"model": ErrorRespuesta, "description": "Recurso no encontrado"}}
ERR_409 = {409: {"model": ErrorRespuesta, "description": "Conflicto con un registro existente"}}
ERR_422 = {422: {"model": ErrorRespuesta, "description": "Datos inválidos"}}
