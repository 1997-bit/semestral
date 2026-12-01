# Escucha HiveMQ y guarda en MariaDB

import json
import paho.mqtt.client as mqtt
import database


def al_recibir(cliente, userdata, msg):
    datos = json.loads(msg.payload)
    print(msg.topic, datos)
    if msg.topic == "ds8/frio/datos":
        database.guardar_lectura(datos)
    elif msg.topic == "ds8/frio/eventos":
        database.guardar_evento(datos)
    elif msg.topic == "ds8/frio/ack":
        database.guardar_comando(datos)


cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, "ds8_frio_logger")
cliente.on_message = al_recibir
cliente.connect("broker.hivemq.com", 1883)
cliente.subscribe("ds8/frio/datos")
cliente.subscribe("ds8/frio/eventos")
cliente.subscribe("ds8/frio/ack")
print("Escuchando HiveMQ")
cliente.loop_forever()
