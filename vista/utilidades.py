from PySide6.QtWidgets import (QMessageBox, QTableWidget, QTableWidgetItem,
                               QAbstractItemView, QHeaderView)


def pesos(monto):
    return "$" + f"{monto:,.0f}".replace(",", ".")


def error(parent, mensaje):
    QMessageBox.warning(parent, "Atención", mensaje)


def info(parent, mensaje):
    QMessageBox.information(parent, "AeroChinquihue", mensaje)


def confirmar(parent, mensaje):
    r = QMessageBox.question(parent, "Confirmar", mensaje)
    return r == QMessageBox.StandardButton.Yes


def crear_tabla(columnas):
    t = QTableWidget(0, len(columnas))
    t.setHorizontalHeaderLabels(columnas)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    t.verticalHeader().setVisible(False)
    return t


def llenar_tabla(tabla, filas):
    tabla.setRowCount(0)
    for fila in filas:
        r = tabla.rowCount()
        tabla.insertRow(r)
        for c, valor in enumerate(fila):
            tabla.setItem(r, c, QTableWidgetItem(str(valor)))


def llenar_combo(combo, items):
    """items: lista de (texto, dato). Mantiene la seleccion si el dato sigue existiendo."""
    combo.blockSignals(True)
    actual = combo.currentData()
    combo.clear()
    for texto, dato in items:
        combo.addItem(texto, dato)
    indice = combo.findData(actual)
    if indice >= 0:
        combo.setCurrentIndex(indice)
    combo.blockSignals(False)
