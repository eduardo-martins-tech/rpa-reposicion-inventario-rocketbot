# =====================================================================
# Robot: generar_reporte  |  Comando: Execute Python script
# Transforma el resultado del SELECT de la tabla pedidos (de esta
# ejecucion) en filas para el Excel y en el cuerpo HTML del correo.
#
# ENTRADA: pedidos_ejecucion -> SELECT * FROM pedidos WHERE id_ejecucion = '{id_ejecucion}'
#          id_ejecucion
# SALIDA:  filas_reporte     -> lista de listas (encabezado + filas) para escribir en Excel
#          cant_filas        -> numero de filas
#          cuerpo_correo     -> HTML con el resumen
# =====================================================================
import ast
import json

valor = GetVar("pedidos_ejecucion")
try:
    pedidos = json.loads(valor)
except Exception:
    pedidos = ast.literal_eval(valor) if isinstance(valor, str) else valor

columnas = ["codigo", "titulo", "stock_actual", "stock_minimo", "cant_pedido",
            "precio_proveedor", "precio_web", "decision", "protocolo_legado", "estado"]
encabezado = ["Codigo", "Titulo", "Stock actual", "Stock minimo", "Cant. pedida",
              "Precio proveedor (GBP)", "Precio web (GBP)", "Decision", "Protocolo SISLIB", "Estado"]

filas = [encabezado]
for p in pedidos:
    filas.append(["" if p.get(c) is None else p.get(c) for c in columnas])

ingresados = [p for p in pedidos if p.get("estado") == "INGRESADO"]
total = sum(float(p.get("cant_pedido") or 0) * float(p.get("precio_proveedor") or 0) for p in ingresados)
pendientes = [p for p in pedidos if p.get("estado") != "INGRESADO"]

html = ["<p>Ejecucion <b>%s</b> del robot de reposicion de la libreria.</p>" % GetVar("id_ejecucion"),
        "<ul>",
        "<li>Libros bajo el minimo: <b>%d</b></li>" % len(pedidos),
        "<li>Pedidos ingresados en SISLIB: <b>%d</b> (total GBP %.2f)</li>" % (len(ingresados), total),
        "<li>Items que requieren analisis: <b>%d</b></li>" % len(pendientes),
        "</ul>"]
if pendientes:
    html.append("<p>Items no ingresados:</p><ul>")
    for p in pendientes:
        html.append("<li>%s - %s: %s</li>" % (p.get("codigo"), p.get("titulo"), p.get("decision")))
    html.append("</ul>")
html.append("<p>Reporte completo adjunto.</p><p><i>Correo automatico - no responder.</i></p>")

SetVar("filas_reporte", filas)
SetVar("cant_filas", len(filas))
SetVar("cuerpo_correo", "\n".join(html))
