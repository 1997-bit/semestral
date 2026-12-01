# Wi-Fi, HiveMQ y Adafruit IO

import network
import time
import ujson
from umqttsimple import MQTTClient, MQTTException
import secretos
import config

SSID = 'Wokwi-GUEST'
PASSWORD = ''

MQTT_BROKER = "broker.hivemq.com"
CLIENT_ID = "ds8_frio_pico1"

TEMA_DATOS = b"ds8/frio/datos"
TEMA_EVENTOS = b"ds8/frio/eventos"
TEMA_RESPUESTAS = b"ds8/frio/respuestas"
TEMA_COMANDOS = b"ds8/frio/comandos"

FEEDS = secretos.AIO_USUARIO + "/feeds/"

ERRORES_DE_RED = (OSError, MQTTException)  # MQTTException: servidor rechaza, ej. key mala

wifi = network.WLAN(network.STA_IF)


def conectar_wifi():
    print("Conectando a Wi-Fi...")
    wifi.active(True)
    wifi.connect(SSID, PASSWORD)
    for _ in range(config.SEGUNDOS_ESPERA_WIFI * 2):
        if wifi.isconnected():
            print("Wi-Fi conectado")
            return
        time.sleep(0.5)
    print("Wi-Fi no conecto, estado", wifi.status())


def revisar_wifi():
    """True si hay Wi-Fi, si no reintenta sin esperar"""
    if wifi.isconnected():
        return True
    if wifi.status() != network.STAT_CONNECTING:
        print("Sin Wi-Fi, reintentando")
        wifi.connect(SSID, PASSWORD)
    return False


def conectar(id_cliente, servidor, tema, al_recibir, usuario=None, clave=None):
    print("Conectando a", servidor)
    cliente = MQTTClient(id_cliente, servidor, user=usuario, password=clave, keepalive=60)
    cliente.set_callback(al_recibir)
    cliente.connect()
    cliente.subscribe(tema)
    print("Conectado a", servidor)
    return cliente


def conectar_broker(al_recibir):
    return conectar(CLIENT_ID, MQTT_BROKER, TEMA_COMANDOS, al_recibir)


def conectar_adafruit(al_recibir):
    return conectar("ds8_frio_aio", "io.adafruit.com", FEEDS + "comandos", al_recibir,
                    secretos.AIO_USUARIO, secretos.AIO_KEY)


def cerrar(cliente):
    if cliente is None:
        return
    try:
        cliente.sock.close()
    except ERRORES_DE_RED:
        pass


def publicar(cliente, topic, datos):
    cliente.publish(topic, ujson.dumps(datos))


def revisar_mensajes(cliente_hivemq, cliente_adafruit):
    cliente_hivemq.check_msg()
    cliente_adafruit.check_msg()


def publicar_adafruit(cliente, datos):
    if datos["temperatura"] is not None:
        cliente.publish(FEEDS + "temperatura", str(datos["temperatura"]))
    cliente.publish(FEEDS + "luz", str(int(datos["luz"])))  # 0 o 1 para el indicador
    cliente.publish(FEEDS + "bateria", str(datos["bateria"]))
    cliente.publish(FEEDS + "estado", datos["estado"])
