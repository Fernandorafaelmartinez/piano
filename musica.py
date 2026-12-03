from pathlib import Path
from mido import MidiFile, MidiTrack, Message, MetaMessage, bpm2tempo
NOMBRE_LILYPOND = {
    0: "acoustic grand",
    19: "church organ",
    24: "acoustic guitar (nylon)",
    32: "acoustic bass",
    40: "violin",
    56: "trumpet",
    73: "flute"
}
def a_midi(canales, tempo, archivo):
    midi = MidiFile(type=1, ticks_per_beat=480)
    pista_tempo = MidiTrack()
    midi.tracks.append(pista_tempo)
    pista_tempo.append(
        MetaMessage("set_tempo", tempo=bpm2tempo(tempo))
    )
    for numero, datos in sorted(canales.items()):
        pista = MidiTrack()
        midi.tracks.append(pista)
        canal_midi = numero - 1
        pista.append(
            MetaMessage("track_name", name=f"Canal {numero}")
        )
        pista.append(
            Message(
                "program_change",
                channel=canal_midi,
                program=datos["instrumento"],
                time=0
            )
        )
        fin = 0
        for evento in sorted(
            datos["eventos"],
            key=lambda e: e["inicio"]
        ):
            espera = (evento["inicio"] - fin) * 480
            duracion = evento["dur"] * 480
            pista.append(
                Message(
                    "note_on",
                    channel=canal_midi,
                    note=evento["midi"],
                    velocity=80,
                    time=espera
                )
            )
            pista.append(
                Message(
                    "note_off",
                    channel=canal_midi,
                    note=evento["midi"],
                    velocity=0,
                    time=duracion
                )
            )
            fin = evento["inicio"] + evento["dur"]
        pista.append(
            MetaMessage(
                "end_of_track",
                time=(datos["tiempo"] - fin) * 480
            )
        )
    midi.save(str(archivo))
def a_lilypond_nota(midi):
    nombres = [
        "c", "cis", "d", "dis",
        "e", "f", "fis", "g",
        "gis", "a", "ais", "b"
    ]
    nombre = nombres[midi % 12]
    octava = midi // 12 - 1
    diferencia = octava - 3
    if diferencia > 0:
        nombre += "'" * diferencia
    elif diferencia < 0:
        nombre += "," * abs(diferencia)
    return nombre + "4"
def _voz(numero, datos):
    notas = []
    fin = 0
    for evento in sorted(
        datos["eventos"],
        key=lambda e: e["inicio"]
    ):
        if evento["inicio"] > fin:
            notas += ["r4"] * (evento["inicio"] - fin)
        notas.append(
            a_lilypond_nota(evento["midi"])
        )
        fin = evento["inicio"] + evento["dur"]
    if datos["tiempo"] > fin:
        notas += ["r4"] * (datos["tiempo"] - fin)
    clave = (
        "treble"
        if datos["clave"] == "sol"
        else "bass"
    )
    lineas = [
        f'    \\new Staff = "canal{numero}" {{',
        f"      \\clef {clave}"
    ]
    instrumento = NOMBRE_LILYPOND.get(
        datos["instrumento"]
    )
    if instrumento:
        lineas.append(
            f'      \\set Staff.midiInstrument = #"{instrumento}"'
        )
    lineas.extend([
        "      \\absolute {",
        "        " + " ".join(notas),
        "      }",
        "    }"
    ])
    return "\n".join(lineas)
def a_lilypond(canales, tempo, archivo):
    grupo = (
        "PianoStaff"
        if len(canales) == 2
        else "StaffGroup"
    )
    lineas = [
        '\\version "2.24.0"',
        "\\score {",
        f"  \\new {grupo} <<"
    ]
    for numero, datos in sorted(canales.items()):
        lineas.append(_voz(numero, datos))
    lineas.extend([
        "  >>",
        "  \\layout { }",
        f"  \\midi {{ \\tempo 4 = {tempo} }}",
        "}"
    ])
    Path(archivo).write_text(
        "\n".join(lineas),
        encoding="utf-8"
    )
