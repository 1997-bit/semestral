# Wi-Fi, HiveMQ y Adafruit IO
# Sin red la alarma sigue funcionando, solo no se comunica
# Cada servidor se conecta por separado: si uno falla, el otro sigue

import network
import socket
import time
import machine
import ubinascii
import ujson
import ntptime
from umqttsimple import MQTTClient, MQTTException
import secretos
import config

SSID = 'Wokwi-GUEST'
PASSWORD = ''

PUERTO_MQTT = 1883
ID_PLACA = ubinascii.hexlify(machine.unique_id()).decode()

TEMA_DATOS = b"ds8/frio/datos"
TEMA_EVENTOS = b"ds8/frio/eventos"
TEMA_RESPUESTAS = b"ds8/frio/respuestas"
TEMA_COMANDOS = b"ds8/frio/comandos"

FEEDS = secretos.AIO_USUARIO + "/feeds/"

# MQTTException: servidor rechaza, ej. key mala
# IndexError y AssertionError: umqttsimple cuando el servidor cierra a medias
ERRORES_DE_RED = (OSError, MQTTException, IndexError, AssertionError)

hivemq = {
    "nombre": "HiveMQ",
    "servidor": "broker.hivemq.com",
    "id": "ds8_frio_" + ID_PLACA,
    "tema": TEMA_COMANDOS,
    "usuario": None,
    "clave": None,
    "cliente": None,
    "conectado": False,
}
adafruit = {
    "nombre": "Adafruit",
    "servidor": "io.adafruit.com",
    "id": "ds8_frio_aio_" + ID_PLACA,
    "tema": FEEDS + "comandos",
    "usuario": secretos.AIO_USUARIO,
    "clave": secretos.AIO_KEY,
    "cliente": None,
    "conectado": False,
}
SERVIDORES = (hivemq, adafruit)

wifi = network.WLAN(network.STA_IF)
al_recibir_comando = None
segundos_adafruit = 0
segundos_sin_red = 0
hora_sincronizada = False
pendientes = []  # (tema, datos) sin enviar a HiveMQ, el mas viejo primero


def iniciar(al_recibir):
    global al_recibir_comando
    al_recibir_comando = al_recibir
    conectar_wifi()
    conectar_red()


def publicar(tema, datos):
    if usar(hivemq, enviar_hivemq, tema, datos):
        return
    if len(pendientes) >= config.MAXIMO_PENDIENTES:
        pendientes.pop(0)
    pendientes.append((tema, datos))


def revisar_mensajes():
    for servidor in SERVIDORES:
        usar(servidor, revisar_cliente)


def publicar_adafruit_si_toca(datos):
    global segundos_adafruit
    segundos_adafruit = segundos_adafruit + config.SEGUNDOS_ENTRE_LECTURAS
    if segundos_adafruit < config.SEGUNDOS_ENTRE_ENVIOS_ADAFRUIT:
        return
    segundos_adafruit = 0
    usar(adafruit, enviar_adafruit, datos)


def reconectar_si_toca():
    global segundos_sin_red
    if hivemq["conectado"] and adafruit["conectado"]:
        return
    segundos_sin_red = segundos_sin_red + config.SEGUNDOS_ENTRE_LECTURAS
    if segundos_sin_red < config.SEGUNDOS_PARA_RECONECTAR:
        return
    segundos_sin_red = 0
    conectar_red()


def conectar_wifi():
    print("Conectando a Wi-Fi...")
    wifi.active(True)
    wifi.connect(SSID, PASSWORD)
    segundos = 0
    while not wifi.isconnected() and segundos < config.SEGUNDOS_ESPERA_WIFI:
        time.sleep(1)
        segundos = segundos + 1

    if wifi.isconnected():
        print("Wi-Fi conectado")
    else:
        print("Wi-Fi no conecto, estado", wifi.status())


def revisar_wifi():
    """True si hay Wi-Fi, si no reintenta sin esperar"""
    if wifi.isconnected():
        return True
    if wifi.status() != network.STAT_CONNECTING:
        print("Sin Wi-Fi, reintentando")
        wifi.connect(SSID, PASSWORD)
    return False


def conectar_red():
    """Conecta solo los servidores caidos"""
    if not revisar_wifi():
        return
    if not hora_sincronizada:
        sincronizar_hora()
    for servidor in SERVIDORES:
        if not servidor["conectado"]:
            conectar(servidor)
    enviar_pendientes()


def enviar_pendientes():
    if pendientes and hivemq["conectado"]:
        print("Enviando", len(pendientes), "pendientes")
    while pendientes:
        tema, datos = pendientes[0]
        if not usar(hivemq, enviar_hivemq, tema, datos):
            return
        pendientes.pop(0)


def sincronizar_hora():
    global hora_sincronizada
    ntptime.timeout = config.SEGUNDOS_ESPERA_HORA
    try:
        ntptime.settime()
        hora_sincronizada = True
        print("Hora sincronizada")
    except OSError as error:
        print("No se pudo sincronizar la hora:", error)


def momento():
    """Segundos Unix o None si no hay hora real"""
    if not hora_sincronizada:
        return None
    return time.time()


def conectar(servidor):
    nombre = servidor["nombre"]
    cerrar(servidor["cliente"])
    servidor["cliente"] = None
    inicio = time.ticks_ms()
    print("[RED]", nombre, "buscando", servidor["servidor"])
    try:
        ip = socket.getaddrinfo(servidor["servidor"], PUERTO_MQTT)[0][-1][0]
    except OSError as error:
        print("[RED]", nombre, "DNS fallo:", error, milisegundos_desde(inicio))
        return
    print("[RED]", nombre, "DNS", ip, milisegundos_desde(inicio))

    cliente = MQTTClient(servidor["id"], ip, port=PUERTO_MQTT, user=servidor["usuario"],
                         password=servidor["clave"], keepalive=60)
    cliente.set_callback(al_recibir_comando)
    try:
        cliente.connect(timeout=config.SEGUNDOS_ESPERA_SERVIDOR)
        print("[RED]", nombre, "MQTT aceptado", milisegundos_desde(inicio))
        cliente.subscribe(servidor["tema"])
    except ERRORES_DE_RED as error:
        print("[RED]", nombre, "no conecto:", repr(error), milisegundos_desde(inicio))
        cerrar(cliente)  # sin esto cada intento fallido deja un socket abierto
        return
    servidor["cliente"] = cliente
    servidor["conectado"] = True
    print("[RED]", nombre, "conectado", milisegundos_desde(inicio))


def milisegundos_desde(inicio):
    return "(" + str(time.ticks_diff(time.ticks_ms(), inicio)) + " ms)"


def cerrar(cliente):
    if cliente is None or cliente.sock is None:
        return
    try:
        cliente.sock.close()
    except ERRORES_DE_RED:
        pass


def usar(servidor, funcion, *argumentos):
    """True si se pudo usar el servidor"""
    if not servidor["conectado"]:
        return False
    try:
        funcion(servidor["cliente"], *argumentos)
        return True
    except ERRORES_DE_RED as error:
        servidor["conectado"] = False
        print("[RED]", servidor["nombre"], "conexion perdida:", repr(error))
        return False


def enviar_hivemq(cliente, tema, datos):
    cliente.publish(tema, ujson.dumps(datos))


def revisar_cliente(cliente):
    cliente.check_msg()


def enviar_adafruit(cliente, datos):
    if datos["temperatura"] is not None:
        cliente.publish(FEEDS + "temperatura", str(datos["temperatura"]))
    cliente.publish(FEEDS + "luz", str(int(datos["luz"])))  # 0 o 1 para el indicador
    cliente.publish(FEEDS + "bateria", str(datos["bateria"]))
    cliente.publish(FEEDS + "estado", datos["estado"])
