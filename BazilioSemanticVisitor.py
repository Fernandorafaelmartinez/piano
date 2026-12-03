from BazilioVisitor import BazilioVisitor
class BazilioSemanticVisitor(BazilioVisitor):
    def __init__(self):
        self.notas_midi = []
        self.errores = 0
        self.octava_base = 4
        self.canal_actual = 1
        self.tempo = 120
        self.canales = {}
        self.instrumentos = {
            "piano": 0,
            "violin": 40,
            "guitarra": 24,
            "bajo": 32,
            "flauta": 73,
            "trompeta": 56,
            "organo": 19
        }
        self._canal()
    def _canal(self):
        if self.canal_actual not in self.canales:
            self.canales[self.canal_actual] = {
                "clave": "sol",
                "instrumento": 0,
                "tiempo": 0,
                "eventos": []
            }
        return self.canales[self.canal_actual]
    def error(self, mensaje):
        self.errores += 1
        print(f"Error semantico: {mensaje}")
    def visitElemento(self, ctx):
        if ctx.CANAL() is not None:
            numero = int(ctx.ENTERO().getText())
            if not 1 <= numero <= 8:
                self.error("El canal debe estar entre 1 y 8")
                return None
            self.canal_actual = numero
            self._canal()
            print(f"Canal seleccionado: {numero}")
            return None
        if ctx.CLAVE() is not None:
            clave = ctx.TEXTO().getText()[1:-1].strip().lower()
            if clave not in ("sol", "fa"):
                self.error('La clave debe ser "sol" o "fa"')
                return None
            self._canal()["clave"] = clave
            print(f"Clave: {clave}")
            return None
        if ctx.TEMPO() is not None:
            tempo = int(ctx.ENTERO().getText())
            if not 20 <= tempo <= 300:
                self.error("El tempo debe estar entre 20 y 300")
                return None
            self.tempo = tempo
            print(f"Tempo: {tempo} BPM")
            return None
        if ctx.INSTRUMENTO() is not None:
            if ctx.TEXTO() is not None:
                nombre = ctx.TEXTO().getText()[1:-1].strip().lower()
                if nombre not in self.instrumentos:
                    self.error(f"Instrumento desconocido: {nombre}")
                    return None
                instrumento = self.instrumentos[nombre]
            else:
                instrumento = int(ctx.ENTERO().getText())
            if not 0 <= instrumento <= 127:
                self.error("Instrumento fuera del rango MIDI")
                return None
            self._canal()["instrumento"] = instrumento
            print(f"Instrumento MIDI: {instrumento}")
            return None
        if ctx.SILENCIO() is not None:
            self._canal()["tiempo"] += 1
            self.notas_midi.append(-1)
            print(f"Canal {self.canal_actual}: Silencio")
            return None
        nota = ctx.NOTA().getText()
        nombre = nota[0]
        posicion = 1
        alteracion = 0
        if posicion < len(nota):
            if nota[posicion] == "#":
                alteracion = 1
                posicion += 1
            elif nota[posicion] == "b":
                alteracion = -1
                posicion += 1
        octava = self.octava_base
        if posicion < len(nota):
            octava = int(nota[posicion:])
        semitonos = {
            "C": 0,
            "D": 2,
            "E": 4,
            "F": 5,
            "G": 7,
            "A": 9,
            "B": 11
        }
        midi = (octava + 1) * 12 + semitonos[nombre] + alteracion
        if not 21 <= midi <= 108:
            self.error(f"{nota} fuera del rango del piano")
            return None
        frecuencia = 440 * (2 ** ((midi - 69) / 12))
        canal = self._canal()
        canal["eventos"].append({
            "nota": nota,
            "midi": midi,
            "inicio": canal["tiempo"],
            "dur": 1,
            "frecuencia": round(frecuencia, 2)
        })
        canal["tiempo"] += 1
        self.notas_midi.append(midi)
        print(
            f"Canal: {self.canal_actual} | "
            f"Nota: {nota} | "
            f"MIDI: {midi} | "
            f"Frecuencia: {frecuencia:.2f} Hz"
        )
        return None
