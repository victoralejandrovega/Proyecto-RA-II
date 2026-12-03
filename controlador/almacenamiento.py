import json
import os
from datetime import date
from modelo import Vuelo, Pasaje, Encomienda, Venta
from controlador.controlador_vuelos import crear_avion


class Almacenamiento:
    """Guarda y carga los registros en archivos de texto (JSON)."""

    def __init__(self, carpeta=None):
        if carpeta is None:
            raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            carpeta = os.path.join(raiz, "datos")
        self.carpeta = carpeta

    def _ruta(self, nombre):
        return os.path.join(self.carpeta, nombre)

    def _escribir(self, nombre, datos):
        with open(self._ruta(nombre), "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)

    def _leer(self, nombre):
        with open(self._ruta(nombre), "r", encoding="utf-8") as f:
            return json.load(f)

    def hay_datos(self):
        return os.path.exists(self._ruta("vuelos.json"))

    def guardar(self, ctrl_clientes, ctrl_vuelos, ctrl_reservas):
        os.makedirs(self.carpeta, exist_ok=True)
        self._escribir("clientes.json", [
            {"rut": c.rut, "nombre": c.nombre, "telefono": c.telefono,
             "cantidad_vuelos": c.cantidad_vuelos}
            for c in ctrl_clientes.clientes])
        self._escribir("vuelos.json", [
            {"codigo": v.codigo, "destino": v.destino.nombre,
             "avion": v.avion.modelo, "fecha": v.fecha.isoformat(),
             "hora": v.hora, "extraordinario": v.extraordinario,
             "carga_usada_kg": v.carga_usada_kg,
             "asientos_ocupados": [a.numero for a in v.asientos if a.ocupado]}
            for v in ctrl_vuelos.vuelos])
        self._escribir("pasajes.json", [
            {"rut": p.cliente.rut, "vuelo": p.vuelo.codigo,
             "asiento": p.numero_asiento, "precio": p.precio_final}
            for p in ctrl_reservas.pasajes])
        self._escribir("encomiendas.json", [
            {"rut": e.cliente.rut, "vuelo": e.vuelo.codigo,
             "peso": e.peso_kg, "precio": e.precio_final}
            for e in ctrl_reservas.encomiendas])
        self._escribir("ventas.json", [
            {"id": v.id, "fecha": v.fecha.isoformat(), "tipo": v.tipo_servicio,
             "detalle": v.detalle, "medio": v.medio_pago, "monto": v.monto}
            for v in ctrl_reservas.ventas])

    def cargar(self, ctrl_destinos, ctrl_clientes, ctrl_vuelos, ctrl_reservas):
        """Devuelve True si cargo los datos; False si no hay o estan danados."""
        if not self.hay_datos():
            return False
        try:
            from modelo import Cliente
            clientes = [Cliente(d["rut"], d["nombre"], d["telefono"], d["cantidad_vuelos"])
                        for d in self._leer("clientes.json")]
            por_rut = {c.rut: c for c in clientes}

            vuelos = []
            for d in self._leer("vuelos.json"):
                destino = ctrl_destinos.buscar_por_nombre(d["destino"])
                v = Vuelo(d["codigo"], destino, crear_avion(d["avion"]),
                          date.fromisoformat(d["fecha"]), d["hora"], d["extraordinario"])
                v.carga_usada_kg = d["carga_usada_kg"]
                for a in v.asientos:
                    a.ocupado = a.numero in d["asientos_ocupados"]
                vuelos.append(v)
            por_codigo = {v.codigo: v for v in vuelos}

            pasajes = [Pasaje(por_rut[d["rut"]], por_codigo[d["vuelo"]],
                              d["asiento"], d["precio"])
                       for d in self._leer("pasajes.json")]
            encomiendas = [Encomienda(por_rut[d["rut"]], por_codigo[d["vuelo"]],
                                      d["peso"], d["precio"])
                           for d in self._leer("encomiendas.json")]
            ventas = [Venta(d["id"], date.fromisoformat(d["fecha"]), d["tipo"],
                            d["detalle"], d["medio"], d["monto"])
                      for d in self._leer("ventas.json")]
        except (OSError, ValueError, KeyError, AttributeError):
            return False

        ctrl_clientes.clientes = clientes
        ctrl_vuelos.vuelos = vuelos
        numeros = [int(v.codigo[3:]) for v in vuelos
                   if v.codigo.startswith("AC-") and v.codigo[3:].isdigit()]
        ctrl_vuelos.contador_codigo = (max(numeros) if numeros else 0) + 1
        ctrl_reservas.pasajes = pasajes
        ctrl_reservas.encomiendas = encomiendas
        ctrl_reservas.ventas = ventas
        ctrl_reservas.contador_venta = max([v.id for v in ventas], default=0) + 1
        return True
