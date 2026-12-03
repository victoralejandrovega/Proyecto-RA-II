from datetime import timedelta, datetime
from modelo import Vuelo, Cessna310, Cessna208Caravan, Let410

# tipos de avion disponibles (modelo -> clase)
AVIONES = {
    "CESSNA 310": Cessna310,
    "CESSNA 208 CARAVAN": Cessna208Caravan,
    "LET 410 UVP-E20": Let410,
}


def crear_avion(modelo):
    return AVIONES[modelo]()


class ControladorVuelos:
    def __init__(self):
        self.vuelos = []
        self.contador_codigo = 1

    def poblar_vuelos(self, destinos, fecha_inicio, cantidad_dias):

        horas = ["08:00", "09:00", "10:00", "11:00", "12:00", "14:00", "15:00"]

        for dia in range(cantidad_dias):
            fecha = fecha_inicio + timedelta(days=dia)
            i = 0
            for d in destinos:
                if d.precio_pasaje <= 20000:
                    avion = Cessna310()
                elif d.precio_pasaje <= 30000:
                    avion = Cessna208Caravan()
                else:
                    avion = Let410()
                hora = horas[i % len(horas)]
                codigo = f"AC-{self.contador_codigo:03d}"
                self.contador_codigo += 1
                self.vuelos.append(Vuelo(codigo, d, avion, fecha, hora))
                i += 1

    # ---------- CRUD de vuelos ----------
    def buscar_por_codigo(self, codigo):
        for v in self.vuelos:
            if v.codigo == codigo:
                return v
        return None

    def vuelos_a_destino(self, nombre_destino):
        return [v for v in self.vuelos if v.destino.nombre == nombre_destino]

    def _validar_hora(self, hora):
        try:
            datetime.strptime(hora, "%H:%M")
        except ValueError:
            raise ValueError("La hora debe tener formato HH:MM")

    def agregar_extraordinario(self, destino, modelo_avion, fecha, hora):
        # el gerente puede incluir vuelos extraordinarios por motivos urgentes
        self._validar_hora(hora)
        n = 1
        while self.buscar_por_codigo(f"EX-{n:03d}"):
            n += 1
        vuelo = Vuelo(f"EX-{n:03d}", destino, crear_avion(modelo_avion),
                      fecha, hora, True)
        self.vuelos.append(vuelo)
        return vuelo

    def editar(self, codigo, fecha, hora):
        self._validar_hora(hora)
        vuelo = self.buscar_por_codigo(codigo)
        if vuelo is None:
            raise ValueError("El vuelo no existe")
        vuelo.fecha = fecha
        vuelo.hora = hora

    def eliminar(self, codigo):
        vuelo = self.buscar_por_codigo(codigo)
        if vuelo is None:
            raise ValueError("El vuelo no existe")
        if vuelo.carga_usada_kg > 0 or \
                vuelo.asientos_libres() < vuelo.avion.capacidad_pasajeros:
            raise ValueError("No se puede eliminar un vuelo con pasajes o encomiendas")
        self.vuelos.remove(vuelo)
