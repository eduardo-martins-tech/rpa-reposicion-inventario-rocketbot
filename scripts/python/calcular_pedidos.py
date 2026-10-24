# =====================================================================
# Robot: calcular_pedidos  |  Comando: Execute Python script
# Cruza el inventario (Excel) con el catalogo del proveedor (XML) y con
# los precios capturados en la web (SQLite) y decide que comprar.
#
# Variables de ENTRADA (Rocketbot):
#   inventario        -> retorno del comando de lectura de Excel (lista de listas, con o sin encabezado)
#   catalogo          -> retorno del comando XML (diccionario de proveedor.xml)
#   precios_web       -> retorno del SELECT en la tabla precios_web (lista de diccionarios)
#   tolerancia_precio -> leida de Configuracion.ini (ej.: 0.05 = acepta proveedor hasta 5% sobre la web)
#   id_ejecucion      -> creado en el robot inicializacion
# Variables de SALIDA:
#   pedidos           -> lista de diccionarios, uno por libro bajo el minimo
#   sql_pedidos       -> INSERT listo para el comando SQLite "execute" (vacio si no hay pedidos)
#   cant_comprar      -> cuantos pedidos tienen decision COMPRAR
#   resumen_calculo   -> texto corto para el log
# =====================================================================
import ast
import json


def leer_var(nombre):
    """Convierte el texto de la variable de Rocketbot en objeto Python."""
    import ast, json
    valor = GetVar(nombre)
    if not isinstance(valor, str):
        return valor
    for conv in (json.loads, ast.literal_eval):
        try:
            return conv(valor)
        except Exception:
            pass
    return valor


def normalizar(texto):
    return str(texto).strip().lower().replace("\u2019", "'").replace("\u2018", "'")


def numero(v, defecto=0.0):
    try:
        return float(str(v).replace(",", "."))
    except Exception:
        return defecto


# ---------- 1. Inventario del Excel ----------
inventario = leer_var("inventario")
if inventario and str(inventario[0][0]).strip().lower() == "codigo":
    inventario = inventario[1:]  # quita el encabezado

# ---------- 2. Catalogo del XML ----------
catalogo = leer_var("catalogo")
productos = catalogo.get("catalogo", catalogo).get("producto", [])
if isinstance(productos, dict):  # un solo producto viene como dict
    productos = [productos]
proveedor = {}
for p in productos:
    codigo = p.get("@codigo") or p.get("codigo")
    proveedor[str(codigo).strip().upper()] = {
        "precio": numero(p.get("precio")),
        "plazo": int(numero(p.get("plazo_dias"))),
    }

# ---------- 3. Precios de la web (SQLite) ----------
web = {}
for fila in leer_var("precios_web") or []:
    if isinstance(fila, dict):
        titulo, precio = fila["titulo"], fila["precio"]
    else:
        titulo, precio = fila[0], fila[1]
    web[normalizar(titulo)] = numero(precio)
tolerancia = numero(GetVar("tolerancia_precio"), 0.05)

# ---------- 4. Reglas de negocio ----------
pedidos = []
for fila in inventario:
    if not fila or not fila[0]:
        continue
    codigo, titulo, actual, minimo, maximo = fila[:5]
    actual, minimo, maximo = int(numero(actual)), int(numero(minimo)), int(numero(maximo))
    if actual >= minimo:
        continue  # stock suficiente, nada que hacer

    item = {
        "codigo": str(codigo).strip().upper(),
        "titulo": titulo,
        "stock_actual": actual,
        "stock_minimo": minimo,
        "cant_pedido": maximo - actual,
        "precio_proveedor": None,
        "precio_web": web.get(normalizar(titulo)),
        "decision": "",
    }
    prov = proveedor.get(item["codigo"])
    if prov is None:
        item["decision"] = "SIN_PROVEEDOR"
    elif item["precio_web"] is None:
        item["precio_proveedor"] = prov["precio"]
        item["decision"] = "SIN_PRECIO_WEB"
    else:
        item["precio_proveedor"] = prov["precio"]
        limite = round(item["precio_web"] * (1 + tolerancia), 2)
        item["decision"] = "COMPRAR" if prov["precio"] <= limite else "REVISAR_PRECIO"
    pedidos.append(item)

cant_comprar = sum(1 for p in pedidos if p["decision"] == "COMPRAR")


# ---------- 5. Arma el INSERT para el comando SQLite ----------
def sql(v):
    """Valor listo para SQL: NULL, numero o texto con apostrofo escapado (Shakespeare's -> Shakespeare''s)."""
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


id_ejecucion = GetVar("id_ejecucion")
valores = []
for p in pedidos:
    valores.append("(" + ", ".join([
        sql(id_ejecucion), sql(p["codigo"]), sql(p["titulo"]), sql(p["stock_actual"]),
        sql(p["stock_minimo"]), sql(p["cant_pedido"]), sql(p["precio_proveedor"]),
        sql(p["precio_web"]), sql(p["decision"]), "'PENDIENTE'", "datetime('now','localtime')"]) + ")")
sql_pedidos = ("INSERT INTO pedidos (id_ejecucion, codigo, titulo, stock_actual, stock_minimo, "
               "cant_pedido, precio_proveedor, precio_web, decision, estado, fecha_hora) VALUES "
               + ", ".join(valores)) if valores else ""

SetVar("sql_pedidos", sql_pedidos)
SetVar("pedidos", pedidos)
SetVar("cant_comprar", cant_comprar)
SetVar("resumen_calculo", "%d libro(s) bajo el minimo, %d para comprar" % (len(pedidos), cant_comprar))
