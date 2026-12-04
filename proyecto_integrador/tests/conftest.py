import pytest
from fastapi.testclient import TestClient

from src.almacen import almacen
from src.main import app


@pytest.fixture
def client():
    almacen.reiniciar()
    with TestClient(app) as c:
        yield c
