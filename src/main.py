from src.services import (
    obtener_inventario,
    registrar_venta,
    generar_reporte_grafico
)
from src.ui import (
    menu_principal,
    mostrar_inventario,
    seleccionar_producto,
    console
)
from rich.panel import Panel
from time import sleep
import sys
import os

# --- AGREGA ESTAS 2 LÍNEAS AL PRINCIPIO ---
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
# ------------------------------------------


def realizar_pedido():
    carrito = []
    total = 0.0

    while True:
        inventario = obtener_inventario()
        producto = seleccionar_producto(inventario)

        # Verificar si es None o no es un dict
        if producto is None or not isinstance(producto, dict):
            break

        cantidad_str = console.input(
            f"[bold]¿Cuántos [cyan]{producto['nombre']}[/] deseas?: [/]")

        if not cantidad_str.isdigit():
            console.print("[red]❌ Por favor ingresa un número válido.[/]")
            sleep(1)
            continue

        cantidad = int(cantidad_str)

        if cantidad <= 0:
            console.print("[red]❌ La cantidad debe ser mayor a 0.[/]")
            sleep(1)
            continue

        if cantidad > producto['stock']:
            console.print(
                f"[red]❌ No hay suficiente stock (Disponibles: {producto['stock']}).[/]")
            sleep(1)
            continue

        subtotal = producto['precio'] * cantidad
        total += subtotal

        carrito.append({
            "id": producto['id'],
            "nombre": producto['nombre'],
            "cantidad": cantidad,
            "precio_unitario": producto['precio'],
            "subtotal": subtotal
        })

        console.print(
            f"[green]✅ Agregado: {producto['nombre']} x{cantidad}[/]")
        console.print(f"💰 Total acumulado: S/ {total:.2f}\n")

    if carrito:
        confirmar = console.input(
            "[bold yellow]¿Confirmar pedido? (s/n): [/]").lower()
        if confirmar == 's':
            registrar_venta(carrito, total)
            console.print(Panel(
                f"✅ Venta registrada correctamente!\nTotal: S/ {total:.2f}", style="bold green", expand=False))
            sleep(2)
        else:
            console.print("[red]🚫 Pedido cancelado.[/]")
            sleep(1)


def main():
    while True:
        opcion = menu_principal()

        if not opcion or "Salir" in opcion:
            console.print("[blue]¡Hasta luego! 👋[/]")
            break

        if "Inventario" in opcion:
            data = obtener_inventario()
            mostrar_inventario(data)
            console.input("\n[dim]Presiona Enter para volver...[/]")

        elif "Nuevo Pedido" in opcion:
            realizar_pedido()

        elif "Reportes" in opcion:
            exito, mensaje = generar_reporte_grafico()
            if not exito:
                console.print(f"[yellow]{mensaje}[/]")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSalida forzada por el usuario.")
