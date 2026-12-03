from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QLabel, QComboBox, QTabWidget)
from vista.utilidades import error
from vista.tab_vuelos import TabVuelos
from vista.tab_clientes import TabClientes
from vista.tab_pasajes import TabPasajes
from vista.tab_encomiendas import TabEncomiendas
from vista.tab_ventas import TabVentas


class VentanaPrincipal(QMainWindow):
    def __init__(self, ctrl_destinos, ctrl_clientes, ctrl_vuelos, ctrl_reservas,
                 almacenamiento):
        super().__init__()
        self.setWindowTitle("AeroChinquihue")
        self.resize(1000, 650)

        self.ctrl_clientes = ctrl_clientes
        self.ctrl_vuelos = ctrl_vuelos
        self.ctrl_reservas = ctrl_reservas
        self.almacenamiento = almacenamiento

        self.cmb_perfil = QComboBox()
        self.cmb_perfil.addItems(["Asistente", "Gerente"])
        fila = QHBoxLayout()
        fila.addWidget(QLabel("Perfil:"))
        fila.addWidget(self.cmb_perfil)
        fila.addStretch()

        self.tabs = [
            TabVuelos(ctrl_vuelos, ctrl_destinos, ctrl_reservas, self.datos_cambiaron),
            TabClientes(ctrl_clientes, ctrl_reservas, self.datos_cambiaron),
            TabPasajes(ctrl_clientes, ctrl_destinos, ctrl_vuelos, ctrl_reservas,
                       self.datos_cambiaron),
            TabEncomiendas(ctrl_clientes, ctrl_destinos, ctrl_vuelos, ctrl_reservas,
                           self.datos_cambiaron),
            TabVentas(ctrl_vuelos, ctrl_reservas),
        ]
        self.panel = QTabWidget()
        for tab, titulo in zip(self.tabs, ["Vuelos", "Clientes", "Pasajes",
                                           "Encomiendas", "Resumen de ventas"]):
            self.panel.addTab(tab, titulo)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addLayout(fila)
        layout.addWidget(self.panel)
        self.setCentralWidget(central)

        self.cmb_perfil.currentIndexChanged.connect(self._cambiar_perfil)
        self._cambiar_perfil()
        self.refrescar()

    def _cambiar_perfil(self):
        es_gerente = self.cmb_perfil.currentText() == "Gerente"
        for tab in self.tabs:
            tab.set_gerente(es_gerente)
        indice_resumen = len(self.tabs) - 1
        self.panel.setTabEnabled(indice_resumen, es_gerente)
        if not es_gerente and self.panel.currentIndex() == indice_resumen:
            self.panel.setCurrentIndex(0)

    def refrescar(self):
        for tab in self.tabs:
            tab.actualizar()

    def datos_cambiaron(self):
        """Se llama despues de cada cambio: guarda en archivos y refresca la GUI."""
        try:
            self.almacenamiento.guardar(self.ctrl_clientes, self.ctrl_vuelos,
                                        self.ctrl_reservas)
        except OSError as e:
            error(self, f"No se pudieron guardar los datos: {e}")
        self.refrescar()
