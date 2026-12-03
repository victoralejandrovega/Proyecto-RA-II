from datetime import date
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from vista.utilidades import crear_tabla, llenar_tabla, pesos


class TabVentas(QWidget):
    """Resumen para el gerente: ventas del dia y vuelos en servicio."""

    def __init__(self, ctrl_vuelos, ctrl_reservas):
        super().__init__()
        self.vuelos = ctrl_vuelos
        self.reservas = ctrl_reservas

        self.lbl_resumen = QLabel()
        self.lbl_resumen.setStyleSheet("font-size: 15px;")
        self.lbl_vuelos = QLabel()
        self.lbl_vuelos.setStyleSheet("font-size: 15px;")
        self.tabla = crear_tabla(["ID", "Fecha", "Servicio", "Detalle", "Medio de pago", "Monto"])

        layout = QVBoxLayout(self)
        layout.addWidget(self.lbl_resumen)
        layout.addWidget(self.lbl_vuelos)
        layout.addWidget(self.tabla)

    def set_gerente(self, es_gerente):
        pass

    def actualizar(self):
        cantidad, total = self.reservas.resumen_ventas(date.today())
        self.lbl_resumen.setText(f"Ventas de hoy: {cantidad}  |  Total: {pesos(total)}")
        libres = sum(v.asientos_libres() for v in self.vuelos.vuelos)
        carga = sum(v.carga_disponible_kg() for v in self.vuelos.vuelos)
        self.lbl_vuelos.setText(f"Vuelos en servicio: {len(self.vuelos.vuelos)}  |  "
                                f"Asientos disponibles: {libres}  |  "
                                f"Carga disponible: {carga:g} kg")
        llenar_tabla(self.tabla, [
            (v.id, v.fecha, v.tipo_servicio, v.detalle, v.medio_pago, pesos(v.monto))
            for v in self.reservas.ventas])
