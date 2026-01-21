import sqlite3
import json
from pathlib import Path

# Configuración de rutas
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "sistema.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    # Esto permite acceder a las columnas por nombre (row['nombre']) igual que un diccionario
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_db():
    """Crea las tablas si no existen"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Tabla Productos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    ''')

    # Tabla Ventas
    # Guardamos los items como TEXT (JSON string) para no complicar con múltiples tablas ahora
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            cliente TEXT,
            total REAL NOT NULL,
            items TEXT NOT NULL
        )
    ''')

    # Datos semilla (si la tabla está vacía, agregamos productos de prueba)
    cursor.execute('SELECT count(*) FROM productos')
    if cursor.fetchone()[0] == 0:
        productos_iniciales = [
            ("Ceviche", "Entrada", 28.0, 50),
            ("Lomo Saltado", "Plato Principal", 32.0, 40),
            ("Inca Kola", "Bebida", 6.0, 100),
            ("Pisco Sour", "Bebida", 18.0, 60)
        ]
        cursor.executemany(
            'INSERT INTO productos (nombre, categoria, precio, stock) VALUES (?,?,?,?)', productos_iniciales)
        conn.commit()
        print("✅ Base de datos inicializada con datos de prueba.")

    conn.commit()
    conn.close()

# --- FUNCIONES DE PRODUCTOS ---


def leer_inventario():
    conn = get_db_connection()
    productos = conn.execute('SELECT * FROM productos').fetchall()
    conn.close()
    # Convertimos filas SQL a lista de diccionarios
    return [dict(p) for p in productos]


def actualizar_stock_db(producto_id, cantidad_restar):
    conn = get_db_connection()
    conn.execute('UPDATE productos SET stock = stock - ? WHERE id = ?',
                 (cantidad_restar, producto_id))
    conn.commit()
    conn.close()

# --- FUNCIONES DE VENTAS ---


def guardar_venta_db(venta_dict):
    conn = get_db_connection()
    # Convertimos la lista de items a texto JSON para guardarla en una sola celda
    items_json = json.dumps(venta_dict['items'])

    conn.execute(
        'INSERT INTO ventas (fecha, cliente, total, items) VALUES (?, ?, ?, ?)',
        (venta_dict['fecha'], venta_dict['cliente'],
         venta_dict['total'], items_json)
    )
    conn.commit()
    conn.close()


def leer_ventas():
    conn = get_db_connection()
    filas = conn.execute('SELECT * FROM ventas').fetchall()
    conn.close()

    ventas = []
    for fila in filas:
        v = dict(fila)
        # Convertimos el texto JSON de vuelta a lista de python
        v['items'] = json.loads(fila['items'])
        ventas.append(v)
    return ventas


# Inicializamos la DB al importar este archivo
inicializar_db()
