import pytest
from antlr4 import InputStream, CommonTokenStream
from BazilioLexer import BazilioLexer
from BazilioParser import BazilioParser
from BazilioSemanticVisitor import BazilioSemanticVisitor
from musica import a_midi, a_lilypond
from mido import MidiFile
def compilar(codigo):
    lexer = BazilioLexer(InputStream(codigo))
    tokens = CommonTokenStream(lexer)
    parser = BazilioParser(tokens)
    arbol = parser.programa()
    assert parser.getNumberOfSyntaxErrors() == 0
    visitante = BazilioSemanticVisitor()
    visitante.visit(arbol)
    return visitante
def test_nota_musical():
    v = compilar("Main { C4 }")
    assert v.errores == 0
    assert v.notas_midi == [60]
def test_canal():
    v = compilar("Main { canal 2 C4 }")
    assert v.errores == 0
    assert 2 in v.canales
def test_canal_invalido():
    v = compilar("Main { canal 9 C4 }")
    assert v.errores > 0
def test_clave_sol():
    v = compilar('Main { clave "sol" C4 }')
    assert v.canales[1]["clave"] == "sol"
def test_clave_fa():
    v = compilar('Main { clave "fa" C3 }')
    assert v.canales[1]["clave"] == "fa"
def test_clave_invalida():
    v = compilar('Main { clave "do" C4 }')
    assert v.errores > 0
def test_silencio():
    v = compilar("Main { C4 silencio D4 }")
    assert v.notas_midi == [60, -1, 62]
    assert v.canales[1]["tiempo"] == 3
    assert v.canales[1]["eventos"][1]["inicio"] == 2
def test_instrumento():
    v = compilar('Main { instrumento "bajo" C3 }')
    assert v.canales[1]["instrumento"] == 32
def test_tempo():
    v = compilar("Main { tempo 110 C4 }")
    assert v.tempo == 110
def test_canales_independientes():
    v = compilar("""
        Main {
            canal 1
            C4 D4
            canal 2
            C3 silencio
        }
    """)
    assert v.canales[1]["tiempo"] == 2
    assert v.canales[2]["tiempo"] == 2
    assert len(v.canales[1]["eventos"]) == 2
    assert len(v.canales[2]["eventos"]) == 1
def test_midi_multicanal(tmp_path):
    v = compilar("""
        Main {
            canal 1
            instrumento "piano"
            C4 D4
            canal 2
            instrumento "bajo"
            C3 silencio
        }
    """)
    archivo = tmp_path / "prueba.mid"
    a_midi(v.canales, v.tempo, archivo)
    midi = MidiFile(str(archivo))
    assert midi.type == 1
    assert len(midi.tracks) == 3
    programas = [
        (m.channel, m.program)
        for pista in midi.tracks
        for m in pista
        if m.type == "program_change"
    ]
    assert programas == [(0, 0), (1, 32)]
    for pista in midi.tracks[1:]:
        assert sum(m.time for m in pista) == 960
def test_lilypond(tmp_path):
    v = compilar("""
        Main {
            canal 1
            clave "sol"
            C4 D4
            canal 2
            clave "fa"
            C3 silencio
        }
    """)
    archivo = tmp_path / "prueba.ly"
    a_lilypond(v.canales, v.tempo, archivo)
    contenido = archivo.read_text(encoding="utf-8")
    assert "\\new PianoStaff" in contenido
    assert contenido.count("\\new Staff =") == 2
    assert "\\clef treble" in contenido
    assert "\\clef bass" in contenido
    assert "r4" in contenido
def test_pieza_dos_manos():
    with open("ejemplos/dos_manos.bzl", encoding="utf-8") as f:
        v = compilar(f.read())
    assert v.errores == 0
    assert v.canales[1]["tiempo"] >= 16
    assert v.canales[2]["tiempo"] >= 16
