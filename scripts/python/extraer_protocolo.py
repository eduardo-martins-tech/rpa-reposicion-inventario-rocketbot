# =====================================================================
# Robot: ingresar_pedidos_legado  |  Comando: Execute Python script
# Lee el texto de la pantalla de SISLIB copiado al portapapeles
# (Ctrl+A, Ctrl+C) y descubre en que pantalla esta el sistema y cual
# es el numero del pedido grabado.
#
# ENTRADA: pantalla_legado  -> contenido del portapapeles
# SALIDA:  estado_pantalla  -> LOGIN | MENU | INGRESO | PEDIDO_GRABADO | ... | DESCONOCIDA
#          protocolo        -> numero del pedido (ej.: 000007) o "" si no hay
#          mensaje_pantalla -> mensaje de error/aviso mostrado por el sistema, si hay
# =====================================================================
import re

pantalla = GetVar("pantalla_legado") or ""

# Vale la ultima linea "ESTADO:" (la pantalla anterior puede seguir en el buffer)
estado = re.findall(r"ESTADO:\s*([A-Z_]+)", pantalla)
SetVar("estado_pantalla", estado[-1] if estado else "DESCONOCIDA")

protocolo = re.findall(r"PEDIDO NRO (\d{6}) GRABADO", pantalla)
SetVar("protocolo", protocolo[-1] if protocolo else "")

msj = re.findall(r"MSJ:\s*(.+)", pantalla)
error = re.findall(r"\*\*\* (.+?) \*\*\*", pantalla)
SetVar("mensaje_pantalla", (error or msj or [""])[-1].strip())
