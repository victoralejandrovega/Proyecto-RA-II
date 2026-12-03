from PySide6.QtCore import QDate, QTime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                               QPushButton, QComboBox, QDateEdit, QTimeEdit,
                               QDialog, QDialogButtonBox)
from controlador.controlador_vuelos import AVIONES
from vista.utilidades import crear_tabla, llenar_tabla, error, confirmar


class DialogoVuelo(QDialog):
    def __init__(self, destinos, vuelo=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Editar vuelo" if vuelo else "Nuevo vuelo extraordinario")

        self.cmb_destino = QComboBox()
        for d in destinos:
            self.cmb_destino.addItem(d.nombre)
        self.cmb_avion = QComboBox()
        self.cmb_avion.addItems(list(AVIONES))
        self.fecha = QDateEdit()
        self.fecha.setCalendarPopup(True)
        self.fecha.setDate(QDate.currentDate())
        self.hora = QTimeEdit()
        self.hora.setDisplayFormat("HH:mm")
        self.hora.setTime(QTime(8, 0))

        if vuelo:
            self.cmb_destino.setCurrentText(vuelo.destino.nombre)
            self.cmb_avion.setCurrentText(vuelo.avion.modelo)
            self.cmb_destino.setEnabled(False)
            self.cmb_avion.setEnabled(False)
            self.fecha.setDate(QDate(vuelo.fecha.year, vuelo.fecha.month, vuelo.fecha.day))
            self.hora.setTime(QTime.fromString(vuelo.hora, "HH:mm"))

        form = QFormLayout()
        form.addRow("Destino:", self.cmb_destino)
        form.addRow("Avión:", self.cmb_avion)
        form.addRow("Fecha:", self.fecha)
        form.addRow("Hora:", self.hora)
        botones = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel)
        botones.accepted.connect(self.accept)
        botones.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(botones)

    def datos(self):
        return (self.cmb_destino.currentText(), self.cmb_avion.currentText(),
                self.fecha.date().toPython(), self.hora.time().toString("HH:mm"))


class TabVuelos(QWidget):
    """Listado de vuelos. El gerente puede crear, editar y eliminar."""

    def __init__(self, ctrl_vuelos, ctrl_destinos, ctrl_reservas, on_cambio):
        super().__init__()
        self.ctrl = ctrl_vuelos
        self.destinos = ctrl_destinos
        self.reservas = ctrl_reservas
        self.on_cambio = on_cambio

        self.tabla = crear_tabla(["Código", "Fecha", "Hora", "Destino", "Avión",
                                  "Asientos libres", "Carga disp. (kg)", "Tipo"])
        self.btn_nuevo = QPushButton("Nuevo vuelo extraordinario")
        self.btn_editar = QPushButton("Editar fecha/hora")
        self.btn_eliminar = QPushButton("Eliminar vuelo")
        botones = QHBoxLayout()
        for b in (self.btn_nuevo, self.btn_editar, self.btn_eliminar):
            botones.addWidget(b)

        layout = QVBoxLayout(self)
        layout.addWidget(self.tabla)
        layout.addLayout(botones)

        self.btn_nuevo.clicked.connect(self.nuevo)
        self.btn_editar.clicked.connect(self.editar)
        self.btn_eliminar.clicked.connect(self.eliminar)
        self.set_gerente(False)

    def set_gerente(self, es_gerente):
        for b in (self.btn_nuevo, self.btn_editar, self.btn_eliminar):
            b.setEnabled(es_gerente)
            b.setToolTip("" if es_gerente else "Solo el gerente puede hacer esto")

    def actualizar(self):
        llenar_tabla(self.tabla, [
            (v.codigo, v.fecha, v.hora, v.destino.nombre, v.avion.modelo,
             f"{v.asientos_libres()}/{v.avion.capacidad_pasajeros}",
             f"{v.carga_disponible_kg():g}",
             "Extraordinario" if v.extraordinario else "Regular")
            for v in self.ctrl.vuelos])

    def _vuelo_seleccionado(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            error(self, "Seleccione un vuelo de la tabla")
            return None
        return self.ctrl.vuelos[fila]

    def nuevo(self):
        dlg = DialogoVuelo(self.destinos.destinos, parent=self)
        if dlg.exec():
            nombre, avion, fecha, hora = dlg.datos()
            try:
                self.ctrl.agregar_extraordinario(
                    self.destinos.buscar_por_nombre(nombre), avion, fecha, hora)
            except ValueError as e:
                error(self, str(e))
                return
            self.on_cambio()

    def editar(self):
        vuelo = self._vuelo_seleccionado()
        if vuelo is None:
            return
        dlg = DialogoVuelo(self.destinos.destinos, vuelo, self)
        if dlg.exec():
            _, _, fecha, hora = dlg.datos()
            try:
                self.ctrl.editar(vuelo.codigo, fecha, hora)
            except ValueError as e:
                error(self, str(e))
                return
            self.on_cambio()

    def eliminar(self):
        vuelo = self._vuelo_seleccionado()
        if vuelo is None:
            return
        if confirmar(self, f"¿Eliminar el vuelo {vuelo.codigo}?"):
            try:
                self.ctrl.eliminar(vuelo.codigo)
            except ValueError as e:
                error(self, str(e))
                return
            self.on_cambio()
