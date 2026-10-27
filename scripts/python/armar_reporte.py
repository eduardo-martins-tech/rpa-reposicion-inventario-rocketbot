# =====================================================================
# Robot: generar_reporte  |  Comando: Execute Python script
# Transforma los pedidos de esta ejecucion en filas para el Excel,
# en el cuerpo HTML del correo y en la ruta del archivo del reporte.
#
# ENTRADA: pedidos_ejecucion -> SELECT con las columnas en orden fijo (ver lista "columnas")
#          id_ejecucion, ruta_proyecto
# SALIDA:  filas_reporte     -> lista de listas (encabezado + filas) para escribir en Excel
#          cant_filas        -> numero de filas
#          cuerpo_correo     -> HTML con el resumen
#          ruta_reporte      -> salida/reporte_pedidos_<id_ejecucion>.xlsx
# =====================================================================
import ast
import json

columnas = ["codigo", "titulo", "stock_actual", "stock_minimo", "cant_pedido",
            "precio_proveedor", "precio_web", "decision", "protocolo_legado", "estado"]
encabezado = ["Codigo", "Titulo", "Stock actual", "Stock minimo", "Cant. pedida",
              "Precio proveedor (GBP)", "Precio web (GBP)", "Decision", "Protocolo SISLIB", "Estado"]

# El modulo SQLite devuelve cada fila como lista; se convierte a diccionario
valor = GetVar("pedidos_ejecucion")
if isinstance(valor, str):
    try:
        pedidos = json.loads(valor)
    except Exception:
        pedidos = ast.literal_eval(valor) if valor.strip() else []
else:
    pedidos = valor or []
# En el Execute Python de Rocketbot, una comprension de lista no ve las variables
# del script (como "columnas" o "p"); por eso aqui se usan bucles for simples.
lista = []
for p in pedidos:
    if not isinstance(p, dict):
        p = dict(zip(columnas, p))
    lista.append(p)
pedidos = lista

filas = [encabezado]
filas_objetos = []
for p in pedidos:
    fila = []
    for c in columnas:
        v = p.get(c)
        fila.append("" if v is None else v)
    filas.append(fila)
    filas_objetos.append(dict(zip(encabezado, fila)))

ingresados = [p for p in pedidos if p.get("estado") == "INGRESADO"]
ya_ingresados = [p for p in pedidos if p.get("estado") == "YA_INGRESADO"]
analisis = [p for p in pedidos if p.get("estado") == "NO_INGRESADO"]
total = sum(float(p.get("cant_pedido") or 0) * float(p.get("precio_proveedor") or 0) for p in ingresados)

id_ejecucion = GetVar("id_ejecucion")
html = ["<p>Ejecucion <b>%s</b> del robot de reposicion de la libreria.</p>" % id_ejecucion,
        "<ul>",
        "<li>Libros bajo el minimo: <b>%d</b></li>" % len(pedidos),
        "<li>Pedidos ingresados en SISLIB: <b>%d</b> (total GBP %.2f)</li>" % (len(ingresados), total),
        "<li>Pedidos ya ingresados hoy en otra ejecucion: <b>%d</b></li>" % len(ya_ingresados),
        "<li>Items que requieren analisis: <b>%d</b></li>" % len(analisis),
        "</ul>"]
if analisis:
    html.append("<p>Items para analisis:</p><ul>")
    for p in analisis:
        html.append("<li>%s - %s: %s</li>" % (p.get("codigo"), p.get("titulo"), p.get("decision")))
    html.append("</ul>")
html.append("<p>Reporte completo adjunto.</p><p><i>Correo automatico - no responder.</i></p>")

SetVar("filas_reporte", filas)
# Formato del comando "Escribir array de objetos": lista de diccionarios (encabezado -> valor)
SetVar("filas_objetos", filas_objetos)
SetVar("cant_filas", len(filas))
SetVar("cuerpo_correo", "\n".join(html))
SetVar("ruta_reporte", str(GetVar("ruta_proyecto")) + "/salida/reporte_pedidos_" + str(id_ejecucion) + ".xlsx")
