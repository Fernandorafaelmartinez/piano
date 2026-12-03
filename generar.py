import sys
from pathlib import Path
from antlr4 import FileStream, CommonTokenStream
from BazilioLexer import BazilioLexer
from BazilioParser import BazilioParser
from BazilioSemanticVisitor import BazilioSemanticVisitor
from Main import ContadorErrores
from musica import a_midi, a_lilypond
if len(sys.argv) != 2:
    print("Uso: python generar.py archivo.bzl")
    sys.exit(1)
archivo = Path(sys.argv[1])
entrada = FileStream(str(archivo), encoding="utf-8")
lexer = BazilioLexer(entrada)
errores_lexicos = ContadorErrores()
lexer.removeErrorListeners()
lexer.addErrorListener(errores_lexicos)
tokens = CommonTokenStream(lexer)
parser = BazilioParser(tokens)
errores_sintacticos = ContadorErrores()
parser.removeErrorListeners()
parser.addErrorListener(errores_sintacticos)
arbol = parser.programa()
if errores_lexicos.errores or errores_sintacticos.errores:
    print("Error de compilacion")
    sys.exit(1)
visitante = BazilioSemanticVisitor()
visitante.visit(arbol)
if visitante.errores:
    print("Error semantico")
    sys.exit(1)
salida = Path("salidas")
salida.mkdir(exist_ok=True)
archivo_midi = salida / f"{archivo.stem}.mid"
archivo_ly = salida / f"{archivo.stem}.ly"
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
print("\nARCHIVOS GENERADOS")
print(f"MIDI: {archivo_midi}")
print(f"LilyPond: {archivo_ly}")
print("\nRESUMEN DE CANALES")
for numero, datos in sorted(visitante.canales.items()):
    print(
        f"Canal {numero} | "
        f"Clave: {datos['clave']} | "
        f"Instrumento: {datos['instrumento']} | "
        f"Notas: {len(datos['eventos'])} | "
        f"Tiempos: {datos['tiempo']}"
    )
