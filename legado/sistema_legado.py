# -*- coding: utf-8 -*-
"""
SISLIB - Sistema de Compras de la Libreria (sistema legado FICTICIO)
--------------------------------------------------------------------
Programa de consola que simula un sistema antiguo, para el requisito
"Legacy" de la certificacion Rocketbot BBRE 3.

El robot debe operar este sistema SOLO con:
  - envio de teclas (escribir textos, Enter)
  - portapapeles (Ctrl+A / Ctrl+C para copiar la pantalla)
  - While (repetir hasta que aparezca la pantalla esperada)
Sin reconocimiento de imagenes.

Pantallas:
  1. LOGIN           -> USUARIO / CLAVE
  2. MENU            -> 1 INGRESAR PEDIDO | 2 CONSULTAR PEDIDO | 9 SALIR
  3. INGRESO         -> CODIGO, CANTIDAD, PRECIO UNITARIO, CONFIRMA (S/N)
  4. PEDIDO_GRABADO  -> "PEDIDO NRO 000001 GRABADO CON EXITO"

Los pedidos se graban en pedidos_legado.csv, en la misma carpeta del programa.
Cada pantalla termina con una linea "ESTADO: <PANTALLA>" para que el robot
sepa en que pantalla esta (la lee desde el portapapeles).

Uso:   python sistema_legado.py        (o el .exe generado con generar_exe.bat)
Login: usuario OPERADOR / clave 1234   (ficticios, definidos abajo)
"""
import csv
import datetime
import os
import re
import sys

USUARIO = "OPERADOR"
CLAVE = "1234"
ANCHO = 78

if getattr(sys, "frozen", False):
    CARPETA = os.path.dirname(sys.executable)
else:
    CARPETA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO = os.path.join(CARPETA, "pedidos_legado.csv")


def limpiar():
    os.system("cls" if os.name == "nt" else "clear")


def titulo_ventana():
    if os.name == "nt":
        os.system("title SISLIB")


def encabezado(pantalla):
    ahora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    print("=" * ANCHO)
    print(" SISLIB v2.3 - SISTEMA DE COMPRAS".ljust(ANCHO - len(ahora) - 1) + ahora)
    print(" LIBRERIA FICTICIA S.A.".ljust(ANCHO - 14) + ("PANTALLA " + pantalla).rjust(13))
    print("=" * ANCHO)


def pie(estado, mensaje=""):
    print("-" * ANCHO)
    if mensaje:
        print(" MSJ: " + mensaje)
    print(" ESTADO: " + estado)


def leer(prompt):
    """input() que ignora Ctrl+C (el robot usa Ctrl+C para copiar la pantalla)."""
    while True:
        try:
            return input(prompt).strip()
        except KeyboardInterrupt:
            print()
            continue
        except EOFError:
            sys.exit(0)


def proximo_numero():
    if not os.path.exists(ARCHIVO):
        return 1
    with open(ARCHIVO, newline="", encoding="utf-8") as f:
        filas = list(csv.reader(f, delimiter=";"))
    return len(filas)  # encabezado + n pedidos -> proximo = n + 1


def grabar(pedido):
    nuevo = not os.path.exists(ARCHIVO)
    with open(ARCHIVO, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if nuevo:
            w.writerow(["numero", "fecha_hora", "codigo", "cantidad", "precio_unitario", "total", "usuario"])
        w.writerow(pedido)


def pantalla_login():
    msj = ""
    while True:
        limpiar()
        encabezado("01")
        print()
        print("  ACCESO AL SISTEMA")
        print()
        pie("LOGIN", msj)
        usuario = leer("  USUARIO ==> ").upper()
        clave = leer("  CLAVE   ==> ")
        if usuario == USUARIO and clave == CLAVE:
            return usuario
        msj = "USUARIO O CLAVE INVALIDOS"


def pantalla_menu(msj=""):
    limpiar()
    encabezado("02")
    print()
    print("  MENU PRINCIPAL")
    print()
    print("    1 - INGRESAR PEDIDO DE COMPRA")
    print("    2 - CONSULTAR PEDIDO")
    print("    9 - SALIR")
    print()
    pie("MENU", msj)
    return leer("  OPCION ==> ")


def pedir(campo, validar, error):
    while True:
        valor = leer("  " + campo.ljust(16, ".") + " ==> ")
        if valor.upper() == "X":
            return None
        ok = validar(valor)
        if ok is not None:
            return ok
        print("  *** " + error + " ***")


def val_codigo(v):
    v = v.upper()
    return v if re.fullmatch(r"LIB-\d{4}", v) else None


def val_cantidad(v):
    return int(v) if v.isdigit() and 1 <= int(v) <= 999 else None


def val_precio(v):
    v = v.replace(",", ".")
    try:
        p = round(float(v), 2)
        return p if 0 < p < 10000 else None
    except ValueError:
        return None


def pantalla_ingreso(usuario):
    limpiar()
    encabezado("03")
    print()
    print("  INGRESO DE PEDIDO DE COMPRA           (DIGITE X PARA CANCELAR)")
    print()
    pie("INGRESO")
    codigo = pedir("CODIGO PRODUCTO", val_codigo, "CODIGO INVALIDO - FORMATO LIB-9999")
    if codigo is None:
        return "INGRESO CANCELADO"
    cantidad = pedir("CANTIDAD", val_cantidad, "CANTIDAD INVALIDA - 1 A 999")
    if cantidad is None:
        return "INGRESO CANCELADO"
    precio = pedir("PRECIO UNITARIO", val_precio, "PRECIO INVALIDO - USE 99.99")
    if precio is None:
        return "INGRESO CANCELADO"
    total = round(cantidad * precio, 2)
    print()
    print("  TOTAL DEL PEDIDO... %.2f" % total)
    conf = ""
    while conf not in ("S", "N"):
        conf = leer("  CONFIRMA (S/N) ==> ").upper()
    if conf == "N":
        return "INGRESO CANCELADO"

    numero = proximo_numero()
    ahora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    grabar(["%06d" % numero, ahora, codigo, cantidad, "%.2f" % precio, "%.2f" % total, usuario])

    limpiar()
    encabezado("04")
    print()
    print("  PEDIDO NRO %06d GRABADO CON EXITO" % numero)
    print()
    print("  CODIGO........ " + codigo)
    print("  CANTIDAD...... %d" % cantidad)
    print("  PRECIO UNIT... %.2f" % precio)
    print("  TOTAL......... %.2f" % total)
    print()
    pie("PEDIDO_GRABADO")
    leer("  PRESIONE ENTER PARA CONTINUAR")
    return "PEDIDO %06d GRABADO" % numero


def pantalla_consulta():
    limpiar()
    encabezado("05")
    print()
    print("  CONSULTA DE PEDIDO")
    print()
    pie("CONSULTA")
    num = leer("  NUMERO DE PEDIDO ==> ")
    encontrado = None
    if os.path.exists(ARCHIVO) and num.isdigit():
        with open(ARCHIVO, newline="", encoding="utf-8") as f:
            for fila in csv.DictReader(f, delimiter=";"):
                if int(fila["numero"]) == int(num):
                    encontrado = fila
    print()
    if encontrado:
        for k in ("numero", "fecha_hora", "codigo", "cantidad", "precio_unitario", "total", "usuario"):
            print("  " + k.upper().ljust(16, ".") + " " + encontrado[k])
        print()
        pie("CONSULTA_OK")
    else:
        pie("CONSULTA_VACIA", "PEDIDO NO ENCONTRADO")
    leer("  PRESIONE ENTER PARA CONTINUAR")


def main():
    titulo_ventana()
    usuario = pantalla_login()
    msj = ""
    while True:
        op = pantalla_menu(msj)
        msj = ""
        if op == "1":
            msj = pantalla_ingreso(usuario)
        elif op == "2":
            pantalla_consulta()
        elif op == "9":
            limpiar()
            print("SISLIB FINALIZADO.")
            break
        else:
            msj = "OPCION INVALIDA"


if __name__ == "__main__":
    main()
