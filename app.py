
from flask import Flask, request, jsonify, send_file
from antlr4 import InputStream, CommonTokenStream
from antlr4.error.ErrorListener import ErrorListener
from BazilioLexer import BazilioLexer
from BazilioParser import BazilioParser
from BazilioSemanticVisitor import BazilioSemanticVisitor
from musica import a_midi, a_lilypond
from contextlib import redirect_stdout
from threading import Lock
from tempfile import TemporaryDirectory
from io import StringIO, BytesIO
from pathlib import Path
import subprocess
import shutil
import base64

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
app.config["MAX_CONTENT_LENGTH"] = 65536
bloqueo = Lock()


class CapturadorErrores(ErrorListener):

    def __init__(self):
        super().__init__()
        self.errores = []

    def syntaxError(
        self, recognizer, offendingSymbol,
        line, column, msg, e
    ):
        self.errores.append(
            f"Linea {line}, columna {column + 1}: {msg}"
        )


def compilar(datos):

    if not isinstance(datos, dict):
        return None, {
            "correcto": False,
            "errores": ["Se esperaba un objeto JSON."]
        }

    codigo = datos.get("codigo", "")
    octava = datos.get("octava", 4)

    if not isinstance(codigo, str) or not codigo.strip():
        return None, {
            "correcto": False,
            "errores": ["No se recibio codigo musical."]
        }

    if len(codigo) > 10000:
        return None, {
            "correcto": False,
            "errores": ["El codigo es demasiado largo."]
        }

    if type(octava) is not int or not 2 <= octava <= 6:
        return None, {
            "correcto": False,
            "errores": ["La octava debe estar entre 2 y 6."]
        }

    # Analisis lexico

    entrada = InputStream(codigo)
    lexer = BazilioLexer(entrada)

    errores_lexicos = CapturadorErrores()

    lexer.removeErrorListeners()
    lexer.addErrorListener(errores_lexicos)

    tokens = CommonTokenStream(lexer)

    # Analisis sintactico

    parser = BazilioParser(tokens)

    errores_sintacticos = CapturadorErrores()

    parser.removeErrorListeners()
    parser.addErrorListener(errores_sintacticos)

    arbol = parser.programa()

    errores = (
        errores_lexicos.errores +
        errores_sintacticos.errores
    )

    if errores:
        return None, {
            "correcto": False,
            "fase": "lexico_sintactico",
            "errores": errores
        }

    # Analisis semantico

    visitante = BazilioSemanticVisitor()
    visitante.octava_base = octava

    salida = StringIO()

    with bloqueo:
        with redirect_stdout(salida):
            visitante.visit(arbol)

    if visitante.errores:
        return None, {
            "correcto": False,
            "fase": "semantico",
            "errores": [
                linea
                for linea in salida.getvalue().splitlines()
                if linea.startswith("Error")
            ]
        }

    if not any(
        canal["eventos"]
        for canal in visitante.canales.values()
    ):
        return None, {
            "correcto": False,
            "errores": ["La pieza no contiene notas musicales."]
        }

    eventos = []

    for midi in visitante.notas_midi:

        if midi == -1:
            eventos.append({
                "tipo": "silencio",
                "midi": -1
            })

        else:
            frecuencia = 440 * (2 ** ((midi - 69) / 12))

            eventos.append({
                "tipo": "nota",
                "midi": midi,
                "frecuencia": round(frecuencia, 2)
            })

    resultado = {
        "correcto": True,
        "mensaje": "Compilacion exitosa con ANTLR4",
        "analisis_lexico": "CORRECTO",
        "analisis_sintactico": "CORRECTO",
        "analisis_semantico": "CORRECTO",
        "tempo": visitante.tempo,
        "total_canales": len(visitante.canales),
        "total_eventos": len(eventos),
        "eventos": eventos,
        "canales": visitante.canales,
        "arbol": arbol.toStringTree(recog=parser),
        "registro": salida.getvalue()
    }
    return visitante, resultado
# Pagina principal
@app.route("/")
def inicio():
    return send_file(BASE_DIR / "index.html")

@app.get("/salud")
def salud():
    return jsonify({
        "estado": "ok",
        "version": "1.0"
    })
@app.get("/api/ejemplos")
def ejemplos():
    lista = []
    for ruta in sorted((BASE_DIR / "ejemplos").glob("*.bzl")):
        lista.append({
            "nombre": ruta.stem,
            "codigo": ruta.read_text(encoding="utf-8")
        })
    return jsonify(lista)
@app.post("/api/ejecutar")
def api_ejecutar():
    datos = request.get_json(silent=True)
    if (
        not isinstance(datos, dict)
        or not isinstance(datos.get("codigo"), str)
    ):
        return jsonify({
            "ok": False,
            "error": "Envia un JSON con el campo codigo."
        }), 400

    visitante, resultado = compilar(datos)

    if visitante is None:
        return jsonify({
            **resultado,
            "ok": False,
            "error": " ".join(
                resultado.get("errores", [])
            ),
            "canales": [],
            "salida": [],
            "midi_b64": "",
            "lilypond": ""
        }), 200
    canales = [
        {"canal": numero, **contenido}
        for numero, contenido in sorted(
            visitante.canales.items()
        )
    ]
    with TemporaryDirectory() as carpeta:
        archivo_midi = Path(carpeta) / "partitura.mid"
        archivo_ly = Path(carpeta) / "partitura.ly"
        a_midi(
            visitante.canales,
            visitante.tempo,
            archivo_midi
        )
        a_lilypond(
            visitante.canales,
            visitante.tempo,
            archivo_ly
        )
        midi_b64 = base64.b64encode(
            archivo_midi.read_bytes()
        ).decode("ascii")
        lilypond = archivo_ly.read_text(
            encoding="utf-8"
        )
    return jsonify({
        **resultado,
        "ok": True,
        "canales": canales,
        "salida": resultado["registro"].splitlines(),
        "midi_b64": midi_b64,
        "lilypond": lilypond
    })
@app.route("/api/analizar", methods=["POST"])
def analizar():
    datos = request.get_json(silent=True)
    visitante, resultado = compilar(datos)
    if visitante is None:
        return jsonify(resultado), 400
    return jsonify(resultado)
@app.route("/api/midi", methods=["POST"])
def generar_midi():
    datos = request.get_json(silent=True)
    visitante, resultado = compilar(datos)
    if visitante is None:
        return jsonify(resultado), 400
    with TemporaryDirectory() as carpeta:
        archivo = Path(carpeta) / "partitura.mid"
        a_midi(
            visitante.canales,
            visitante.tempo,
            archivo
        )

        contenido = BytesIO(archivo.read_bytes())

    return send_file(
        contenido,
        mimetype="audio/midi",
        as_attachment=True,
        download_name="partitura.mid"
    )


# Generacion de partitura PDF

@app.route("/api/pdf", methods=["POST"])
def generar_pdf():

    datos = request.get_json(silent=True)

    visitante, resultado = compilar(datos)

    if visitante is None:
        return jsonify(resultado), 400

    if shutil.which("lilypond") is None:

        return jsonify({
            "correcto": False,
            "errores": ["LilyPond no esta instalado."]
        }), 503

    with TemporaryDirectory() as carpeta:

        ruta = Path(carpeta)

        archivo_ly = ruta / "partitura.ly"
        archivo_pdf = ruta / "partitura.pdf"

        a_lilypond(
            visitante.canales,
            visitante.tempo,
            archivo_ly
        )

        try:

            subprocess.run(
                [
                    "lilypond",
                    "-o",
                    str(ruta / "partitura"),
                    str(archivo_ly)
                ],
                capture_output=True,
                text=True,
                timeout=60,
                check=True
            )

        except subprocess.TimeoutExpired:

            return jsonify({
                "correcto": False,
                "errores": ["Tiempo de generacion agotado."]
            }), 504

        except subprocess.CalledProcessError as error:

            app.logger.error(error.stderr)

            return jsonify({
                "correcto": False,
                "errores": ["Error al generar la partitura."]
            }), 500

        if not archivo_pdf.exists():

            return jsonify({
                "correcto": False,
                "errores": ["No se genero el PDF."]
            }), 500

        contenido = BytesIO(archivo_pdf.read_bytes())

    return send_file(
        contenido,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="partitura.pdf"
    )


# Iniciar servidor Flask

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
