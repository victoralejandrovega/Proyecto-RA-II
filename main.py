"""AeroChinquihue - Proyecto RA II (Programación Orientada a Objetos)

Integrantes:
    - Víctor Vega
    - Matías Fernández
    - Javier Ramírez

Avance 2: interfaz gráfica con PySide6 (MVC).
"""
import sys
from datetime import date

from PySide6.QtWidgets import QApplication

from controlador import (ControladorDestinos, ControladorVuelos, ControladorClientes,
                         ControladorReservas, Almacenamiento)
from vista import VentanaPrincipal


def main():
    ctrl_destinos = ControladorDestinos()
    ctrl_clientes = ControladorClientes()
    ctrl_vuelos = ControladorVuelos()
    ctrl_reservas = ControladorReservas()
    almacenamiento = Almacenamiento()

    # si hay registros guardados se cargan; si no, se pueblan los datos iniciales
    if not almacenamiento.cargar(ctrl_destinos, ctrl_clientes, ctrl_vuelos, ctrl_reservas):
        ctrl_vuelos.poblar_vuelos(ctrl_destinos.destinos, date.today(), 7)
        ctrl_clientes.agregar("12.345.678-9", "Juan Pérez", "+56911111111", 3)
        almacenamiento.guardar(ctrl_clientes, ctrl_vuelos, ctrl_reservas)

    app = QApplication(sys.argv)
    ventana = VentanaPrincipal(ctrl_destinos, ctrl_clientes, ctrl_vuelos,
                               ctrl_reservas, almacenamiento)
    ventana.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
