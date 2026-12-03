from datetime import date
from modelo import Pasaje, Encomienda, Venta

MEDIOS_PAGO = ["Efectivo", "Débito", "Crédito", "Transferencia"]


class ControladorReservas:
    """Gestiona pasajes, encomiendas y el registro de ventas."""

    def __init__(self):
        self.pasajes = []
        self.encomiendas = []
        self.ventas = []
        self.contador_venta = 1

    # ---------- precios ----------
    def _aplicar_descuentos(self, precio, cliente, descuento_gerente):
        if not 0 <= descuento_gerente <= 100:
            raise ValueError("El descuento debe estar entre 0 y 100")
        if cliente.es_frecuente():
            precio = precio * 0.9                      # 10% cliente frecuente
        precio = precio * (100 - descuento_gerente) / 100   # descuento del gerente
        return round(precio)

    def precio_pasaje(self, cliente, destino, emergencia=False, descuento_gerente=0):
        if emergencia:
            return 0      # estado de emergencia: personal de emergencias no paga
        return self._aplicar_descuentos(destino.precio_pasaje, cliente, descuento_gerente)

    def precio_encomienda(self, cliente, destino, peso_kg, descuento_gerente=0):
        return self._aplicar_descuentos(peso_kg * destino.precio_encomienda,
                                        cliente, descuento_gerente)

    # ---------- ventas ----------
    def _registrar_venta(self, tipo, detalle, medio_pago, monto):
        venta = Venta(self.contador_venta, date.today(), tipo, detalle, medio_pago, monto)
        self.contador_venta += 1
        self.ventas.append(venta)
        return venta

    def _quitar_venta(self, tipo, detalle):
        for v in self.ventas:
            if v.tipo_servicio == tipo and v.detalle == detalle:
                self.ventas.remove(v)
                return

    def resumen_ventas(self, fecha):
        ventas = [v for v in self.ventas if v.fecha == fecha]
        return len(ventas), sum(v.monto for v in ventas)

    # ---------- pasajes ----------
    def detalle_pasaje(self, pasaje):
        return (f"Pasaje {pasaje.vuelo.codigo} asiento "
                f"{pasaje.numero_asiento} - {pasaje.cliente.nombre}")

    def reservar_pasaje(self, cliente, vuelo, numero_asiento, medio_pago,
                        emergencia=False, descuento_gerente=0):
        precio = self.precio_pasaje(cliente, vuelo.destino, emergencia, descuento_gerente)
        if not vuelo.reservar_asiento(numero_asiento):
            raise ValueError("El asiento ya está ocupado")
        pasaje = Pasaje(cliente, vuelo, numero_asiento, precio)
        self.pasajes.append(pasaje)
        cliente.sumar_vuelo()
        self._registrar_venta("Pasaje", self.detalle_pasaje(pasaje), medio_pago, precio)
        return pasaje

    def cancelar_pasaje(self, pasaje):
        for a in pasaje.vuelo.asientos:
            if a.numero == pasaje.numero_asiento:
                a.ocupado = False
        self._quitar_venta("Pasaje", self.detalle_pasaje(pasaje))
        if pasaje.cliente.cantidad_vuelos > 0:
            pasaje.cliente.cantidad_vuelos -= 1
        self.pasajes.remove(pasaje)

    # ---------- encomiendas ----------
    def detalle_encomienda(self, enc):
        return (f"Encomienda {enc.vuelo.codigo} {enc.peso_kg:g} kg - "
                f"{enc.cliente.nombre}")

    def enviar_encomienda(self, cliente, vuelo, peso_kg, medio_pago, descuento_gerente=0):
        if peso_kg <= 0:
            raise ValueError("El peso debe ser mayor a 0")
        precio = self.precio_encomienda(cliente, vuelo.destino, peso_kg, descuento_gerente)
        if not vuelo.agregar_carga(peso_kg):
            raise ValueError("El vuelo no tiene capacidad de carga suficiente")
        enc = Encomienda(cliente, vuelo, peso_kg, precio)
        self.encomiendas.append(enc)
        self._registrar_venta("Encomienda", self.detalle_encomienda(enc), medio_pago, precio)
        return enc

    def eliminar_encomienda(self, enc):
        enc.vuelo.carga_usada_kg -= enc.peso_kg
        self._quitar_venta("Encomienda", self.detalle_encomienda(enc))
        self.encomiendas.remove(enc)

    # ---------- consultas ----------
    def tiene_registros(self, cliente):
        return any(p.cliente is cliente for p in self.pasajes) or \
               any(e.cliente is cliente for e in self.encomiendas)

    def tiene_registros_vuelo(self, vuelo):
        return any(p.vuelo is vuelo for p in self.pasajes) or \
               any(e.vuelo is vuelo for e in self.encomiendas)
