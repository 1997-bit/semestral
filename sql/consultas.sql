CREATE VIEW IF NOT EXISTS ultimas_lecturas AS
SELECT * FROM lecturas ORDER BY fecha DESC, id DESC LIMIT 50;

CREATE VIEW IF NOT EXISTS ultimos_eventos AS
SELECT * FROM eventos ORDER BY fecha DESC, id DESC LIMIT 50;

CREATE VIEW IF NOT EXISTS ultimos_comandos AS
SELECT * FROM comandos ORDER BY fecha DESC, id DESC LIMIT 50;

CREATE VIEW IF NOT EXISTS lecturas_en_alarma AS
SELECT * FROM lecturas WHERE estado = 'ALARMA';

CREATE VIEW IF NOT EXISTS lecturas_de_hoy AS
SELECT * FROM lecturas WHERE date(fecha) = date('now', 'localtime');
