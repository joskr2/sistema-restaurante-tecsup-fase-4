# Sistema de Gestion de Restaurante - Fase 4

## Descripcion General

Este proyecto es una aplicación de línea de comandos (CLI) desarrollada en Python para la gestión integral de un restaurante. Permite administrar el inventario de productos, procesar pedidos de clientes, registrar ventas y visualizar reportes gráficos de desempeño.

El sistema ha sido refactorizado para utilizar una arquitectura modular, separando la lógica de negocio, la interfaz de usuario y la persistencia de datos. Además, utiliza `uv` como gestor de paquetes para garantizar una instalación rápida y un entorno de ejecución reproducible.

## Estructura del Proyecto

A continuación se detalla la función de los archivos y directorios más importantes del sistema:

```text
sistema-restaurante/
├── data/
│   ├── clientes.json       # Base de datos de clientes
│   ├── inventario.json     # Base de datos de productos y stock
│   └── ventas.json         # Registro histórico de transacciones
├── src/
│   ├── __init__.py         # Indica que el directorio es un paquete Python
│   ├── database.py         # Modulo de persistencia. Maneja la lectura/escritura de archivos JSON
│   ├── main.py             # Punto de entrada de la aplicacion. Coordina el flujo principal
│   ├── services.py         # Logica de negocio (calculos, validaciones y generacion de graficos)
│   ├── ui.py               # Interfaz de usuario (menus interactivos y tablas visuales)
├── pyproject.toml          # Archivo de configuracion del proyecto y dependencias
├── uv.lock                 # Archivo de bloqueo para asegurar versiones exactas de librerias
└── README.md               # Documentacion del proyecto
```

### Detalle de Modulos Fuente (`src/`)

1. **`main.py`**: Es el archivo ejecutable principal. Contiene el bucle principal del programa y decide qué función ejecutar según la selección del usuario en el menú.
2. **`database.py`**: Se encarga de todas las operaciones de entrada y salida de datos. Incluye manejo de errores para evitar que el sistema falle si faltan archivos de datos.
3. **`ui.py`**: Contiene todo el código relacionado con lo que el usuario ve en pantalla. Utiliza la librería `rich` para formatear tablas y `questionary` para los menús de navegación por teclado.
4. **`services.py`**: Contiene la lógica pura. Aquí se actualiza el stock al realizar una venta y se generan los reportes. Incluye una optimización de "carga diferida" (lazy loading) para la librería de gráficos, lo que acelera el inicio de la aplicación.

## Requisitos Previos

Para ejecutar este sistema, necesita tener instalado:

1. **Python 3.10** o superior.
2. **uv**: Un gestor de paquetes y proyectos de Python moderno y extremadamente rápido.

### Instalacion de uv

Si no tiene `uv` instalado, puede hacerlo ejecutando el siguiente comando en su terminal:

**En Windows / macOS / Linux:**

```bash
pip install uv
```

## Instalacion y Configuracion

Siga estos pasos para preparar el entorno de desarrollo:

**1. Clonar o descargar el repositorio**
Asegúrese de tener la carpeta del proyecto en su equipo y abra una terminal en dicha carpeta.

**2. Sincronizar dependencias**
El sistema utiliza `uv` para crear un entorno virtual y descargar las librerías necesarias (`matplotlib`, `rich`, `questionary`) automáticamente. Ejecute:

```bash
uv sync
```

Este comando leerá el archivo `pyproject.toml` e instalará todo lo necesario en una carpeta oculta `.venv`.

## Ejecucion de la Aplicacion

Para iniciar el sistema, utilice el comando `uv run`. Esto asegura que el programa se ejecute utilizando el entorno virtual creado anteriormente, sin afectar su instalación global de Python.

Ejecute el siguiente comando en la terminal:

```bash
uv run src/main.py
```

### Regenerar el entorno

Si necesita regenerar el entorno virtual desde cero:

```bash
cd /Users/josue/Desktop/fase4
rm -rf .venv
uv sync
uv run src/main.py
```

## Guia de Uso

Una vez iniciada la aplicación, puede navegar utilizando las flechas del teclado (arriba/abajo) y la tecla Enter para seleccionar opciones. No es necesario escribir números.

### Opciones del Menu Principal

1. **Ver Inventario**: Muestra una tabla detallada con los productos, precios y stock actual. El sistema resaltará en color amarillo los productos con stock bajo (menos de 10 unidades) y en rojo los agotados.
2. **Nuevo Pedido**: Inicia el flujo de venta.
    * Seleccione productos del listado usando las flechas.
    * Ingrese la cantidad deseada manualmente.
    * El sistema validará si hay stock suficiente.
    * Al finalizar, confirme el pedido para registrar la venta y descontar el stock.
3. **Reportes y Graficos**: Genera una visualización gráfica de los productos más vendidos.
    * Nota: Esta opción abrirá una ventana emergente externa con el gráfico. Debe cerrar dicha ventana para retornar al menú principal.
4. **Salir**: Cierra la aplicación de manera segura.

## Solucion de Problemas Comunes

### Error: "No module named 'rich' (o similar)"

* Causa: Intenta ejecutar el archivo directamente con `python src/main.py` sin tener las librerías instaladas en su Python global.
* Solución: Utilice siempre `uv run src/main.py`.

### Error al construir el proyecto (build failure)

* Causa: El archivo `pyproject.toml` no encuentra el código fuente.
* Solución: Verifique que en `pyproject.toml` exista la sección `[tool.hatch.build.targets.wheel]` indicando `packages = ["src"]`.

### Los gráficos tardan en aparecer

* Es normal que la primera vez que seleccione "Reportes" el sistema tarde 1 o 2 segundos en cargar las librerías gráficas. Las siguientes veces será instantáneo.
