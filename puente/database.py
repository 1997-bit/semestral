# Guardar en MariaDB

from datetime import datetime
import pymysql

SERVIDOR = "localhost"
USUARIO = "ds8"
CLAVE = "ds8"
BASE_DE_DATOS = "frio"


def conectar():
    return pymysql.connect(host=SERVIDOR, user=USUARIO, password=CLAVE, database=BASE_DE_DATOS, autocommit=True)


def ejecutar(sql, valores):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute(sql, valores)
    conexion.close()


def obtener_fecha(datos):
    """Hora de la Pico, o la de ahora si no la sabe"""
    if datos.get("momento") is None:
        return datetime.now()
    return datetime.fromtimestamp(datos["momento"])


def guardar_lectura(datos):
    ejecutar(
        "INSERT INTO lecturas (fecha, temperatura, luz, bateria, estado) VALUES (%s, %s, %s, %s, %s)",
        (obtener_fecha(datos), datos["temperatura"], datos["luz"], datos["bateria"], datos["estado"]),
    )


def guardar_evento(datos):
    ejecutar("INSERT INTO eventos (fecha, tipo) VALUES (%s, %s)", (obtener_fecha(datos), datos["tipo"]))


def guardar_comando(datos):
    ejecutar(
        "INSERT INTO comandos (fecha, accion, origen, resultado) VALUES (%s, %s, %s, %s)",
        (obtener_fecha(datos), datos["accion"], datos["origen"], datos["resultado"]),
    )
