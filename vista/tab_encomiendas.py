from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                               QLabel, QPushButton, QComboBox, QSpinBox, QDoubleSpinBox)
from controlador.controlador_reservas import MEDIOS_PAGO
from vista.utilidades import (crear_tabla, llenar_tabla, llenar_combo,
                              error, info, confirmar, pesos)


class TabEncomiendas(QWidget):
    """Envio de encomiendas y listado de encomiendas."""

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
        self.spn_peso = QDoubleSpinBox()
        self.spn_peso.setRange(0.1, 2000)
        self.spn_peso.setDecimals(1)
        self.spn_peso.setSuffix(" kg")
        self.spn_peso.setValue(1.0)
        self.cmb_pago = QComboBox()
        self.cmb_pago.addItems(MEDIOS_PAGO)
        self.spn_descuento = QSpinBox()
        self.spn_descuento.setRange(0, 100)
        self.spn_descuento.setSuffix(" %")
        self.lbl_precio = QLabel("Precio: -")
        self.lbl_precio.setStyleSheet("font-weight: bold; font-size: 16px;")

        form = QFormLayout()
        form.addRow("Cliente:", self.cmb_cliente)
        form.addRow("Destino:", self.cmb_destino)
        form.addRow("Vuelo:", self.cmb_vuelo)
        form.addRow("Peso:", self.spn_peso)
        form.addRow("Medio de pago:", self.cmb_pago)
        form.addRow("Descuento especial (gerente):", self.spn_descuento)

        self.btn_enviar = QPushButton("Enviar encomienda")
        self.btn_eliminar = QPushButton("Eliminar encomienda seleccionada")
        botones = QHBoxLayout()
        botones.addWidget(self.btn_enviar)
        botones.addWidget(self.btn_eliminar)

        self.tabla = crear_tabla(["Cliente", "Vuelo", "Destino", "Fecha", "Peso (kg)", "Precio"])

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.lbl_precio)
        layout.addLayout(botones)
        layout.addWidget(self.tabla)

        self.cmb_destino.currentIndexChanged.connect(self._cargar_vuelos)
        self.cmb_cliente.currentIndexChanged.connect(self._actualizar_precio)
        self.spn_peso.valueChanged.connect(self._actualizar_precio)
        self.spn_descuento.valueChanged.connect(self._actualizar_precio)
        self.btn_enviar.clicked.connect(self.enviar)
        self.btn_eliminar.clicked.connect(self.eliminar)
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
            (e.cliente.nombre, e.vuelo.codigo, e.vuelo.destino.nombre, e.vuelo.fecha,
             f"{e.peso_kg:g}", pesos(e.precio_final))
            for e in self.reservas.encomiendas])

    def _cargar_vuelos(self):
        nombre = self.cmb_destino.currentData()
        disponibles = [v for v in self.vuelos.vuelos_a_destino(nombre)
                       if v.carga_disponible_kg() > 0]
        llenar_combo(self.cmb_vuelo, [
            (f"{v.codigo} - {v.fecha} {v.hora} (carga libre: "
             f"{v.carga_disponible_kg():g} kg)", v.codigo) for v in disponibles])
        self._actualizar_precio()

    def _actualizar_precio(self):
        cliente = self.clientes.buscar_por_rut(self.cmb_cliente.currentData() or "")
        destino = self.destinos.buscar_por_nombre(self.cmb_destino.currentData() or "")
        if cliente is None or destino is None:
            self.lbl_precio.setText("Precio: -")
            return
        precio = self.reservas.precio_encomienda(cliente, destino, self.spn_peso.value(),
                                                 self.spn_descuento.value())
        nota = " (10% cliente frecuente incluido)" if cliente.es_frecuente() else ""
        self.lbl_precio.setText(f"Precio: {pesos(precio)}{nota}")

    def enviar(self):
        cliente = self.clientes.buscar_por_rut(self.cmb_cliente.currentData() or "")
        vuelo = self.vuelos.buscar_por_codigo(self.cmb_vuelo.currentData() or "")
        if cliente is None:
            error(self, "Debe registrar y seleccionar un cliente")
            return
        if vuelo is None:
            error(self, "No hay vuelos con capacidad de carga para ese destino")
            return
        try:
            enc = self.reservas.enviar_encomienda(
                cliente, vuelo, self.spn_peso.value(), self.cmb_pago.currentText(),
                self.spn_descuento.value())
        except ValueError as e:
            error(self, str(e))
            return
        info(self, f"Encomienda registrada en el vuelo {vuelo.codigo} "
                   f"({vuelo.fecha}).\nPrecio: {pesos(enc.precio_final)}")
        self.on_cambio()

    def eliminar(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            error(self, "Seleccione una encomienda de la tabla")
            return
        if confirmar(self, "¿Eliminar la encomienda seleccionada?"):
            self.reservas.eliminar_encomienda(self.reservas.encomiendas[fila])
            self.on_cambio()
