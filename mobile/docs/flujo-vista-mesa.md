# Flujo de la vista Mesa

La vista está implementada en `src/app/mesa.tsx`. Este documento describe el recorrido desde que se abre la pantalla hasta que una cuenta se guarda, se imprime o se cierra.

## Diagrama general

```mermaid
flowchart TD
    A[Abrir pantalla Mesa] --> B{Hay sesión?}
    B -- No --> C[Mostrar aviso para iniciar sesión]
    B -- Sí --> D[Cargar mesas, categorías, productos, ingredientes, consumos y movimientos]
    D --> E{Carga completa?}
    E -- Error --> F[Mostrar error y opción Reintentar]
    E -- Sí --> G[Mostrar tarjetas de mesas y barras]
    G --> H[Mostrar estado, tiempo y monto]
    H --> I[Seleccionar mesa o barra]
    I --> J{Tipo de cuenta}
    J -- Mesa --> K[Usar el movimiento asociado a la mesa]
    J -- Barra --> L[Mostrar movimientos de la barra]
    L --> M[Seleccionar un movimiento existente]
    L --> N[Crear movimiento con Nuevo]
    M --> O[Mostrar consumos de ese movimiento]
    N --> O
    K --> P[Elegir categoría y producto]
    O --> P
    P --> Q{Producto ya registrado?}
    Q -- Sí --> R[Actualizar cantidad o quitarlo si queda en cero]
    Q -- No --> S[Crear consumo asociado al movimiento]
    R --> T[Recalcular subtotal y total]
    S --> T
    T --> U{Acción de cuenta}
    U -- Seguir atendiendo --> P
    U -- Imprimir cuenta --> V[Imprimir el movimiento seleccionado]
    U -- Cancelar --> W[Anular consumos y cerrar mesa]
    U -- Finalizar cuenta --> X[Guardar y liberar la cuenta]
    X --> Y{Tipo de cuenta}
    Y -- Mesa --> Z[Imprimir comprobante de la mesa]
    Y -- Barra --> AA[Imprimir factura unificada de todos sus movimientos]
```

## Lo que se ve en pantalla

- **Lista inicial:** cada tarjeta muestra el estado, el tiempo desde `hora_inicio` y el importe. En una mesa, el importe corresponde a su movimiento asociado; en una barra, suma los movimientos asociados.
- **Tiempo:** se calcula usando `hora_inicio` y la pantalla refresca el reloj cada 30 segundos.
- **Cuenta de mesa:** usa el `id_mov` asociado directamente a la mesa.
- **Cuenta de barra:** presenta sus movimientos en tarjetas. Al seleccionar una, los productos, propina, domicilio y total pertenecen a ese movimiento. **Nuevo** crea otro movimiento para la barra.
- La propina automática configurada no se aplica a los movimientos de barra; allí se puede conservar o ingresar una propina manual.

## Registro de productos

1. Se elige una categoría y se ajusta la cantidad del producto.
2. Si el producto requiere preparación, se pueden configurar ingredientes y opciones.
3. Al guardar, una línea existente del mismo producto se actualiza; si la cantidad queda en cero, se elimina. Si no existe, se crea un consumo vinculado al movimiento seleccionado.
4. El subtotal se forma con las líneas de consumo y sus descuentos. El total suma subtotal, propina y domicilio.

## Acciones de la cuenta

- **Imprimir cuenta:** genera el comprobante individual de la mesa o del movimiento seleccionado en barra.
- **Cancelar:** pide confirmación, anula los consumos y cierra la mesa o barra.
- **Finalizar cuenta:** persiste los datos del movimiento y libera la cuenta; en barra incluye todos sus movimientos e imprime una factura unificada.

## Endpoints principales

| Uso | Endpoint |
| --- | --- |
| Cargar mesas | `GET /mesas/` |
| Cargar catálogos y relaciones | `GET /categorias/`, `GET /productos/`, `GET /ingredientes/`, `GET /producto-ingredientes/` |
| Cargar consumos y movimientos | `GET /mesasC/`, `GET /movimientos/` |
| Activar una mesa o barra | `PATCH /mesas/{id}/estado?new_state=true` |
| Crear movimiento de barra | `POST /movimientos/` |
| Crear, editar o eliminar consumo | `POST /mesasC/`, `PUT /mesasC/{id}`, `DELETE /mesasC/{id}` |
| Finalizar o cerrar cuenta | `POST /mesas/{id}/finalizar`, `PATCH /mesas/{id}/cerrar` |
