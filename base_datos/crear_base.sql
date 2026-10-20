-- Base de datos del proyecto Libreria (SQLite). El robot inicializacion ejecuta estos CREATE TABLE IF NOT EXISTS.
CREATE TABLE IF NOT EXISTS precios_web (
    titulo         TEXT PRIMARY KEY,
    precio         REAL,
    disponible     TEXT,
    pagina         INTEGER,
    fecha_captura  TEXT
);
CREATE TABLE IF NOT EXISTS pedidos (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    id_ejecucion      TEXT,
    codigo            TEXT,
    titulo            TEXT,
    stock_actual      INTEGER,
    stock_minimo      INTEGER,
    cant_pedido       INTEGER,
    precio_proveedor  REAL,
    precio_web        REAL,
    decision          TEXT,     -- COMPRAR | REVISAR_PRECIO | SIN_PROVEEDOR | SIN_PRECIO_WEB
    protocolo_legado  TEXT,
    estado            TEXT,     -- PENDIENTE | INGRESADO | NO_INGRESADO | ERROR
    fecha_hora        TEXT
);
CREATE TABLE IF NOT EXISTS log_ejecucion (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    id_ejecucion  TEXT,
    fecha_hora    TEXT,
    robot         TEXT,
    estado        TEXT,         -- INICIO | OK | AVISO | ERROR | FIN
    mensaje       TEXT
);
