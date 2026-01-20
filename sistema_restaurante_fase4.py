
import json
import csv
import os
import pickle
from datetime import datetime, date, timedelta
from typing import List, Set, Dict, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, asdict, field
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from collections import defaultdict, Counter
import statistics


# ========== CONFIGURACIÓN ==========
class Configuracion:
    """Configuración del sistema"""
    ARCHIVO_VENTAS = "ventas.json"
    ARCHIVO_INVENTARIO = "inventario.json"
    ARCHIVO_CLIENTES = "clientes.json"
    ARCHIVO_BACKUP = "backup.pkl"
    CARPETA_REPORTES = "reportes"
    
    @staticmethod
    def inicializar_directorios():
        """Crea los directorios necesarios si no existen"""
        if not os.path.exists(Configuracion.CARPETA_REPORTES):
            os.makedirs(Configuracion.CARPETA_REPORTES)
    
    @staticmethod
    def obtener_ruta_reporte(nombre: str) -> str:
        """Obtiene la ruta completa para un reporte"""
        return os.path.join(Configuracion.CARPETA_REPORTES, nombre)

# ========== ENUMS Y DATACLASSES ==========
class CategoriaProducto(Enum):
    """Categorías de productos"""
    ENTRADA = "Entrada"
    PLATO_PRINCIPAL = "Plato Principal"
    BEBIDA = "Bebida"
    POSTRE = "Postre"
    ACOMPANAMIENTO = "Acompañamiento"

class EstadoPedido(Enum):
    """Estados posibles de un pedido"""
    PENDIENTE = "Pendiente"
    EN_PREPARACION = "En Preparación"
    LISTO = "Listo"
    ENTREGADO = "Entregado"
    CANCELADO = "Cancelado"

@dataclass
class Producto:
    """Clase para productos del inventario"""
    id: int
    nombre: str
    precio: float
    categoria: CategoriaProducto
    stock: int
    costo: float
    descripcion: str = ""
    
    def __post_init__(self):
        """Validaciones después de la inicialización"""
        if self.precio <= 0:
            raise ValueError("El precio debe ser mayor a 0")
        if self.stock < 0:
            raise ValueError("El stock no puede ser negativo")
    
    @property
    def margen_ganancia(self) -> float:
        """Calcula el margen de ganancia"""
        if self.costo > 0:
            return ((self.precio - self.costo) / self.costo) * 100
        return 0
    
    def to_dict(self) -> dict:
        """Convierte a diccionario para serialización"""
        return {
            'id': self.id,
            'nombre': self.nombre,
            'precio': self.precio,
            'categoria': self.categoria.value,
            'stock': self.stock,
            'costo': self.costo,
            'descripcion': self.descripcion
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Crea un producto desde diccionario"""
        return cls(
            id=data['id'],
            nombre=data['nombre'],
            precio=data['precio'],
            categoria=CategoriaProducto(data['categoria']),
            stock=data['stock'],
            costo=data.get('costo', 0),
            descripcion=data.get('descripcion', "")
        )

@dataclass
class ItemPedido:
    """Ítem individual dentro de un pedido"""
    producto_id: int
    producto_nombre: str
    cantidad: int
    precio_unitario: float
    subtotal: float
    
    @classmethod
    def crear(cls, producto: Producto, cantidad: int):
        """Crea un ítem de pedido"""
        return cls(
            producto_id=producto.id,
            producto_nombre=producto.nombre,
            cantidad=cantidad,
            precio_unitario=producto.precio,
            subtotal=producto.precio * cantidad
        )

@dataclass
class Pedido:
    """Clase para pedidos del restaurante"""
    id: int
    cliente_nombre: str
    cliente_telefono: str = ""
    cliente_email: str = ""
    items: List[ItemPedido] = field(default_factory=list)
    estado: EstadoPedido = EstadoPedido.PENDIENTE
    fecha_hora: datetime = field(default_factory=datetime.now)
    total: float = 0.0
    mesa: int = 0
    notas: str = ""

    def calcular_total(self):
        """Calcula el total del pedido"""
        self.total = sum(item.subtotal for item in self.items)
        return self.total

    def agregar_item(self, producto: Producto, cantidad: int):
        """Agrega un ítem al pedido"""
        item = ItemPedido.crear(producto, cantidad)
        self.items.append(item)
        self.calcular_total()
        return item
    
    def cambiar_estado(self, nuevo_estado: EstadoPedido):
        """Cambia el estado del pedido"""
        self.estado = nuevo_estado
    
    def to_dict(self) -> dict:
        """Convierte a diccionario para serialización"""
        return {
            'id': self.id,
            'cliente_nombre': self.cliente_nombre,
            'cliente_telefono': self.cliente_telefono,
            'cliente_email': self.cliente_email,
            'items': [asdict(item) for item in self.items],
            'estado': self.estado.value,
            'fecha_hora': self.fecha_hora.isoformat(),
            'total': self.total,
            'mesa': self.mesa,
            'notas': self.notas
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Crea un pedido desde diccionario"""
        items = [ItemPedido(**item) for item in data['items']]
        pedido = cls(
            id=data['id'],
            cliente_nombre=data['cliente_nombre'],
            cliente_telefono=data.get('cliente_telefono', ""),
            cliente_email=data.get('cliente_email', ""),
            items=items,
            estado=EstadoPedido(data['estado']),
            fecha_hora=datetime.fromisoformat(data['fecha_hora']),
            total=data['total'],
            mesa=data.get('mesa', 0),
            notas=data.get('notas', "")
        )
        return pedido

@dataclass
class Cliente:
    """Clase para clientes del restaurante"""
    nombre: str
    telefono: str
    email: str = ""
    fecha_registro: date = field(default_factory=date.today)
    total_compras: float = 0.0
    numero_visitas: int = 0

    def registrar_visita(self, monto: float):
        """Registra una nueva visita del cliente"""
        self.numero_visitas += 1
        self.total_compras += monto
    
    @property
    def promedio_compra(self) -> float:
        """Calcula el promedio de compra por visita"""
        if self.numero_visitas > 0:
            return self.total_compras / self.numero_visitas
        return 0
    
    def to_dict(self) -> dict:
        """Convierte a diccionario"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict):
        """Crea desde diccionario"""
        if 'fecha_registro' in data and data['fecha_registro']:
            data['fecha_registro'] = datetime.fromisoformat(data['fecha_registro']).date()
        return cls(**data)

# ========== MÓDULO DE GESTIÓN DE ARCHIVOS ==========
class GestorArchivos:
    """Maneja todas las operaciones de archivos del sistema"""
    
    @staticmethod
    def guardar_json(datos: list, archivo: str):
        """Guarda datos en formato JSON"""
        try:
            with open(archivo, 'w', encoding='utf-8') as f:
                json.dump([d.to_dict() for d in datos], f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error guardando {archivo}: {e}")
            return False
    
    @staticmethod
    def cargar_json(clase, archivo: str) -> list:
        """Carga datos desde formato JSON"""
        try:
            if os.path.exists(archivo):
                with open(archivo, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                return [clase.from_dict(d) for d in datos]
        except Exception as e:
            print(f"Error cargando {archivo}: {e}")
        return []
    
    @staticmethod
    def exportar_csv(datos: list, archivo: str, campos: list):
        """Exporta datos a formato CSV"""
        try:
            with open(archivo, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=campos)
                writer.writeheader()
                for dato in datos:
                    writer.writerow(dato.to_dict())
            return True
        except Exception as e:
            print(f"Error exportando CSV: {e}")
            return False
    
    @staticmethod
    def generar_reporte_texto(contenido: str, archivo: str):
        """Genera un reporte en formato texto"""
        try:
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(contenido)
            return True
        except Exception as e:
            print(f"Error generando reporte: {e}")
            return False
    
    @staticmethod
    def crear_backup(sistema, archivo: str):
        """Crea un backup completo del sistema"""
        try:
            with open(archivo, 'wb') as f:
                pickle.dump(sistema, f)
            return True
        except Exception as e:
            print(f"Error creando backup: {e}")
            return False
    
    @staticmethod
    def restaurar_backup(archivo: str):
        """Restaura un backup del sistema"""
        try:
            if os.path.exists(archivo):
                with open(archivo, 'rb') as f:
                    return pickle.load(f)
        except Exception as e:
            print(f"Error restaurando backup: {e}")
        return None

# ========== MÓDULO DE INVENTARIO ==========
class Inventario:
    """Gestiona el inventario de productos"""
    
    def __init__(self):
        self.productos: Dict[int, Producto] = {}
        self.proximo_id = 1
        self.cargar_inventario()
    
    def cargar_inventario(self):
        """Carga el inventario desde archivo"""
        datos = GestorArchivos.cargar_json(Producto, Configuracion.ARCHIVO_INVENTARIO)
        for producto in datos:
            self.productos[producto.id] = producto
            if producto.id >= self.proximo_id:
                self.proximo_id = producto.id + 1
        
        # Si no hay productos, cargar inventario inicial
        if not self.productos:
            self.cargar_inventario_inicial()
    
    def cargar_inventario_inicial(self):
        """Carga productos iniciales"""
        productos_iniciales = [
            Producto(1, "Ceviche", 28.00, CategoriaProducto.ENTRADA, 50, 12.00, "Pescado marinado en limón"),
            Producto(2, "Lomo Saltado", 32.00, CategoriaProducto.PLATO_PRINCIPAL, 40, 15.00, "Lomo de res salteado con cebolla y tomate"),
            Producto(3, "Ají de Gallina", 26.00, CategoriaProducto.PLATO_PRINCIPAL, 35, 10.00, "Pollo deshilachado en salsa de ají amarillo"),
            Producto(4, "Arroz con Pollo", 22.00, CategoriaProducto.PLATO_PRINCIPAL, 45, 8.00, "Arroz verde con pollo"),
            Producto(5, "Pollo a la Brasa", 38.00, CategoriaProducto.PLATO_PRINCIPAL, 30, 16.00, "Pollo horneado con especias"),
            Producto(6, "Inca Kola 500ml", 6.00, CategoriaProducto.BEBIDA, 100, 2.00, "Gaseosa peruana"),
            Producto(7, "Chicha Morada", 8.00, CategoriaProducto.BEBIDA, 80, 2.50, "Bebida de maíz morado"),
            Producto(8, "Pisco Sour", 18.00, CategoriaProducto.BEBIDA, 60, 5.00, "Cóctel nacional peruano"),
            Producto(9, "Suspiro Limeño", 14.00, CategoriaProducto.POSTRE, 40, 4.00, "Manjar blanco con merengue"),
            Producto(10, "Mazamorra Morada", 12.00, CategoriaProducto.POSTRE, 50, 3.00, "Postre de maíz morado con frutas"),
            Producto(11, "Causa Limeña", 16.00, CategoriaProducto.ENTRADA, 40, 5.00, "Puré de papa con relleno de pollo o atún"),
            Producto(12, "Anticuchos", 20.00, CategoriaProducto.ENTRADA, 35, 7.00, "Brochetas de corazón de res"),
            Producto(13, "Papas a la Huancaína", 15.00, CategoriaProducto.ACOMPANAMIENTO, 60, 4.00, "Papas con salsa de ají"),
            Producto(14, "Arroz Chaufa", 24.00, CategoriaProducto.PLATO_PRINCIPAL, 40, 9.00, "Arroz frito estilo chifa"),
            Producto(15, "Tacu Tacu", 20.00, CategoriaProducto.ACOMPANAMIENTO, 40, 6.00, "Frejoles revueltos con arroz")
        ]
        
        for producto in productos_iniciales:
            self.productos[producto.id] = producto
            if producto.id >= self.proximo_id:
                self.proximo_id = producto.id + 1
        
        self.guardar_inventario()
    
    def guardar_inventario(self):
        """Guarda el inventario en archivo"""
        GestorArchivos.guardar_json(list(self.productos.values()), Configuracion.ARCHIVO_INVENTARIO)
    
    def obtener_producto(self, producto_id: int) -> Optional[Producto]:
        """Obtiene un producto por ID"""
        return self.productos.get(producto_id)
    
    def buscar_producto_por_nombre(self, nombre: str) -> Optional[Producto]:
        """Busca un producto por nombre"""
        nombre = nombre.lower()
        for producto in self.productos.values():
            if producto.nombre.lower() == nombre:
                return producto
        return None
    
    def obtener_productos_por_categoria(self, categoria: CategoriaProducto) -> List[Producto]:
        """Obtiene productos por categoría"""
        return [p for p in self.productos.values() if p.categoria == categoria]
    
    def agregar_producto(self, producto: Producto):
        """Agrega un nuevo producto"""
        if producto.id == 0:
            producto.id = self.proximo_id
            self.proximo_id += 1
        self.productos[producto.id] = producto
        self.guardar_inventario()
    
    def actualizar_producto(self, producto_id: int, **kwargs):
        """Actualiza un producto existente"""
        if producto_id in self.productos:
            producto = self.productos[producto_id]
            for key, value in kwargs.items():
                if hasattr(producto, key):
                    setattr(producto, key, value)
            self.guardar_inventario()
            return True
        return False
    
    def eliminar_producto(self, producto_id: int) -> bool:
        """Elimina un producto"""
        if producto_id in self.productos:
            del self.productos[producto_id]
            self.guardar_inventario()
            return True
        return False
    
    def actualizar_stock(self, producto_id: int, cantidad: int) -> bool:
        """Actualiza el stock de un producto"""
        producto = self.obtener_producto(producto_id)
        if producto:
            nuevo_stock = producto.stock + cantidad
            if nuevo_stock >= 0:
                producto.stock = nuevo_stock
                self.guardar_inventario()
                return True
        return False
    
    def obtener_productos_bajo_stock(self, limite: int = 10) -> List[Producto]:
        """Obtiene productos con stock bajo"""
        return [p for p in self.productos.values() if p.stock < limite]
    
    def obtener_productos_populares(self, pedidos: List[Pedido], top_n: int = 5) -> List[Tuple[Producto, int]]:
        """Obtiene los productos más populares"""
        ventas_por_producto = Counter()
        
        for pedido in pedidos:
            for item in pedido.items:
                ventas_por_producto[item.producto_id] += item.cantidad
        
        resultados = []
        for producto_id, cantidad in ventas_por_producto.most_common(top_n):
            producto = self.obtener_producto(producto_id)
            if producto:
                resultados.append((producto, cantidad))
        
        return resultados
    
    def generar_reporte_inventario(self) -> str:
        """Genera reporte de inventario"""
        reporte = "=" * 60 + "\n"
        reporte += "REPORTE DE INVENTARIO\n"
        reporte += "=" * 60 + "\n"
        reporte += f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        reporte += f"Total productos: {len(self.productos)}\n\n"
        
        # Productos por categoría
        reporte += "PRODUCTOS POR CATEGORÍA:\n"
        reporte += "-" * 40 + "\n"
        
        for categoria in CategoriaProducto:
            productos_cat = self.obtener_productos_por_categoria(categoria)
            if productos_cat:
                reporte += f"\n{categoria.value} ({len(productos_cat)}):\n"
                for producto in productos_cat:
                    reporte += f"  • {producto.nombre:25} Stock: {producto.stock:3d}  Precio: S/. {producto.precio:6.2f}\n"
        
        # Productos con stock bajo
        productos_bajo = self.obtener_productos_bajo_stock()
        if productos_bajo:
            reporte += "\n⚠️  PRODUCTOS CON STOCK BAJO:\n"
            reporte += "-" * 40 + "\n"
            for producto in productos_bajo:
                reporte += f"  • {producto.nombre:25} Stock: {producto.stock:3d} (Mínimo: 10)\n"
        
        # Valor total del inventario
        valor_total = sum(p.precio * p.stock for p in self.productos.values())
        costo_total = sum(p.costo * p.stock for p in self.productos.values())
        ganancia_potencial = valor_total - costo_total
        
        reporte += "\n📊 VALOR DEL INVENTARIO:\n"
        reporte += "-" * 40 + "\n"
        reporte += f"Valor a precio venta:    S/. {valor_total:10.2f}\n"
        reporte += f"Costo total:             S/. {costo_total:10.2f}\n"
        reporte += f"Ganancia potencial:      S/. {ganancia_potencial:10.2f}\n"
        
        return reporte

# ========== MÓDULO DE REPORTES Y GRÁFICOS ==========
class GeneradorReportes:
    """Genera reportes y gráficos del sistema"""
    
    @staticmethod
    def generar_reporte_ventas(pedidos: List[Pedido], periodo: str = "dia") -> str:
        """Genera reporte de ventas"""
        ahora = datetime.now()
        
        # Filtrar pedidos por periodo
        if periodo == "dia":
            fecha_inicio = ahora.replace(hour=0, minute=0, second=0, microsecond=0)
            titulo = "DIARIO"
        elif periodo == "semana":
            fecha_inicio = ahora - timedelta(days=ahora.weekday())
            fecha_inicio = fecha_inicio.replace(hour=0, minute=0, second=0, microsecond=0)
            titulo = "SEMANAL"
        elif periodo == "mes":
            fecha_inicio = ahora.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            titulo = "MENSUAL"
        else:
            fecha_inicio = datetime.min
            titulo = "COMPLETO"
        
        pedidos_filtrados = [
            p for p in pedidos 
            if p.fecha_hora >= fecha_inicio and p.estado != EstadoPedido.CANCELADO
        ]
        
        # Calcular estadísticas
        total_ventas = sum(p.total for p in pedidos_filtrados)
        cantidad_pedidos = len(pedidos_filtrados)
        promedio_venta = total_ventas / cantidad_pedidos if cantidad_pedidos > 0 else 0
        
        # Clientes únicos
        clientes_unicos = set(p.cliente_nombre for p in pedidos_filtrados)
        
        # Productos más vendidos
        ventas_por_producto = Counter()
        for pedido in pedidos_filtrados:
            for item in pedido.items:
                ventas_por_producto[item.producto_nombre] += item.cantidad
        
        productos_top = ventas_por_producto.most_common(5)
        
        # Generar reporte
        reporte = "=" * 60 + "\n"
        reporte += f"REPORTE DE VENTAS - {titulo}\n"
        reporte += "=" * 60 + "\n"
        reporte += f"Periodo: {fecha_inicio.strftime('%d/%m/%Y')} - {ahora.strftime('%d/%m/%Y %H:%M')}\n"
        reporte += f"Generado: {ahora.strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        
        reporte += "📊 ESTADÍSTICAS GENERALES:\n"
        reporte += "-" * 40 + "\n"
        reporte += f"Total ventas:          S/. {total_ventas:10.2f}\n"
        reporte += f"Cantidad de pedidos:   {cantidad_pedidos:10d}\n"
        reporte += f"Promedio por venta:    S/. {promedio_venta:10.2f}\n"
        reporte += f"Clientes únicos:       {len(clientes_unicos):10d}\n\n"
        
        reporte += "🏆 PRODUCTOS MÁS VENDIDOS:\n"
        reporte += "-" * 40 + "\n"
        for producto, cantidad in productos_top:
            reporte += f"  • {producto:25} {cantidad:4d} unidades\n"
        
        reporte += "\n📝 ÚLTIMOS PEDIDOS:\n"
        reporte += "-" * 40 + "\n"
        for pedido in sorted(pedidos_filtrados, key=lambda x: x.fecha_hora, reverse=True)[:10]:
            reporte += f"  • {pedido.fecha_hora.strftime('%H:%M')} - {pedido.cliente_nombre:20} S/. {pedido.total:7.2f}\n"
        
        return reporte
    
    @staticmethod
    def generar_reporte_clientes(clientes: List[Cliente], pedidos: List[Pedido]) -> str:
        """Genera reporte de clientes"""
        reporte = "=" * 60 + "\n"
        reporte += "REPORTE DE CLIENTES\n"
        reporte += "=" * 60 + "\n"
        reporte += f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        reporte += f"Total clientes: {len(clientes)}\n\n"
        
        # Clientes por frecuencia
        clientes_ordenados = sorted(clientes, key=lambda c: c.total_compras, reverse=True)
        
        reporte += "👑 TOP 10 CLIENTES:\n"
        reporte += "-" * 40 + "\n"
        for i, cliente in enumerate(clientes_ordenados[:10], 1):
            reporte += f"{i:2d}. {cliente.nombre:20} Visitas: {cliente.numero_visitas:3d}  Total: S/. {cliente.total_compras:8.2f}\n"
        
        # Estadísticas de clientes
        if clientes:
            total_compras = sum(c.total_compras for c in clientes)
            promedio_compras = total_compras / len(clientes)
            max_compra = max(clientes, key=lambda c: c.total_compras)
            min_compra = min(clientes, key=lambda c: c.total_compras)
            
            reporte += "\n📈 ESTADÍSTICAS DE CLIENTES:\n"
            reporte += "-" * 40 + "\n"
            reporte += f"Total compras clientes: S/. {total_compras:10.2f}\n"
            reporte += f"Promedio por cliente:   S/. {promedio_compras:10.2f}\n"
            reporte += f"Mejor cliente:          {max_compra.nombre} (S/. {max_compra.total_compras:.2f})\n"
            reporte += f"Cliente más nuevo:      {min([c for c in clientes], key=lambda c: c.fecha_registro).nombre}\n"
        
        return reporte
    
    @staticmethod
    def generar_grafico_ventas_por_dia(pedidos: List[Pedido]):
        """Genera gráfico de ventas por día de la semana"""
        # Preparar datos
        dias = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
        ventas_por_dia: Dict[str, float] = {dia: 0.0 for dia in dias}

        for pedido in pedidos:
            if pedido.estado != EstadoPedido.CANCELADO:
                dia_semana = pedido.fecha_hora.weekday()
                ventas_por_dia[dias[dia_semana]] += pedido.total
        
        # Crear gráfico
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(list(ventas_por_dia.keys()), list(ventas_por_dia.values()), color='skyblue')
        
        ax.set_title('Ventas por Día de la Semana', fontsize=16, fontweight='bold')
        ax.set_xlabel('Día de la semana', fontsize=12)
        ax.set_ylabel('Ventas Totales (S/.)', fontsize=12)
        ax.grid(axis='y', alpha=0.3)
        
        # Agregar valores en las barras
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       f'S/. {height:.0f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def generar_grafico_ventas_por_hora(pedidos: List[Pedido]):
        """Genera gráfico de ventas por hora del día"""
        # Preparar datos
        ventas_por_hora: Dict[int, float] = {hora: 0.0 for hora in range(24)}

        for pedido in pedidos:
            if pedido.estado != EstadoPedido.CANCELADO:
                hora = pedido.fecha_hora.hour
                ventas_por_hora[hora] += pedido.total

        # Crear gráfico
        fig, ax = plt.subplots(figsize=(12, 6))
        horas = [f"{h:02d}:00" for h in range(24)]
        valores = [ventas_por_hora[h] for h in range(24)]

        ax.plot(horas, valores, marker='o', linestyle='-', color='green', linewidth=2)
        ax.fill_between(range(24), 0, np.array(valores), alpha=0.3, color='green')
        
        ax.set_title('Ventas por Hora del Día', fontsize=16, fontweight='bold')
        ax.set_xlabel('Hora del día', fontsize=12)
        ax.set_ylabel('Ventas Totales (S/.)', fontsize=12)
        ax.grid(True, alpha=0.3)
        
        # Rotar etiquetas del eje x
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def generar_grafico_productos_populares(inventario: Inventario, pedidos: List[Pedido], top_n: int = 10):
        """Genera gráfico de productos más populares"""
        productos_populares = inventario.obtener_productos_populares(pedidos, top_n)
        
        if not productos_populares:
            print("No hay datos suficientes para generar el gráfico")
            return
        
        nombres = [p.nombre for p, _ in productos_populares]
        cantidades = [c for _, c in productos_populares]
        
        # Crear gráfico
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.barh(nombres, cantidades, color='orange')
        
        ax.set_title(f'Top {top_n} Productos Más Vendidos', fontsize=16, fontweight='bold')
        ax.set_xlabel('Cantidad Vendida', fontsize=12)
        ax.invert_yaxis()  # Mostrar el más vendido arriba
        
        # Agregar valores en las barras
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 0.1, bar.get_y() + bar.get_height()/2.,
                   f'{width:.0f}', ha='left', va='center')
        
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def generar_grafico_estado_pedidos(pedidos: List[Pedido]):
        """Genera gráfico de pastel con estados de pedidos"""
        # Contar pedidos por estado
        contador_estados = Counter(p.estado for p in pedidos)
        
        estados = [e.value for e in contador_estados.keys()]
        cantidades = list(contador_estados.values())
        
        # Crear gráfico de pastel
        fig, ax = plt.subplots(figsize=(8, 8))
        colores = ['#66b3ff', '#99ff99', '#ffcc99', '#ff9999', '#cc99ff']
        resultado = ax.pie(cantidades, labels=estados, autopct='%1.1f%%',
                          startangle=90, colors=colores)
        wedges = resultado[0]
        autotexts = resultado[2] if len(resultado) > 2 else []
        
        ax.set_title('Distribución de Pedidos por Estado', fontsize=16, fontweight='bold')
        
        # Mejorar la legibilidad
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def generar_grafico_tendencia_ventas(pedidos: List[Pedido], dias: int = 30):
        """Genera gráfico de tendencia de ventas"""
        # Preparar datos de los últimos N días
        fecha_limite = datetime.now() - timedelta(days=dias)
        pedidos_recientes = [p for p in pedidos if p.fecha_hora >= fecha_limite and p.estado != EstadoPedido.CANCELADO]
        
        # Agrupar por fecha
        ventas_por_fecha = defaultdict(float)
        for pedido in pedidos_recientes:
            fecha = pedido.fecha_hora.date()
            ventas_por_fecha[fecha] += pedido.total
        
        # Ordenar fechas
        fechas_ordenadas = sorted(ventas_por_fecha.keys())
        valores = [ventas_por_fecha[fecha] for fecha in fechas_ordenadas]
        
        if not fechas_ordenadas:
            print("No hay datos suficientes para generar el gráfico de tendencia")
            return
        
        # Crear gráfico
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(fechas_ordenadas, valores, marker='o', linestyle='-', color='blue', linewidth=2)
        
        ax.set_title(f'Tendencia de Ventas - Últimos {dias} Días', fontsize=16, fontweight='bold')
        ax.set_xlabel('Fecha', fontsize=12)
        ax.set_ylabel('Ventas Totales (S/.)', fontsize=12)
        ax.grid(True, alpha=0.3)
        
        # Formatear eje x
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.show()

# ========== SISTEMA PRINCIPAL ==========
class SistemaRestaurante:
    """Sistema principal de gestión del restaurante"""
    
    def __init__(self):
        Configuracion.inicializar_directorios()
        self.inventario = Inventario()
        self.pedidos: List[Pedido] = []
        self.clientes: Dict[str, Cliente] = {}  # Nombre -> Cliente
        self.proximo_pedido_id = 1
        self.cargar_datos()
    
    def cargar_datos(self):
        """Carga todos los datos del sistema"""
        # Cargar pedidos
        self.pedidos = GestorArchivos.cargar_json(Pedido, Configuracion.ARCHIVO_VENTAS)
        if self.pedidos:
            self.proximo_pedido_id = max(p.id for p in self.pedidos) + 1
        
        # Cargar clientes
        clientes_cargados = GestorArchivos.cargar_json(Cliente, Configuracion.ARCHIVO_CLIENTES)
        for cliente in clientes_cargados:
            self.clientes[cliente.nombre] = cliente
        
        # Actualizar estadísticas de clientes desde pedidos
        self.actualizar_estadisticas_clientes()
    
    def guardar_datos(self):
        """Guarda todos los datos del sistema"""
        # Guardar pedidos
        GestorArchivos.guardar_json(self.pedidos, Configuracion.ARCHIVO_VENTAS)
        
        # Guardar clientes
        GestorArchivos.guardar_json(list(self.clientes.values()), Configuracion.ARCHIVO_CLIENTES)
        
        print("✓ Datos guardados correctamente")
    
    def actualizar_estadisticas_clientes(self):
        """Actualiza las estadísticas de clientes basadas en los pedidos"""
        for pedido in self.pedidos:
            if pedido.estado != EstadoPedido.CANCELADO:
                if pedido.cliente_nombre not in self.clientes:
                    self.clientes[pedido.cliente_nombre] = Cliente(
                        nombre=pedido.cliente_nombre,
                        telefono=pedido.cliente_telefono,
                        email=pedido.cliente_email,
                        fecha_registro=pedido.fecha_hora.date()
                    )
                
                self.clientes[pedido.cliente_nombre].registrar_visita(pedido.total)
    
    def registrar_cliente(self) -> Cliente:
        """Registra un nuevo cliente en el sistema"""
        print("\n" + "="*40)
        print("REGISTRO DE CLIENTE")
        print("="*40)
        
        while True:
            nombre = input("Nombre completo: ").strip().title()
            if nombre and nombre not in self.clientes:
                break
            print("Nombre inválido o ya registrado")
        
        telefono = input("Teléfono: ").strip()
        email = input("Email (opcional): ").strip()
        
        cliente = Cliente(
            nombre=nombre,
            telefono=telefono,
            email=email
        )
        
        self.clientes[nombre] = cliente
        return cliente
    
    def buscar_cliente(self) -> Optional[Cliente]:
        """Busca un cliente existente"""
        print("\n" + "-"*40)
        print("BUSCAR CLIENTE")
        print("-"*40)
        
        nombre = input("Nombre del cliente: ").strip().title()
        return self.clientes.get(nombre)
    
    def seleccionar_productos(self) -> List[Tuple[Producto, int]]:
        """Permite seleccionar productos para un pedido"""
        seleccionados = []
        
        print("\n" + "="*40)
        print("SELECCIÓN DE PRODUCTOS")
        print("="*40)
        
        while True:
            # Mostrar menú por categorías
            for categoria in CategoriaProducto:
                productos = self.inventario.obtener_productos_por_categoria(categoria)
                if productos:
                    print(f"\n【{categoria.value}】")
                    for producto in productos:
                        print(f"  ID: {producto.id:2d} | {producto.nombre:25} | S/. {producto.precio:6.2f} | Stock: {producto.stock:3d}")
            
            print("\n" + "-"*40)
            print("Opciones:")
            print("  [ID] - Agregar producto por ID")
            print("  [N]  - Agregar producto por nombre")
            print("  [F]  - Finalizar selección")
            print("  [C]  - Cancelar pedido")
            
            opcion = input("\nSeleccione una opción: ").strip().upper()
            
            if opcion == 'F':
                if seleccionados:
                    print(f"\n✓ Selección finalizada: {len(seleccionados)} productos")
                break
            
            elif opcion == 'C':
                return []
            
            elif opcion == 'N':
                nombre = input("Nombre del producto: ").strip()
                producto = self.inventario.buscar_producto_por_nombre(nombre)
                if producto:
                    if producto.stock > 0:
                        cantidad = self.obtener_cantidad_producto(producto)
                        if cantidad > 0:
                            seleccionados.append((producto, cantidad))
                            print(f"✓ Agregado: {producto.nombre} x{cantidad}")
                    else:
                        print(f"✗ Producto agotado: {producto.nombre}")
                else:
                    print("✗ Producto no encontrado")
            
            else:
                # Intentar como ID
                try:
                    producto_id = int(opcion)
                    producto = self.inventario.obtener_producto(producto_id)
                    if producto:
                        if producto.stock > 0:
                            cantidad = self.obtener_cantidad_producto(producto)
                            if cantidad > 0:
                                seleccionados.append((producto, cantidad))
                                print(f"✓ Agregado: {producto.nombre} x{cantidad}")
                        else:
                            print(f"✗ Producto agotado: {producto.nombre}")
                    else:
                        print("✗ ID de producto no válido")
                except ValueError:
                    print("✗ Opción no válida")
        
        return seleccionados
    
    def obtener_cantidad_producto(self, producto: Producto) -> int:
        """Obtiene y valida la cantidad de un producto"""
        while True:
            try:
                cantidad = int(input(f"Cantidad de '{producto.nombre}' (máx {producto.stock}): "))
                if 0 < cantidad <= producto.stock:
                    return cantidad
                elif cantidad == 0:
                    return 0
                else:
                    print(f"✗ Cantidad inválida. Stock disponible: {producto.stock}")
            except ValueError:
                print("✗ Ingrese un número válido")
    
    def crear_pedido(self):
        """Crea un nuevo pedido"""
        print("\n" + "="*50)
        print("NUEVO PEDIDO")
        print("="*50)
        
        # Seleccionar o registrar cliente
        print("\n1. Cliente nuevo")
        print("2. Cliente existente")
        print("3. Cliente ocasional (sin registro)")
        
        opcion_cliente = input("\nSeleccione opción (1-3): ").strip()
        
        if opcion_cliente == '1':
            cliente = self.registrar_cliente()
        elif opcion_cliente == '2':
            cliente = self.buscar_cliente()
            if not cliente:
                print("Cliente no encontrado. Registrando nuevo cliente...")
                cliente = self.registrar_cliente()
        else:
            nombre = input("Nombre para el pedido: ").strip().title()
            cliente = Cliente(nombre=nombre, telefono="")
        
        # Obtener información adicional
        mesa = input("Número de mesa (0 para llevar): ").strip()
        notas = input("Notas especiales (opcional): ").strip()
        
        # Seleccionar productos
        productos_seleccionados = self.seleccionar_productos()
        
        if not productos_seleccionados:
            print("✗ Pedido cancelado")
            return
        
        # Crear pedido
        pedido = Pedido(
            id=self.proximo_pedido_id,
            cliente_nombre=cliente.nombre,
            cliente_telefono=cliente.telefono,
            cliente_email=cliente.email,
            mesa=int(mesa) if mesa.isdigit() else 0,
            notas=notas
        )
        
        # Agregar items al pedido
        for producto, cantidad in productos_seleccionados:
            pedido.agregar_item(producto, cantidad)
        
        # Actualizar inventario
        for producto, cantidad in productos_seleccionados:
            self.inventario.actualizar_stock(producto.id, -cantidad)
        
        # Confirmar pedido
        print("\n" + "="*50)
        print("RESUMEN DEL PEDIDO")
        print("="*50)
        print(f"Cliente: {pedido.cliente_nombre}")
        print(f"Mesa: {pedido.mesa if pedido.mesa > 0 else 'Para llevar'}")
        print(f"Fecha: {pedido.fecha_hora.strftime('%d/%m/%Y %H:%M')}")
        print("\nProductos:")
        for item in pedido.items:
            print(f"  • {item.producto_nombre:25} x{item.cantidad:2d} = S/. {item.subtotal:7.2f}")
        print("-" * 40)
        print(f"TOTAL: S/. {pedido.total:7.2f}")
        
        confirmar = input("\n¿Confirmar pedido? (S/N): ").strip().upper()
        if confirmar == 'S':
            self.pedidos.append(pedido)
            self.proximo_pedido_id += 1
            
            # Actualizar cliente
            if cliente.nombre not in self.clientes:
                self.clientes[cliente.nombre] = cliente
            self.clientes[cliente.nombre].registrar_visita(pedido.total)
            
            self.guardar_datos()
            print(f"\n✓ Pedido #{pedido.id} registrado exitosamente")
            self.imprimir_comprobante(pedido)
        else:
            print("✗ Pedido cancelado")
            # Revertir cambios en inventario
            for producto, cantidad in productos_seleccionados:
                self.inventario.actualizar_stock(producto.id, cantidad)
    
    def imprimir_comprobante(self, pedido: Pedido):
        """Imprime un comprobante del pedido"""
        print("\n" + "="*50)
        print("COMPROBANTE DE PEDIDO")
        print("="*50)
        print(f"Pedido #: {pedido.id}")
        print(f"Cliente:  {pedido.cliente_nombre}")
        print(f"Fecha:    {pedido.fecha_hora.strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Mesa:     {pedido.mesa if pedido.mesa > 0 else 'Para llevar'}")
        print(f"Estado:   {pedido.estado.value}")
        print("-"*50)
        print("PRODUCTOS:")
        for item in pedido.items:
            print(f"  {item.producto_nombre:25} x{item.cantidad:2d} S/. {item.subtotal:7.2f}")
        print("-"*50)
        print(f"TOTAL:    S/. {pedido.total:7.2f}")
        print("="*50)
        print("¡Gracias por su preferencia!")
    
    def gestionar_pedidos(self):
        """Gestiona los pedidos existentes"""
        print("\n" + "="*50)
        print("GESTIÓN DE PEDIDOS")
        print("="*50)
        
        # Mostrar pedidos activos
        pedidos_activos = [p for p in self.pedidos if p.estado != EstadoPedido.ENTREGADO and p.estado != EstadoPedido.CANCELADO]
        
        if not pedidos_activos:
            print("No hay pedidos activos")
            return
        
        print("\nPEDIDOS ACTIVOS:")
        for i, pedido in enumerate(pedidos_activos, 1):
            print(f"{i:2d}. #{pedido.id:4d} - {pedido.cliente_nombre:20} - {pedido.estado.value:15} - S/. {pedido.total:7.2f}")
        
        print("\nSeleccione un pedido para cambiar su estado:")
        try:
            seleccion = int(input("Número de pedido (0 para cancelar): "))
            if seleccion == 0:
                return
            
            if 1 <= seleccion <= len(pedidos_activos):
                pedido = pedidos_activos[seleccion - 1]
                
                print(f"\nPedido seleccionado: #{pedido.id} - {pedido.cliente_nombre}")
                print(f"Estado actual: {pedido.estado.value}")
                
                print("\nNuevo estado:")
                estados = list(EstadoPedido)
                for i, estado in enumerate(estados, 1):
                    print(f"{i}. {estado.value}")
                
                nuevo_estado_idx = int(input("\nSeleccione nuevo estado: ")) - 1
                if 0 <= nuevo_estado_idx < len(estados):
                    nuevo_estado = estados[nuevo_estado_idx]
                    pedido.cambiar_estado(nuevo_estado)
                    
                    # Si se cancela, devolver productos al inventario
                    if nuevo_estado == EstadoPedido.CANCELADO:
                        for item in pedido.items:
                            self.inventario.actualizar_stock(item.producto_id, item.cantidad)
                    
                    self.guardar_datos()
                    print(f"✓ Estado del pedido #{pedido.id} actualizado a: {nuevo_estado.value}")
                else:
                    print("✗ Estado no válido")
            else:
                print("✗ Selección no válida")
        except ValueError:
            print("✗ Entrada no válida")
    
    def mostrar_resumen_ventas(self):
        """Muestra un resumen de ventas"""
        print(GeneradorReportes.generar_reporte_ventas(self.pedidos, "completo"))
    
    def gestionar_inventario(self):
        """Gestión del inventario"""
        print("\n" + "="*50)
        print("GESTIÓN DE INVENTARIO")
        print("="*50)
        
        print("\n1. Ver inventario completo")
        print("2. Agregar nuevo producto")
        print("3. Modificar producto")
        print("4. Actualizar stock")
        print("5. Ver productos con stock bajo")
        print("6. Volver al menú principal")
        
        opcion = input("\nSeleccione una opción (1-6): ").strip()
        
        if opcion == '1':
            print(self.inventario.generar_reporte_inventario())
        elif opcion == '2':
            self.agregar_nuevo_producto()
        elif opcion == '3':
            self.modificar_producto()
        elif opcion == '4':
            self.actualizar_stock_producto()
        elif opcion == '5':
            productos_bajo = self.inventario.obtener_productos_bajo_stock()
            if productos_bajo:
                print("\nPRODUCTOS CON STOCK BAJO:")
                for producto in productos_bajo:
                    print(f"  • {producto.nombre:25} Stock actual: {producto.stock}")
            else:
                print("✓ No hay productos con stock bajo")
        elif opcion == '6':
            return
    
    def agregar_nuevo_producto(self):
        """Agrega un nuevo producto al inventario"""
        print("\n" + "-"*40)
        print("AGREGAR NUEVO PRODUCTO")
        print("-"*40)
        
        nombre = input("Nombre del producto: ").strip()
        precio = float(input("Precio de venta: S/. "))
        costo = float(input("Costo del producto: S/. "))
        
        print("\nCategorías disponibles:")
        for i, categoria in enumerate(CategoriaProducto, 1):
            print(f"{i}. {categoria.value}")
        
        categoria_idx = int(input("\nSeleccione categoría (1-5): ")) - 1
        categoria = list(CategoriaProducto)[categoria_idx]
        
        stock = int(input("Stock inicial: "))
        descripcion = input("Descripción (opcional): ").strip()
        
        producto = Producto(
            id=0,  # Se asignará automáticamente
            nombre=nombre,
            precio=precio,
            categoria=categoria,
            stock=stock,
            costo=costo,
            descripcion=descripcion
        )
        
        self.inventario.agregar_producto(producto)
        print(f"✓ Producto '{nombre}' agregado exitosamente")
    
    def modificar_producto(self):
        """Modifica un producto existente"""
        producto_id = int(input("ID del producto a modificar: "))
        producto = self.inventario.obtener_producto(producto_id)
        
        if not producto:
            print("✗ Producto no encontrado")
            return
        
        print(f"\nModificando producto: {producto.nombre}")
        print("Deje en blanco para mantener el valor actual")
        
        nombre = input(f"Nuevo nombre [{producto.nombre}]: ").strip()
        if nombre:
            producto.nombre = nombre
        
        precio = input(f"Nuevo precio [S/. {producto.precio}]: ").strip()
        if precio:
            producto.precio = float(precio)
        
        stock = input(f"Nuevo stock [{producto.stock}]: ").strip()
        if stock:
            producto.stock = int(stock)
        
        self.inventario.guardar_inventario()
        print("✓ Producto actualizado exitosamente")
    
    def actualizar_stock_producto(self):
        """Actualiza el stock de un producto"""
        producto_id = int(input("ID del producto: "))
        cantidad = int(input("Cantidad a agregar/restar (+/-): "))

        if self.inventario.actualizar_stock(producto_id, cantidad):
            producto = self.inventario.obtener_producto(producto_id)
            if producto:
                print(f"✓ Stock de '{producto.nombre}' actualizado a {producto.stock}")
            else:
                print("✓ Stock actualizado correctamente")
        else:
            print("✗ Error al actualizar stock")
    
    def generar_reportes(self):
        """Menú de generación de reportes"""
        print("\n" + "="*50)
        print("GENERACIÓN DE REPORTES")
        print("="*50)
        
        while True:
            print("\n1. Reporte de ventas diario")
            print("2. Reporte de ventas semanal")
            print("3. Reporte de ventas mensual")
            print("4. Reporte de clientes")
            print("5. Reporte de inventario")
            print("6. Exportar datos a CSV")
            print("7. Volver al menú principal")
            
            opcion = input("\nSeleccione una opción (1-7): ").strip()
            
            if opcion == '1':
                reporte = GeneradorReportes.generar_reporte_ventas(self.pedidos, "dia")
                print(reporte)
                self.guardar_reporte(reporte, "ventas_diario.txt")
            elif opcion == '2':
                reporte = GeneradorReportes.generar_reporte_ventas(self.pedidos, "semana")
                print(reporte)
                self.guardar_reporte(reporte, "ventas_semanal.txt")
            elif opcion == '3':
                reporte = GeneradorReportes.generar_reporte_ventas(self.pedidos, "mes")
                print(reporte)
                self.guardar_reporte(reporte, "ventas_mensual.txt")
            elif opcion == '4':
                reporte = GeneradorReportes.generar_reporte_clientes(list(self.clientes.values()), self.pedidos)
                print(reporte)
                self.guardar_reporte(reporte, "reporte_clientes.txt")
            elif opcion == '5':
                reporte = self.inventario.generar_reporte_inventario()
                print(reporte)
                self.guardar_reporte(reporte, "reporte_inventario.txt")
            elif opcion == '6':
                self.exportar_datos_csv()
            elif opcion == '7':
                break
    
    def guardar_reporte(self, contenido: str, nombre_archivo: str):
        """Guarda un reporte en archivo"""
        ruta = Configuracion.obtener_ruta_reporte(nombre_archivo)
        if GestorArchivos.generar_reporte_texto(contenido, ruta):
            print(f"✓ Reporte guardado en: {ruta}")
    
    def exportar_datos_csv(self):
        """Exporta datos a formato CSV"""
        print("\n" + "-"*40)
        print("EXPORTAR DATOS A CSV")
        print("-"*40)
        
        print("1. Exportar pedidos")
        print("2. Exportar inventario")
        print("3. Exportar clientes")
        
        opcion = input("\nSeleccione una opción (1-3): ").strip()
        
        if opcion == '1':
            archivo = Configuracion.obtener_ruta_reporte("pedidos.csv")
            campos = ['id', 'cliente_nombre', 'fecha_hora', 'total', 'estado', 'mesa']
            if GestorArchivos.exportar_csv(self.pedidos, archivo, campos):
                print(f"✓ Pedidos exportados a: {archivo}")
        elif opcion == '2':
            archivo = Configuracion.obtener_ruta_reporte("inventario.csv")
            productos = list(self.inventario.productos.values())
            campos = ['id', 'nombre', 'precio', 'categoria', 'stock', 'costo', 'descripcion']
            if GestorArchivos.exportar_csv(productos, archivo, campos):
                print(f"✓ Inventario exportado a: {archivo}")
        elif opcion == '3':
            archivo = Configuracion.obtener_ruta_reporte("clientes.csv")
            clientes = list(self.clientes.values())
            campos = ['nombre', 'telefono', 'email', 'fecha_registro', 'total_compras', 'numero_visitas']
            if GestorArchivos.exportar_csv(clientes, archivo, campos):
                print(f"✓ Clientes exportados a: {archivo}")
    
    def generar_graficos(self):
        """Menú de generación de gráficos"""
        print("\n" + "="*50)
        print("GENERACIÓN DE GRÁFICOS")
        print("="*50)
        
        while True:
            print("\n1. Ventas por día de la semana")
            print("2. Ventas por hora del día")
            print("3. Productos más populares")
            print("4. Estados de pedidos")
            print("5. Tendencia de ventas (30 días)")
            print("6. Volver al menú principal")
            
            opcion = input("\nSeleccione una opción (1-6): ").strip()
            
            if opcion == '1':
                GeneradorReportes.generar_grafico_ventas_por_dia(self.pedidos)
            elif opcion == '2':
                GeneradorReportes.generar_grafico_ventas_por_hora(self.pedidos)
            elif opcion == '3':
                GeneradorReportes.generar_grafico_productos_populares(self.inventario, self.pedidos)
            elif opcion == '4':
                GeneradorReportes.generar_grafico_estado_pedidos(self.pedidos)
            elif opcion == '5':
                GeneradorReportes.generar_grafico_tendencia_ventas(self.pedidos)
            elif opcion == '6':
                break
    
    def crear_backup(self):
        """Crea un backup del sistema"""
        archivo = Configuracion.ARCHIVO_BACKUP
        if GestorArchivos.crear_backup(self, archivo):
            print(f"✓ Backup creado exitosamente: {archivo}")
        else:
            print("✗ Error al crear backup")
    
    def restaurar_backup(self):
        """Restaura un backup del sistema"""
        archivo = Configuracion.ARCHIVO_BACKUP
        sistema = GestorArchivos.restaurar_backup(archivo)
        if sistema:
            # Copiar datos del sistema restaurado
            self.inventario = sistema.inventario
            self.pedidos = sistema.pedidos
            self.clientes = sistema.clientes
            self.proximo_pedido_id = sistema.proximo_pedido_id
            print("✓ Sistema restaurado exitosamente desde backup")
        else:
            print("✗ No se pudo restaurar el backup")
    
    def mostrar_estadisticas_avanzadas(self):
        """Muestra estadísticas avanzadas del sistema"""
        print("\n" + "="*50)
        print("ESTADÍSTICAS AVANZADAS")
        print("="*50)
        
        pedidos_validos = [p for p in self.pedidos if p.estado != EstadoPedido.CANCELADO]
        
        if not pedidos_validos:
            print("No hay datos suficientes para mostrar estadísticas")
            return
        
        # Estadísticas básicas
        total_ventas = sum(p.total for p in pedidos_validos)
        cantidad_pedidos = len(pedidos_validos)
        promedio_venta = total_ventas / cantidad_pedidos
        
        # Ventas por cliente
        ventas_por_cliente = defaultdict(float)
        for pedido in pedidos_validos:
            ventas_por_cliente[pedido.cliente_nombre] += pedido.total
        
        mejor_cliente = max(ventas_por_cliente.items(), key=lambda x: x[1]) if ventas_por_cliente else ("", 0)
        
        # Productos más vendidos
        ventas_por_producto = Counter()
        for pedido in pedidos_validos:
            for item in pedido.items:
                ventas_por_producto[item.producto_nombre] += item.cantidad
        
        producto_mas_vendido = ventas_por_producto.most_common(1)[0] if ventas_por_producto else ("", 0)
        
        # Horas pico
        ventas_por_hora = Counter(p.fecha_hora.hour for p in pedidos_validos)
        hora_pico = ventas_por_hora.most_common(1)[0] if ventas_por_hora else (0, 0)
        
        print(f"\n📊 ESTADÍSTICAS GENERALES:")
        print(f"   • Total de ventas:         S/. {total_ventas:10.2f}")
        print(f"   • Cantidad de pedidos:     {cantidad_pedidos:10d}")
        print(f"   • Promedio por venta:      S/. {promedio_venta:10.2f}")
        print(f"   • Clientes únicos:         {len(self.clientes):10d}")
        
        print(f"\n👑 MEJORES CLIENTES:")
        print(f"   • Mejor cliente:           {mejor_cliente[0]:20} S/. {mejor_cliente[1]:8.2f}")
        
        print(f"\n🏆 PRODUCTOS:")
        print(f"   • Producto más vendido:    {producto_mas_vendido[0]:20} {producto_mas_vendido[1]:4d} unidades")
        
        print(f"\n🕒 HORARIOS:")
        print(f"   • Hora pico de ventas:     {hora_pico[0]:02d}:00 ({hora_pico[1]} pedidos)")
        
        # Distribución por estado
        estados = Counter(p.estado for p in self.pedidos)
        print(f"\n📋 DISTRIBUCIÓN POR ESTADO:")
        for estado, cantidad in estados.items():
            porcentaje = (cantidad / len(self.pedidos)) * 100 if self.pedidos else 0
            print(f"   • {estado.value:20} {cantidad:4d} ({porcentaje:.1f}%)")
    
    def ejecutar(self):
        """Método principal que ejecuta el sistema"""
        print("\n" + "="*60)
        print("SISTEMA DE GESTIÓN DE RESTAURANTE - FASE 4")
        print("="*60)
        print(f"Iniciado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Pedidos en sistema: {len(self.pedidos)}")
        print(f"Clientes registrados: {len(self.clientes)}")
        print(f"Productos en inventario: {len(self.inventario.productos)}")
        
        while True:
            print("\n" + "="*50)
            print("MENÚ PRINCIPAL")
            print("="*50)
            print("1. Crear nuevo pedido")
            print("2. Gestionar pedidos activos")
            print("3. Ver resumen de ventas")
            print("4. Gestionar inventario")
            print("5. Generar reportes")
            print("6. Generar gráficos")
            print("7. Ver estadísticas avanzadas")
            print("8. Gestionar clientes")
            print("9. Crear backup del sistema")
            print("10. Restaurar backup")
            print("11. Guardar y salir")
            print("="*50)
            
            opcion = input("\nSeleccione una opción (1-11): ").strip()
            
            if opcion == '1':
                self.crear_pedido()
            elif opcion == '2':
                self.gestionar_pedidos()
            elif opcion == '3':
                self.mostrar_resumen_ventas()
            elif opcion == '4':
                self.gestionar_inventario()
            elif opcion == '5':
                self.generar_reportes()
            elif opcion == '6':
                self.generar_graficos()
            elif opcion == '7':
                self.mostrar_estadisticas_avanzadas()
            elif opcion == '8':
                self.gestionar_clientes()
            elif opcion == '9':
                self.crear_backup()
            elif opcion == '10':
                self.restaurar_backup()
            elif opcion == '11':
                self.guardar_datos()
                print("\n¡Gracias por usar el sistema! ¡Hasta luego!")
                break
            else:
                print("✗ Opción no válida. Intente nuevamente.")
    
    def gestionar_clientes(self):
        """Gestión de clientes"""
        print("\n" + "="*50)
        print("GESTIÓN DE CLIENTES")
        print("="*50)
        
        print("\n1. Ver todos los clientes")
        print("2. Buscar cliente")
        print("3. Registrar nuevo cliente")
        print("4. Ver historial de cliente")
        print("5. Volver al menú principal")
        
        opcion = input("\nSeleccione una opción (1-5): ").strip()
        
        if opcion == '1':
            self.mostrar_clientes()
        elif opcion == '2':
            cliente = self.buscar_cliente()
            if cliente:
                self.mostrar_informacion_cliente(cliente)
        elif opcion == '3':
            self.registrar_cliente()
        elif opcion == '4':
            self.ver_historial_cliente()
    
    def mostrar_clientes(self):
        """Muestra todos los clientes"""
        if not self.clientes:
            print("No hay clientes registrados")
            return
        
        print("\n" + "-"*60)
        print("LISTA DE CLIENTES")
        print("-"*60)
        
        clientes_ordenados = sorted(self.clientes.values(), key=lambda c: c.total_compras, reverse=True)
        
        for i, cliente in enumerate(clientes_ordenados, 1):
            print(f"{i:3d}. {cliente.nombre:25} | Visitas: {cliente.numero_visitas:3d} | Total: S/. {cliente.total_compras:8.2f}")
    
    def mostrar_informacion_cliente(self, cliente: Cliente):
        """Muestra información detallada de un cliente"""
        print("\n" + "="*50)
        print(f"INFORMACIÓN DE CLIENTE: {cliente.nombre}")
        print("="*50)
        
        print(f"Teléfono:     {cliente.telefono}")
        print(f"Email:        {cliente.email}")
        print(f"Registrado:   {cliente.fecha_registro.strftime('%d/%m/%Y')}")
        print(f"Total compras: S/. {cliente.total_compras:.2f}")
        print(f"Visitas:      {cliente.numero_visitas}")
        print(f"Promedio/visita: S/. {cliente.promedio_compra:.2f}")
        
        # Pedidos del cliente
        pedidos_cliente = [p for p in self.pedidos if p.cliente_nombre == cliente.nombre and p.estado != EstadoPedido.CANCELADO]
        
        if pedidos_cliente:
            print(f"\nÚLTIMOS PEDIDOS ({len(pedidos_cliente)}):")
            for pedido in sorted(pedidos_cliente, key=lambda p: p.fecha_hora, reverse=True)[:5]:
                print(f"  • {pedido.fecha_hora.strftime('%d/%m/%Y %H:%M')} - S/. {pedido.total:.2f} - {pedido.estado.value}")
    
    def ver_historial_cliente(self):
        """Muestra el historial completo de un cliente"""
        cliente = self.buscar_cliente()
        if not cliente:
            return
        
        pedidos_cliente = [p for p in self.pedidos if p.cliente_nombre == cliente.nombre]
        
        if not pedidos_cliente:
            print(f"\nEl cliente {cliente.nombre} no tiene pedidos registrados")
            return
        
        print("\n" + "="*60)
        print(f"HISTORIAL DE PEDIDOS: {cliente.nombre}")
        print("="*60)
        
        total_gastado = sum(p.total for p in pedidos_cliente if p.estado != EstadoPedido.CANCELADO)
        pedidos_validos = [p for p in pedidos_cliente if p.estado != EstadoPedido.CANCELADO]
        
        print(f"\n📊 RESUMEN:")
        print(f"  • Total gastado:      S/. {total_gastado:.2f}")
        print(f"  • Pedidos realizados: {len(pedidos_validos)}")
        print(f"  • Pedidos cancelados: {len(pedidos_cliente) - len(pedidos_validos)}")
        print(f"  • Fecha primer pedido: {min(p.fecha_hora for p in pedidos_cliente).strftime('%d/%m/%Y')}")
        
        print(f"\n📝 PEDIDOS DETALLADOS:")
        for pedido in sorted(pedidos_cliente, key=lambda p: p.fecha_hora, reverse=True):
            estado = "✓" if pedido.estado != EstadoPedido.CANCELADO else "✗"
            print(f"\n  {estado} Pedido #{pedido.id} - {pedido.fecha_hora.strftime('%d/%m/%Y %H:%M')}")
            print(f"    Estado: {pedido.estado.value}")
            print(f"    Total:  S/. {pedido.total:.2f}")
            if pedido.notas:
                print(f"    Notas:  {pedido.notas}")

# ========== EJECUCIÓN PRINCIPAL ==========
if __name__ == "__main__":
    # Verificar si matplotlib está instalado
    try:
        import matplotlib
        print("✓ matplotlib está disponible para gráficos")
    except ImportError:
        print("⚠️  matplotlib no está instalado. Los gráficos no estarán disponibles.")
        print("   Para instalar: pip install matplotlib")
    
    # Crear e iniciar el sistema
    sistema = SistemaRestaurante()
    sistema.ejecutar()
