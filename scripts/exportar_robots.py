# -*- coding: utf-8 -*-
"""
exportar_robots.py - Exporta los robots de robot.db a robots/<nombre>.json

- Toma solo la ULTIMA version de cada robot (robot.db guarda el historial).
- Borra el valor de TODAS las variables (incluida la clave del correo), para
  que el repositorio publico nunca contenga credenciales ni datos de ejecucion.
- Genera JSON legible, ideal para versionar en GitHub.

Uso (desde la carpeta del proyecto):
    python scripts\\exportar_robots.py                  (lee robot.db)
    python scripts\\exportar_robots.py robot_final.db   (lee otra base)
"""
import base64
import json
import os
import sqlite3
import sys

CARPETA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(CARPETA, sys.argv[1] if len(sys.argv) > 1 else "robot.db")
SALIDA = os.path.join(CARPETA, "robots")


def decodificar(data):
    try:
        return json.loads(base64.b64decode(data))
    except Exception:
        return json.loads(data)


def limpiar_variables(proyecto):
    total = 0
    for var in proyecto.get("vars", []):
        if var.get("data") not in ("", None):
            total += 1
        var["data"] = ""
        if "defaultValue" in var:
            var["defaultValue"] = ""
    return total


CAMPOS_SENSIBLES = ("password", "pass", "clave", "contrasena", "token", "secret")


def buscar_claves_escritas(nodo, nombre_robot, hallazgos):
    """Avisa si algun comando tiene una clave ESCRITA (no una variable {..})."""
    if isinstance(nodo, dict):
        for k, v in nodo.items():
            if isinstance(v, str) and k.lower() in CAMPOS_SENSIBLES and v and not v.strip().startswith("{"):
                hallazgos.append("%s -> campo '%s'" % (nombre_robot, k))
            elif k == "command" and isinstance(v, str) and v.strip().startswith("{"):
                try:
                    buscar_claves_escritas(json.loads(v), nombre_robot, hallazgos)
                except Exception:
                    pass
            else:
                buscar_claves_escritas(v, nombre_robot, hallazgos)
    elif isinstance(nodo, list):
        for item in nodo:
            buscar_claves_escritas(item, nombre_robot, hallazgos)


def main():
    if not os.path.exists(DB):
        sys.exit("No se encontro " + DB)
    os.makedirs(SALIDA, exist_ok=True)
    con = sqlite3.connect(DB)
    filas = con.execute(
        "SELECT id, name, data, description FROM bots "
        "WHERE id IN (SELECT MAX(id) FROM bots GROUP BY name) ORDER BY name").fetchall()
    hallazgos = []
    for _id, nombre, data, descripcion in filas:
        robot = decodificar(data)
        proyecto = robot.get("project", robot)
        limpiadas = limpiar_variables(proyecto)
        buscar_claves_escritas(proyecto.get("commands", []), nombre, hallazgos)
        ruta = os.path.join(SALIDA, nombre + ".json")
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(robot, f, ensure_ascii=False, indent=2)
        print("%-28s exportado (%d variable(s) con valor borrado)" % (nombre, limpiadas))
    print("\n%d robot(s) exportados a %s" % (len(filas), SALIDA))
    if hallazgos:
        print("\n*** ATENCION: posibles claves escritas directamente en comandos ***")
        for h in hallazgos:
            print("   " + h)
        print("Use una variable o el Configuracion.ini y NO haga commit hasta corregirlo.")
        sys.exit(1)


if __name__ == "__main__":
    main()
