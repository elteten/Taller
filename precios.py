#!/usr/bin/env python
"""
Registro de precios de materiales del taller
"""
from datetime import datetime
import json
import os

# Lista vacía para almacenar los datos
inventario = []

# Nombre del archivo JSON donde se guardan los precios
nombre_archivo = "precios.json"


def cargar_inventario(archivo_path):
    """Carga los datos desde el archivo JSON si existe."""
    global inventario
    if os.path.exists(archivo_path):
        try:
            with open(archivo_path, "r", encoding="utf-8") as archivo:
                inventario = json.load(archivo)
        except (json.JSONDecodeError, Exception):
            inventario = []
    else:
        inventario = []


def guardar_inventario(archivo_path):
    """Guarda el registro de precios actual en el archivo JSON."""
    with open(archivo_path, "w", encoding="utf-8") as archivo:
        json.dump(inventario, archivo, ensure_ascii=False, indent=4)


def ver_inventario():
    """Muestra los materiales en una tabla limpia (una fila por material)."""
    if not inventario:
        print("\n El registro de precios está vacío.\n")
        return

    # Anchos fijos de columna
    w_num = 4
    w_nom = 26
    w_tipo = 20
    w_fecha = 12
    w_precio = 14

    ancho_total = w_num + w_nom + w_tipo + w_fecha + w_precio + 12

    # Encabezado
    print("\n" + "=" * ancho_total)
    print(
        f"| {'N°':^{w_num}} | {'Material':<{w_nom}} | {'Tipo / Categoría':<{w_tipo}} | {'Fecha':^{w_fecha}} | {'Precio':>{w_precio}} |"
    )
    print("=" * ancho_total)

    total_valor = 0.0

    # Cada iteración imprime exactamente 1 fila por material
    for idx, item in enumerate(inventario, 1):
        nombre = str(item.get("nombre", ""))[:w_nom]
        tipo = str(item.get("tipo", ""))[:w_tipo]
        fecha = str(item.get("fecha", ""))[:w_fecha]

        try:
            precio = float(item.get("precio", 0.0))
        except ValueError:
            precio = 0.0

        total_valor += precio

        # Formato de moneda ($ 1.250,50)
        precio_fmt = (
            f"$ {precio:,.2f}".replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

        print(
            f"| {idx:^{w_num}} | {nombre:<{w_nom}} | {tipo:<{w_tipo}} | {fecha:^{w_fecha}} | {precio_fmt:>{w_precio}} |"
        )

    print("-" * ancho_total)

    # Resumen al pie de la tabla
    total_str = (
        f"$ {total_valor:,.2f}".replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )
    resumen_cant = f"Total: {len(inventario)} material(es)"
    ancho_izq = w_num + w_nom + w_tipo + w_fecha + 9

    print(f"| {resumen_cant:<{ancho_izq}} | Suma: {total_str:>{w_precio-6}} |")
    print("=" * ancho_total + "\n")


def agregar_producto():
    """Agrega un nuevo material guardando automáticamente la fecha actual."""
    print("\n--- Agregar nuevo material ---")
    nombre = input("Ingrese el nombre del material: ").strip()
    if not nombre:
        print(" Error: El nombre no puede estar vacío.")
        return

    tipo = input("Ingrese el tipo / categoría: ").strip()

    # Obtiene la fecha actual en formato DD/MM/AAAA
    fecha_actual = datetime.now().strftime("%d/%m/%Y")

    while True:
        precio_input = input("Ingrese el precio: ").strip()
        try:
            precio = float(precio_input.replace(",", "."))
            break
        except ValueError:
            print(
                " Precio inválido. Ingrese un valor numérico (ej. 1500 o 1500.50)."
            )

    producto = {
        "nombre": nombre,
        "tipo": tipo,
        "fecha": fecha_actual,
        "precio": precio,
    }
    inventario.append(producto)
    guardar_inventario(nombre_archivo)
    print(
        f"\n Material '{nombre}' agregado correctamente (Fecha: {fecha_actual})."
    )


def editar_entrada():
    """Permite buscar y modificar un material existente, actualizando la fecha automáticamente."""
    if not inventario:
        print("\n El registro de precios está vacío.")
        return

    nombre = input(
        "\nIngrese el nombre del material que desea editar: "
    ).strip()
    for i, item in enumerate(inventario):
        if item["nombre"].lower() == nombre.lower():
            print(
                f"\nEditando '{item['nombre']}' (deje en blanco si no desea cambiar el valor):"
            )

            nuevo_nombre = (
                input(f"Nuevo nombre [{item['nombre']}]: ").strip()
                or item["nombre"]
            )
            nuevo_tipo = (
                input(f"Nuevo tipo [{item['tipo']}]: ").strip() or item["tipo"]
            )

            nuevo_precio_str = input(
                f"Nuevo precio [{item['precio']}]: "
            ).strip()
            if nuevo_precio_str:
                try:
                    nuevo_precio = float(nuevo_precio_str.replace(",", "."))
                except ValueError:
                    print(
                        " Precio inválido. Se mantendrá el precio original."
                    )
                    nuevo_precio = item["precio"]
            else:
                nuevo_precio = item["precio"]

            # Actualiza automáticamente la fecha al día de la modificación
            fecha_actual = datetime.now().strftime("%d/%m/%Y")

            inventario[i] = {
                "nombre": nuevo_nombre,
                "tipo": nuevo_tipo,
                "fecha": fecha_actual,
                "precio": nuevo_precio,
            }
            guardar_inventario(nombre_archivo)
            print(
                f"\n El material '{nuevo_nombre}' ha sido actualizado exitosamente (Fecha actualizada a: {fecha_actual})."
            )
            return

    print(f"\n No se encontró ningún material con el nombre '{nombre}'.")


def eliminar_producto():
    """Elimina un material del registro previa confirmación."""
    if not inventario:
        print("\n El registro de precios está vacío.")
        return

    nombre = input("\nIngrese el nombre del material a eliminar: ").strip()
    for producto in inventario:
        if producto["nombre"].lower() == nombre.lower():
            confirmacion = (
                input(
                    f"¿Está seguro de eliminar '{producto['nombre']}'? (s/n): "
                )
                .strip()
                .lower()
            )
            if confirmacion in ["s", "si", "sí", "y"]:
                inventario.remove(producto)
                guardar_inventario(nombre_archivo)
                print(
                    f"\n Material '{producto['nombre']}' eliminado correctamente."
                )
            else:
                print("\n Operación cancelada.")
            return

    print(f"\n No se encontró ningún material con el nombre '{nombre}'.")


def mostrar_menu():
    """Despliega las opciones del menú principal."""
    print("=" * 45)
    print("      REGISTRO DE PRECIOS - TALLER          ")
    print("=" * 45)
    print(" 1. Ver precios")
    print(" 2. Agregar material")
    print(" 3. Editar material")
    print(" 4. Eliminar material")
    print(" 5. Salir")
    print("=" * 45)


# Cargar los datos guardados al iniciar
cargar_inventario(nombre_archivo)

# Bucle principal de la interfaz
while True:
    mostrar_menu()
    opcion = input("Seleccione una opción (1-5): ").strip().lower()

    if opcion in ["1", "ver"]:
        ver_inventario()
    elif opcion in ["2", "agregar"]:
        agregar_producto()
    elif opcion in ["3", "editar"]:
        editar_entrada()
    elif opcion in ["4", "eliminar"]:
        eliminar_producto()
    elif opcion in ["5", "salir"]:
        print(
            f"\n¡Registro guardado en '{nombre_archivo}'! Hasta luego.\n"
        )
        break
    else:
        print("\n Opción no válida. Intente nuevamente.\n")
