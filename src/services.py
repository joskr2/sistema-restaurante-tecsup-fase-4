from datetime import datetime
from src.database import cargar_datos, guardar_datos

# Constantes de archivos
INVENTARIO_FILE = "inventario.json"
VENTAS_FILE = "ventas.json"


def obtener_inventario():
    return cargar_datos(INVENTARIO_FILE)


def guardar_producto(producto):
    inv = obtener_inventario()
    # Si tiene ID, actualizamos, si no, creamos
    if "id" in producto:
        for i, p in enumerate(inv):
            if p["id"] == producto["id"]:
                inv[i] = producto
                break
    else:
        nuevo_id = max([p["id"] for p in inv], default=0) + 1
        producto["id"] = nuevo_id
        inv.append(producto)

    guardar_datos(INVENTARIO_FILE, inv)

def registrar_venta(items_carrito, total, cliente_nombre="Publico General"):
    ventas = cargar_datos(VENTAS_FILE)
    nueva_venta = {
        "id": len(ventas) + 1,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cliente": cliente_nombre,
        "items": items_carrito,
        "total": total,
        "estado": "Completado"
    }
    ventas.append(nueva_venta)
    guardar_datos(VENTAS_FILE, ventas)

    inventario = obtener_inventario()
    for item in items_carrito:
        for prod in inventario:
            if prod["nombre"] == item["nombre"]:
                prod["stock"] -= item["cantidad"]
    guardar_datos(INVENTARIO_FILE, inventario)


def generar_reporte_grafico():
    # Usar backend no-GUI para carga rápida
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from collections import Counter

    ventas = cargar_datos(VENTAS_FILE)
    if not ventas:
        return False, "No hay ventas para graficar"

    productos = []
    for v in ventas:
        for item in v["items"]:
            productos.append(item["nombre"])

    conteo = Counter(productos)
    nombres = list(conteo.keys())
    cantidades = list(conteo.values())

    plt.figure(figsize=(10, 6))
    plt.bar(nombres, cantidades, color='skyblue')
    plt.title('Productos Más Vendidos')
    plt.xlabel('Producto')
    plt.ylabel('Cantidad')
    plt.xticks(rotation=45)
    plt.tight_layout()

    # Guardar gráfico en lugar de mostrar (backend Agg)
    plt.savefig('reports/grafico_ventas.png', dpi=100)
    plt.close()
    return True, "Gráfico guardado en reports/grafico_ventas.png"
