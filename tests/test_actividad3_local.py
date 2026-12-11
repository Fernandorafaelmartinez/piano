import base64
from io import BytesIO

import mido
import pytest
from app import app


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    return app.test_client()


def test_pagina_principal(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert b"Bazilio" in respuesta.data


def test_salud(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.get_json()["estado"] == "ok"


def test_ejemplos(cliente):
    respuesta = cliente.get("/api/ejemplos")
    assert respuesta.status_code == 200

    datos = respuesta.get_json()
    assert isinstance(datos, list)
    assert len(datos) > 0
    assert "nombre" in datos[0]
    assert "codigo" in datos[0]


def test_json_invalido(cliente):
    respuesta = cliente.post(
        "/api/ejecutar",
        json={}
    )

    assert respuesta.status_code == 400
    assert respuesta.get_json()["ok"] is False


def test_un_canal(cliente):
    respuesta = cliente.post(
        "/api/ejecutar",
        json={"codigo": "Main { C4 E4 G4 }"}
    )

    datos = respuesta.get_json()

    assert respuesta.status_code == 200
    assert datos["ok"] is True
    assert len(datos["canales"]) == 1
    assert len(datos["canales"][0]["eventos"]) == 3


def test_dos_canales(cliente):
    codigo = """
    Main {
        tempo 110
        canal 1
        clave "sol"
        C4 E4 G4

        canal 2
        clave "fa"
        C3 E3 G3
    }
    """

    respuesta = cliente.post(
        "/api/ejecutar",
        json={"codigo": codigo}
    )

    datos = respuesta.get_json()

    assert respuesta.status_code == 200
    assert datos["ok"] is True
    assert datos["tempo"] == 110
    assert len(datos["canales"]) == 2


def test_error_semantico(cliente):
    respuesta = cliente.post(
        "/api/ejecutar",
        json={"codigo": "Main { canal 99 C4 }"}
    )

    datos = respuesta.get_json()

    assert respuesta.status_code == 200
    assert datos["ok"] is False
    assert datos["canales"] == []
    assert datos["midi_b64"] == ""


def test_archivos_musicales(cliente):
    respuesta = cliente.post(
        "/api/ejecutar",
        json={"codigo": "Main { C4 E4 G4 }"}
    )

    datos = respuesta.get_json()

    assert datos["ok"] is True

    midi = base64.b64decode(datos["midi_b64"])
    archivo = mido.MidiFile(file=BytesIO(midi))

    assert len(archivo.tracks) >= 2
    assert "\\score" in datos["lilypond"]