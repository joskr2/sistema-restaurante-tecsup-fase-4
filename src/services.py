from datetime import datetime
from src.database import (
    leer_inventario,
    actualizar_stock_db,
    guardar_venta_db,
    leer_ventas
)

# --- LÓGICA DE INVENTARIO ---


def obtener_inventario():
    return leer_inventario()

# --- LÓGICA DE VENTAS ---


def registrar_venta(items_carrito, total, cliente_nombre="Publico General"):
    # 1. Crear el objeto venta
    nueva_venta = {
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cliente": cliente_nombre,
        "items": items_carrito,
        "total": total
    }

    # 2. Guardar en SQLite
    guardar_venta_db(nueva_venta)

    # 3. Actualizar stock en SQLite
    for item in items_carrito:
        actualizar_stock_db(item["id"], item["cantidad"])

# --- LÓGICA DE GRÁFICOS ---


def generar_reporte_grafico():
    print("⏳ Cargando librerías gráficas...")

    import matplotlib.pyplot as plt
    from collections import Counter

    ventas = leer_ventas()  # Ahora lee desde SQL

    if not ventas:
        return False, "No hay ventas registradas en la base de datos."

    productos = []
    for v in ventas:
        for item in v["items"]:
            productos.append(item["nombre"])

    conteo = Counter(productos)
    nombres = list(conteo.keys())
    cantidades = list(conteo.values())

    plt.figure(figsize=(10, 6))
    plt.bar(nombres, cantidades, color='salmon')
    plt.title('Productos Más Vendidos (Datos SQL)')
    plt.xlabel('Producto')
    plt.ylabel('Cantidad')
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.show()
    return True, "Gráfico generado exitosamente"
