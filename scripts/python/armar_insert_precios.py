# =====================================================================
# Robot: buscar_precios_web  |  Comando: Execute Python script
# Recibe el JSON devuelto por extraer_libros.js y arma UN comando
# INSERT para la tabla precios_web (con apostrofos escapados).
#
# ENTRADA: libros_pagina -> texto JSON del Execute JS
#          pagina        -> numero de la pagina actual (item del For)
# SALIDA:  sql_precios   -> INSERT OR REPLACE listo para el comando SQLite "execute"
#          cant_libros   -> cuantos libros vinieron en la pagina
# =====================================================================
import json

libros = GetVar("libros_pagina")
if isinstance(libros, str):
    libros = json.loads(libros)
pagina = int(str(GetVar("pagina")).strip() or 0)


def txt(v):
    return "'" + str(v).replace("'", "''") + "'"


valores = []
for l in libros:
    valores.append("(%s, %.2f, %s, %d, datetime('now','localtime'))" % (
        txt(l["titulo"]), float(l["precio"]), txt(l["disponible"]), pagina))

SetVar("sql_precios", "INSERT OR REPLACE INTO precios_web (titulo, precio, disponible, pagina, fecha_captura) VALUES "
       + ", ".join(valores) if valores else "")
SetVar("cant_libros", len(libros))
