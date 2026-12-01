# Guardar en MariaDB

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


def guardar_lectura(datos):
    ejecutar(
        "INSERT INTO lecturas (temperatura, luz, bateria, estado) VALUES (%s, %s, %s, %s)",
        (datos["temperatura"], datos["luz"], datos["bateria"], datos["estado"]),
    )


def guardar_evento(datos):
    ejecutar("INSERT INTO eventos (tipo) VALUES (%s)", (datos["tipo"],))


def guardar_comando(datos):
    ejecutar(
        "INSERT INTO comandos (accion, origen, resultado) VALUES (%s, %s, %s)",
        (datos["accion"], datos["origen"], datos["resultado"]),
    )
