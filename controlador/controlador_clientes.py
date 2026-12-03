from modelo import Cliente


class ControladorClientes:
    def __init__(self):
        self.clientes = []

    def buscar_por_rut(self, rut):
        for c in self.clientes:
            if c.rut == rut.strip():
                return c
        return None

    def agregar(self, rut, nombre, telefono, cantidad_vuelos=0):
        rut, nombre, telefono = rut.strip(), nombre.strip(), telefono.strip()
        if not rut or not nombre or not telefono:
            raise ValueError("Todos los campos son obligatorios")
        if self.buscar_por_rut(rut):
            raise ValueError("Ya existe un cliente con ese RUT")
        cliente = Cliente(rut, nombre, telefono, cantidad_vuelos)
        self.clientes.append(cliente)
        return cliente

    def editar(self, rut, nombre, telefono, cantidad_vuelos):
        cliente = self.buscar_por_rut(rut)
        if cliente is None:
            raise ValueError("El cliente no existe")
        if not nombre.strip() or not telefono.strip():
            raise ValueError("Todos los campos son obligatorios")
        cliente.nombre = nombre.strip()
        cliente.telefono = telefono.strip()
        cliente.cantidad_vuelos = cantidad_vuelos

    def eliminar(self, rut):
        cliente = self.buscar_por_rut(rut)
        if cliente is None:
            raise ValueError("El cliente no existe")
        self.clientes.remove(cliente)
