# Escucha HiveMQ y guarda cada mensaje en SQLite

from pathlib import Path
import sqlite3
import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PUERTO = 1883
TEMAS = ["ds8/frio/datos", "ds8/frio/eventos", "ds8/frio/respuestas"]
ARCHIVO = Path(__file__).parent / "frio.db"

conexion = sqlite3.connect(ARCHIVO, isolation_level=None)  # guarda al instante, un error no deja la base trabada


def al_conectar(cliente, userdata, flags, codigo, properties):
    # Aqui y no al inicio: al reconectar se pierden las suscripciones
    for tema in TEMAS:
        cliente.subscribe(tema)
    print("Escuchando HiveMQ")


def al_recibir(cliente, userdata, mensaje):
    # Un mensaje malo no debe detener el logger
    try:
        texto = mensaje.payload.decode()
        conexion.execute("INSERT INTO mensajes (tema, texto) VALUES (?, ?)", (mensaje.topic, texto))
        print(mensaje.topic, texto)
    except Exception as error:
        print("No se guardo", mensaje.topic, mensaje.payload, error)


cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)  # sin ID fijo, el broker asigna uno unico
cliente.on_connect = al_conectar
cliente.on_message = al_recibir
cliente.connect(BROKER, PUERTO)
cliente.loop_forever()
