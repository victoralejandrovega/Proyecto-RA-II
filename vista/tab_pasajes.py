from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                               QLabel, QPushButton, QComboBox, QCheckBox, QSpinBox)
from controlador.controlador_reservas import MEDIOS_PAGO
from vista.utilidades import (crear_tabla, llenar_tabla, llenar_combo,
                              error, info, confirmar, pesos)


class TabPasajes(QWidget):
    """Reserva de pasajes (con eleccion de asiento) y listado de pasajes."""

    def __init__(self, ctrl_clientes, ctrl_destinos, ctrl_vuelos, ctrl_reservas, on_cambio):
        super().__init__()
        self.clientes = ctrl_clientes
        self.destinos = ctrl_destinos
        self.vuelos = ctrl_vuelos
        self.reservas = ctrl_reservas
        self.on_cambio = on_cambio

        self.cmb_cliente = QComboBox()
        self.cmb_destino = QComboBox()
        for d in self.destinos.destinos:
            self.cmb_destino.addItem(d.nombre, d.nombre)
        self.cmb_vuelo = QComboBox()
        self.cmb_asiento = QComboBox()
        self.cmb_pago = QComboBox()
        self.cmb_pago.addItems(MEDIOS_PAGO)
        self.chk_emergencia = QCheckBox("Personal de emergencias (estado de emergencia)")
        self.spn_descuento = QSpinBox()
        self.spn_descuento.setRange(0, 100)
        self.spn_descuento.setSuffix(" %")
        self.lbl_precio = QLabel("Precio: -")
        self.lbl_precio.setStyleSheet("font-weight: bold; font-size: 16px;")

        form = QFormLayout()
        form.addRow("Cliente:", self.cmb_cliente)
        form.addRow("Destino:", self.cmb_destino)
        form.addRow("Vuelo:", self.cmb_vuelo)
        form.addRow("Asiento:", self.cmb_asiento)
        form.addRow("Medio de pago:", self.cmb_pago)
        form.addRow("", self.chk_emergencia)
        form.addRow("Descuento especial (gerente):", self.spn_descuento)

        self.btn_reservar = QPushButton("Reservar pasaje")
        self.btn_cancelar = QPushButton("Cancelar pasaje seleccionado")
        botones = QHBoxLayout()
        botones.addWidget(self.btn_reservar)
        botones.addWidget(self.btn_cancelar)

        self.tabla = crear_tabla(["Cliente", "Vuelo", "Destino", "Fecha", "Hora",
                                  "Asiento", "Precio"])

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.lbl_precio)
        layout.addLayout(botones)
        layout.addWidget(self.tabla)

        self.cmb_destino.currentIndexChanged.connect(self._cargar_vuelos)
        self.cmb_vuelo.currentIndexChanged.connect(self._cargar_asientos)
        self.cmb_cliente.currentIndexChanged.connect(self._actualizar_precio)
        self.chk_emergencia.stateChanged.connect(self._actualizar_precio)
        self.spn_descuento.valueChanged.connect(self._actualizar_precio)
        self.btn_reservar.clicked.connect(self.reservar)
        self.btn_cancelar.clicked.connect(self.cancelar)
        self.set_gerente(False)

    def set_gerente(self, es_gerente):
        self.spn_descuento.setEnabled(es_gerente)
        if not es_gerente:
            self.spn_descuento.setValue(0)

    def actualizar(self):
        llenar_combo(self.cmb_cliente,
                     [(f"{c.nombre} ({c.rut})", c.rut) for c in self.clientes.clientes])
        self._cargar_vuelos()
        llenar_tabla(self.tabla, [
            (p.cliente.nombre, p.vuelo.codigo, p.vuelo.destino.nombre, p.vuelo.fecha,
             p.vuelo.hora, p.numero_asiento, pesos(p.precio_final))
            for p in self.reservas.pasajes])

    def _cargar_vuelos(self):
        nombre = self.cmb_destino.currentData()
        disponibles = [v for v in self.vuelos.vuelos_a_destino(nombre)
                       if v.asientos_libres() > 0]
        llenar_combo(self.cmb_vuelo, [
            (f"{v.codigo} - {v.fecha} {v.hora} ({v.avion.modelo}, "
             f"{v.asientos_libres()} libres)", v.codigo) for v in disponibles])
        self._cargar_asientos()

    def _cargar_asientos(self):
        vuelo = self.vuelos.buscar_por_codigo(self.cmb_vuelo.currentData() or "")
        libres = [] if vuelo is None else [a.numero for a in vuelo.asientos if not a.ocupado]
        llenar_combo(self.cmb_asiento, [(str(n), n) for n in libres])
        self._actualizar_precio()

    def _actualizar_precio(self):
        cliente = self.clientes.buscar_por_rut(self.cmb_cliente.currentData() or "")
        destino = self.destinos.buscar_por_nombre(self.cmb_destino.currentData() or "")
        if cliente is None or destino is None:
            self.lbl_precio.setText("Precio: -")
            return
        precio = self.reservas.precio_pasaje(cliente, destino,
                                             self.chk_emergencia.isChecked(),
                                             self.spn_descuento.value())
        nota = " (10% cliente frecuente incluido)" if cliente.es_frecuente() else ""
        self.lbl_precio.setText(f"Precio: {pesos(precio)}{nota}")

    def reservar(self):
        cliente = self.clientes.buscar_por_rut(self.cmb_cliente.currentData() or "")
        vuelo = self.vuelos.buscar_por_codigo(self.cmb_vuelo.currentData() or "")
        asiento = self.cmb_asiento.currentData()
        if cliente is None:
            error(self, "Debe registrar y seleccionar un cliente")
            return
        if vuelo is None or asiento is None:
            error(self, "No hay vuelos o asientos disponibles para ese destino")
            return
        try:
            pasaje = self.reservas.reservar_pasaje(
                cliente, vuelo, asiento, self.cmb_pago.currentText(),
                self.chk_emergencia.isChecked(), self.spn_descuento.value())
        except ValueError as e:
            error(self, str(e))
            return
        info(self, f"Pasaje reservado: vuelo {vuelo.codigo}, asiento {asiento}.\n"
                   f"Precio: {pesos(pasaje.precio_final)}")
        self.chk_emergencia.setChecked(False)
        self.on_cambio()

    def cancelar(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            error(self, "Seleccione un pasaje de la tabla")
            return
        if confirmar(self, "¿Cancelar el pasaje seleccionado?"):
            self.reservas.cancelar_pasaje(self.reservas.pasajes[fila])
            self.on_cambio()
