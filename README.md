# AeroChinquihue

Sistema en Python para gestionar los vuelos, pasajes y encomiendas de **AeroChinquihue**, una empresa aeronáutica con sede en Puerto Montt que conecta comunidades apartadas de la región de Los Lagos desde el Aeródromo La Paloma.

Proyecto RA II del ramo **Programación Orientada a Objetos**, Universidad de Los Lagos.

## Integrantes

- Víctor Vega
- Matías Fernández
- Javier Ramírez

## Qué hace

### Asistente

- Registra, edita y elimina clientes.
- Consulta los vuelos, con sus asientos libres y carga disponible.
- Reserva pasajes eligiendo destino, vuelo y asiento, y permite cancelarlos.
- Envía encomiendas según la capacidad de carga del vuelo, y permite eliminarlas.
- Muestra el precio antes de confirmar y registra el medio de pago (efectivo, débito, crédito o transferencia).

### Gerente

Puede hacer todo lo anterior y además:

- Agregar vuelos extraordinarios, editar fecha y hora, y eliminar vuelos.
- Aplicar un descuento especial (0 a 100 %).
- Revisar las ventas del día, los vuelos en servicio y su disponibilidad.

### Reglas del negocio

- 10 % de descuento a clientes con más de 10 vuelos. Se aplica antes del descuento del gerente.
- En estado de emergencia, el personal de emergencias no paga pasaje.
- No se puede reservar un asiento ocupado ni superar la carga máxima del avión.
- No se puede eliminar un vuelo que tenga pasajes o encomiendas, ni un cliente con registros.

## Destinos y precios

| Destinos | Pasaje (por persona) | Encomienda (por kg) |
|---|---|---|
| Cochamó, Puelo Bajo, Contao | $20.000 | $5.000 |
| Rio Negro, Pupelde | $25.000 | $6.000 |
| Chepu, Ayacara | $30.000 | $8.000 |
| Pillán, Reñihue, Isla Quenac, Palqui | $40.000 | $12.000 |
| Chaitén, Santa Bárbara | $50.000 | $15.000 |

## Aviones

| Modelo | Pasajeros | Carga máxima |
|---|---|---|
| Cessna 310 | 5 | 910 kg |
| Cessna 208 Caravan | 9 | 1.315 kg |
| LET 410 UVP-E20 | 19 | 1.800 kg |

## Estructura (patrón MVC)

| Carpeta o archivo | Descripción |
|---|---|
| `modelo/` | Clases con los datos: Persona, Cliente, Gerente, Asistente, Destino, Avion (y sus 3 tipos), Asiento, Vuelo, Pasaje, Encomienda y Venta |
| `vista/` | Interfaz gráfica (PySide6): ventana principal y una pestaña por sección |
| `controlador/` | Lógica de destinos, clientes, vuelos, reservas y almacenamiento |
| `datos/` | Registros guardados en archivos `.json` |
| `main.py` | Programa principal con interfaz gráfica |
| `main_consola.py` | Versión de consola del Avance 1 |

## Cómo ejecutar

Requiere Python 3.9 o superior.

```
pip install -r requirements.txt
python main.py
```

En la ventana, el selector **Perfil** cambia entre *Asistente* y *Gerente*.

El proyecto incluye vuelos cargados del 16/12/2026 al 22/12/2026. Para empezar de cero, borrar los archivos `.json` de la carpeta `datos/`: al abrir el programa se crean los vuelos de los próximos 7 días. Esto elimina también los clientes, pasajes, encomiendas y ventas guardados.

## Avances

- **Avance 1:** diagrama de clases, maquetas de interfaces, creación de objetos y poblamiento de datos de los vuelos.
- **Avance 2:** interfaz gráfica con CRUD, reservas de pasajes, envío de encomiendas y almacenamiento de registros.
- **Avance 3:** software funcional completo, diagrama de clases de software, maquetas e informe final.
