# Escucha HiveMQ y guarda en MariaDB

import json
import paho.mqtt.client as mqtt
import database

BROKER = "broker.hivemq.com"
PUERTO = 1883
TEMA_DATOS = "ds8/frio/datos"
TEMA_EVENTOS = "ds8/frio/eventos"
TEMA_RESPUESTAS = "ds8/frio/respuestas"


def al_recibir(cliente, userdata, msg):
    datos = json.loads(msg.payload)
    print(msg.topic, datos)
    if msg.topic == TEMA_DATOS:
        database.guardar_lectura(datos)
    elif msg.topic == TEMA_EVENTOS:
        database.guardar_evento(datos)
    elif msg.topic == TEMA_RESPUESTAS:
        database.guardar_comando(datos)


cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, "ds8_frio_logger")
cliente.on_message = al_recibir
cliente.connect(BROKER, PUERTO)
cliente.subscribe(TEMA_DATOS)
cliente.subscribe(TEMA_EVENTOS)
cliente.subscribe(TEMA_RESPUESTAS)
print("Escuchando HiveMQ")
cliente.loop_forever()
