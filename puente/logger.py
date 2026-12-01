# Escucha HiveMQ y guarda en SQLite

import json
import paho.mqtt.client as mqtt
import database

BROKER = "broker.hivemq.com"
PUERTO = 1883
TEMA_DATOS = "ds8/frio/datos"
TEMA_EVENTOS = "ds8/frio/eventos"
TEMA_RESPUESTAS = "ds8/frio/respuestas"


def al_conectar(cliente, userdata, flags, codigo, properties):
    # Aqui y no al inicio: al reconectar se pierden las suscripciones
    cliente.subscribe(TEMA_DATOS)
    cliente.subscribe(TEMA_EVENTOS)
    cliente.subscribe(TEMA_RESPUESTAS)
    print("Escuchando HiveMQ")


def al_recibir(cliente, userdata, mensaje):
    # Un mensaje malo o un error al guardar no deben detener el logger
    try:
        datos = json.loads(mensaje.payload)
        print(mensaje.topic, datos)
        if mensaje.topic == TEMA_DATOS:
            database.guardar_lectura(datos)
        elif mensaje.topic == TEMA_EVENTOS:
            database.guardar_evento(datos)
        elif mensaje.topic == TEMA_RESPUESTAS:
            database.guardar_comando(datos)
    except Exception as error:
        print("No se guardo", mensaje.topic, mensaje.payload, error)


database.crear_tablas()
cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)  # sin ID fijo, el broker asigna uno unico
cliente.on_connect = al_conectar
cliente.on_message = al_recibir
cliente.connect(BROKER, PUERTO)
cliente.loop_forever()
