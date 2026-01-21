import questionary
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt

console = Console()

def encabezado():
    console.clear()
    console.print(Panel.fit("🍽️  SISTEMA RESTAURANTE FASE 4", style="bold blue on white"))

def menu_principal():
    encabezado()
    return questionary.select(
        "Seleccione una opción:",
        choices=[
            "📦 Ver Inventario",
            "🛒 Nuevo Pedido",
            "📈 Reportes y Gráficos",
            "❌ Salir"
        ],
        use_indicator=True
    ).ask()

def mostrar_inventario(productos):
    table = Table(title="📦 Inventario Actual")
    
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Producto", style="magenta")
    table.add_column("Categoría", style="white")
    table.add_column("Precio", justify="right", style="green")
    table.add_column("Stock", justify="right")
    table.add_column("Estado", justify="center")

    for p in productos:
        stock = p.get('stock', 0)
        if stock == 0:
            estado = "[bold red]AGOTADO[/]"
            stock_str = f"[red]{stock}[/]"
        elif stock < 10:
            estado = "[yellow]⚠️ BAJO[/]"
            stock_str = f"[yellow]{stock}[/]"
        else:
            estado = "[green]OK[/]"
            stock_str = str(stock)

        table.add_row(
            str(p['id']),
            p['nombre'],
            p.get('categoria', '-'),
            f"S/ {p['precio']:.2f}",
            stock_str,
            estado
        )

    console.print(table)

def seleccionar_producto(productos):
    opciones = []
    for p in productos:
        if p['stock'] > 0:
            opciones.append(questionary.Choice(
                title=f"{p['nombre']} - S/ {p['precio']:.2f} (Stock: {p['stock']})",
                value=p,
                disabled=False
            ))

    if not opciones:
        return None

    opciones.append(questionary.Choice(
        title="🔙 Cancelar / Terminar Selección",
        value=None,
        disabled=False
    ))

    return questionary.select(
        "Agrega un producto al pedido:",
        choices=opciones
    ).ask()
