# Guardar en SQLite

from datetime import datetime
from pathlib import Path
import sqlite3

CARPETA = Path(__file__).parent
ARCHIVO = CARPETA / "frio.db"
SCRIPTS = [CARPETA.parent / "sql" / "schema.sql", CARPETA.parent / "sql" / "consultas.sql"]


def crear_tablas():
    conexion = sqlite3.connect(ARCHIVO)
    for script in SCRIPTS:
        conexion.executescript(script.read_text())
    conexion.close()


def ejecutar(sql, valores):
    conexion = sqlite3.connect(ARCHIVO)
    conexion.execute(sql, valores)
    conexion.commit()
    conexion.close()


def obtener_fecha(datos):
    """Hora de la Pico, o la de ahora si no la sabe"""
    if datos.get("momento") is None:
        fecha = datetime.now()
    else:
        fecha = datetime.fromtimestamp(datos["momento"])
    return fecha.isoformat(sep=" ", timespec="seconds")


def guardar_lectura(datos):
    ejecutar(
        "INSERT INTO lecturas (fecha, temperatura, luz, bateria, estado) VALUES (?, ?, ?, ?, ?)",
        (obtener_fecha(datos), datos["temperatura"], datos["luz"], datos["bateria"], datos["estado"]),
    )


def guardar_evento(datos):
    ejecutar("INSERT INTO eventos (fecha, tipo) VALUES (?, ?)", (obtener_fecha(datos), datos["tipo"]))


def guardar_comando(datos):
    ejecutar(
        "INSERT INTO comandos (fecha, accion, origen, resultado) VALUES (?, ?, ?, ?)",
        (obtener_fecha(datos), datos["accion"], datos["origen"], datos["resultado"]),
    )
