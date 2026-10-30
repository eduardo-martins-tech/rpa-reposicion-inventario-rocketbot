# =====================================================================
# Robot: generar_reporte  |  Comando: Execute Python script
# Transforma los pedidos de esta ejecucion en filas para el Excel,
# en el texto del correo y en la ruta del archivo del reporte.
#
# ENTRADA: pedidos_ejecucion -> SELECT con las columnas en orden fijo (ver lista "columnas")
#          id_ejecucion, ruta_proyecto
# SALIDA:  filas_reporte     -> lista de listas (encabezado + filas) para escribir en Excel
#          cant_filas        -> numero de filas
#          cuerpo_correo     -> texto del correo con el resumen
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
        if v is None or str(v) == "None":   # NULL de la base -> celda vacia
            v = ""
        fila.append(v)
    filas.append(fila)
    filas_objetos.append(dict(zip(encabezado, fila)))

ingresados = [p for p in pedidos if p.get("estado") == "INGRESADO"]
ya_ingresados = [p for p in pedidos if p.get("estado") == "YA_INGRESADO"]
analisis = [p for p in pedidos if p.get("estado") == "NO_INGRESADO"]
total = sum(float(p.get("cant_pedido") or 0) * float(p.get("precio_proveedor") or 0) for p in ingresados)

id_ejecucion = GetVar("id_ejecucion")
# Cuerpo del correo en TEXTO SIMPLE: el comando "Enviar email SMTP" no interpreta HTML.
# Los saltos de linea se escriben como "\\n" (barra + n): el comando arma un JSON con el
# texto y, al leerlo, convierte "\\n" en salto de linea. Un salto real romperia ese JSON.
lineas = ["Ejecucion %s del robot de reposicion de la libreria." % id_ejecucion,
          "",
          "- Libros bajo el minimo: %d" % len(pedidos),
          "- Pedidos ingresados en SISLIB: %d (total GBP %.2f)" % (len(ingresados), total),
          "- Pedidos ya ingresados hoy en otra ejecucion: %d" % len(ya_ingresados),
          "- Items que requieren analisis: %d" % len(analisis)]
if analisis:
    lineas.append("")
    lineas.append("Items para analisis:")
    for p in analisis:
        lineas.append("- %s - %s: %s" % (p.get("codigo"), p.get("titulo"), p.get("decision")))
lineas.append("")
lineas.append("Reporte completo adjunto.")
lineas.append("Correo automatico - no responder.")

SetVar("filas_reporte", filas)
# Formato del comando "Escribir array de objetos": lista de diccionarios (encabezado -> valor)
SetVar("filas_objetos", filas_objetos)
SetVar("cant_filas", len(filas))
SetVar("cuerpo_correo", "\\n".join(lineas).replace('"', "'"))
SetVar("ruta_reporte", str(GetVar("ruta_proyecto")) + "/salida/reporte_pedidos_" + str(id_ejecucion) + ".xlsx")
