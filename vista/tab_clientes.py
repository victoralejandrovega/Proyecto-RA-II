from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                               QLineEdit, QPushButton, QSpinBox)
from vista.utilidades import crear_tabla, llenar_tabla, error, confirmar


class TabClientes(QWidget):
    """CRUD de clientes."""

    def __init__(self, ctrl_clientes, ctrl_reservas, on_cambio):
        super().__init__()
        self.ctrl = ctrl_clientes
        self.reservas = ctrl_reservas
        self.on_cambio = on_cambio

        self.txt_rut = QLineEdit()
        self.txt_rut.setPlaceholderText("12.345.678-9")
        self.txt_nombre = QLineEdit()
        self.txt_telefono = QLineEdit()
        self.spn_vuelos = QSpinBox()
        self.spn_vuelos.setRange(0, 10000)

        form = QFormLayout()
        form.addRow("RUT:", self.txt_rut)
        form.addRow("Nombre:", self.txt_nombre)
        form.addRow("Teléfono:", self.txt_telefono)
        form.addRow("Vuelos realizados:", self.spn_vuelos)

        self.btn_registrar = QPushButton("Registrar")
        self.btn_actualizar = QPushButton("Actualizar")
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_limpiar = QPushButton("Limpiar")
        botones = QHBoxLayout()
        for b in (self.btn_registrar, self.btn_actualizar,
                  self.btn_eliminar, self.btn_limpiar):
            botones.addWidget(b)

        self.tabla = crear_tabla(["RUT", "Nombre", "Teléfono", "Vuelos", "Frecuente (10%)"])

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addLayout(botones)
        layout.addWidget(self.tabla)

        self.btn_registrar.clicked.connect(self.registrar)
        self.btn_actualizar.clicked.connect(self.actualizar_cliente)
        self.btn_eliminar.clicked.connect(self.eliminar)
        self.btn_limpiar.clicked.connect(self.limpiar)
        self.tabla.itemSelectionChanged.connect(self._seleccionar)

    def set_gerente(self, es_gerente):
        pass

    def actualizar(self):
        llenar_tabla(self.tabla, [
            (c.rut, c.nombre, c.telefono, c.cantidad_vuelos,
             "Sí" if c.es_frecuente() else "No") for c in self.ctrl.clientes])

    def _seleccionar(self):
        fila = self.tabla.currentRow()
        if fila < 0 or fila >= len(self.ctrl.clientes):
            return
        c = self.ctrl.clientes[fila]
        self.txt_rut.setText(c.rut)
        self.txt_rut.setReadOnly(True)
        self.txt_nombre.setText(c.nombre)
        self.txt_telefono.setText(c.telefono)
        self.spn_vuelos.setValue(c.cantidad_vuelos)

    def limpiar(self):
        self.txt_rut.clear()
        self.txt_rut.setReadOnly(False)
        self.txt_nombre.clear()
        self.txt_telefono.clear()
        self.spn_vuelos.setValue(0)
        self.tabla.clearSelection()

    def registrar(self):
        try:
            self.ctrl.agregar(self.txt_rut.text(), self.txt_nombre.text(),
                              self.txt_telefono.text(), self.spn_vuelos.value())
        except ValueError as e:
            error(self, str(e))
            return
        self.limpiar()
        self.on_cambio()

    def actualizar_cliente(self):
        try:
            self.ctrl.editar(self.txt_rut.text(), self.txt_nombre.text(),
                             self.txt_telefono.text(), self.spn_vuelos.value())
        except ValueError as e:
            error(self, str(e))
            return
        self.on_cambio()

    def eliminar(self):
        fila = self.tabla.currentRow()
        if fila < 0:
            error(self, "Seleccione un cliente de la tabla")
            return
        cliente = self.ctrl.clientes[fila]
        if self.reservas.tiene_registros(cliente):
            error(self, "El cliente tiene pasajes o encomiendas registrados")
            return
        if confirmar(self, f"¿Eliminar a {cliente.nombre}?"):
            self.ctrl.eliminar(cliente.rut)
            self.limpiar()
            self.on_cambio()
