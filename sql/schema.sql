-- Python guarda el mensaje tal cual llega, la base lo separa

CREATE TABLE IF NOT EXISTS mensajes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recibido TEXT DEFAULT (datetime('now', 'localtime')),
    tema TEXT,
    texto TEXT CHECK (json_valid(texto))
);

-- fecha: hora de la Pico, o la de llegada si no la sabe

CREATE VIEW IF NOT EXISTS lecturas AS
SELECT
    id,
    coalesce(datetime(json_extract(texto, '$.momento'), 'unixepoch', 'localtime'), recibido) AS fecha,
    json_extract(texto, '$.temperatura') AS temperatura,
    json_extract(texto, '$.luz') AS luz,
    json_extract(texto, '$.bateria') AS bateria,
    json_extract(texto, '$.estado') AS estado
FROM mensajes WHERE tema = 'ds8/frio/datos';

CREATE VIEW IF NOT EXISTS eventos AS
SELECT
    id,
    coalesce(datetime(json_extract(texto, '$.momento'), 'unixepoch', 'localtime'), recibido) AS fecha,
    json_extract(texto, '$.tipo') AS tipo
FROM mensajes WHERE tema = 'ds8/frio/eventos';

CREATE VIEW IF NOT EXISTS comandos AS
SELECT
    id,
    coalesce(datetime(json_extract(texto, '$.momento'), 'unixepoch', 'localtime'), recibido) AS fecha,
    json_extract(texto, '$.accion') AS accion,
    json_extract(texto, '$.origen') AS origen,
    json_extract(texto, '$.resultado') AS resultado
FROM mensajes WHERE tema = 'ds8/frio/respuestas';
