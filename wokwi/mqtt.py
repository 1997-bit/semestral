# Wi-Fi, HiveMQ y Adafruit IO
# Sin red la alarma sigue funcionando, solo no se comunica

import network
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

MQTT_BROKER = "broker.hivemq.com"
ID_PLACA = ubinascii.hexlify(machine.unique_id()).decode()
CLIENT_ID = "ds8_frio_" + ID_PLACA

ADAFRUIT_SERVIDOR = "io.adafruit.com"
ADAFRUIT_CLIENT_ID = "ds8_frio_aio_" + ID_PLACA

TEMA_DATOS = b"ds8/frio/datos"
TEMA_EVENTOS = b"ds8/frio/eventos"
TEMA_RESPUESTAS = b"ds8/frio/respuestas"
TEMA_COMANDOS = b"ds8/frio/comandos"

FEEDS = secretos.AIO_USUARIO + "/feeds/"

# MQTTException: servidor rechaza, ej. key mala
# IndexError y AssertionError: umqttsimple cuando el servidor cierra a medias
ERRORES_DE_RED = (OSError, MQTTException, IndexError, AssertionError)

wifi = network.WLAN(network.STA_IF)
cliente_hivemq = None
cliente_adafruit = None
conectado = False
al_recibir_comando = None
segundos_adafruit = 0
segundos_sin_red = 0
hora_sincronizada = False
pendientes = []  # (tema, datos) sin enviar, el mas viejo primero


def iniciar(al_recibir):
    global al_recibir_comando
    al_recibir_comando = al_recibir
    conectar_wifi()
    conectar_red()


def publicar(tema, datos):
    if usar_red(enviar_hivemq, tema, datos):
        return
    if len(pendientes) >= config.MAXIMO_PENDIENTES:
        pendientes.pop(0)
    pendientes.append((tema, datos))


def revisar_mensajes():
    usar_red(revisar_clientes)


def publicar_adafruit_si_toca(datos):
    global segundos_adafruit
    segundos_adafruit = segundos_adafruit + config.SEGUNDOS_ENTRE_LECTURAS
    if segundos_adafruit < config.SEGUNDOS_ENTRE_ENVIOS_ADAFRUIT:
        return
    segundos_adafruit = 0
    usar_red(enviar_adafruit, datos)


def reconectar_si_toca():
    global segundos_sin_red
    if conectado:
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
    global cliente_hivemq, cliente_adafruit, conectado
    if not revisar_wifi():
        return
    if not hora_sincronizada:
        sincronizar_hora()
    cerrar(cliente_hivemq)
    cerrar(cliente_adafruit)
    try:
        cliente_hivemq = conectar(CLIENT_ID, MQTT_BROKER, TEMA_COMANDOS)
        cliente_adafruit = conectar(ADAFRUIT_CLIENT_ID, ADAFRUIT_SERVIDOR, FEEDS + "comandos",
                                    secretos.AIO_USUARIO, secretos.AIO_KEY)
        conectado = True
    except ERRORES_DE_RED as error:
        print("No se pudo conectar:", error)
        return
    enviar_pendientes()


def enviar_pendientes():
    if pendientes:
        print("Enviando", len(pendientes), "pendientes")
    while pendientes:
        tema, datos = pendientes[0]
        if not usar_red(enviar_hivemq, tema, datos):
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


def conectar(id_cliente, servidor, tema, usuario=None, clave=None):
    print("Conectando a", servidor)
    cliente = MQTTClient(id_cliente, servidor, user=usuario, password=clave, keepalive=60)
    cliente.set_callback(al_recibir_comando)
    cliente.connect(timeout=config.SEGUNDOS_ESPERA_SERVIDOR)
    cliente.subscribe(tema)
    print("Conectado a", servidor)
    return cliente


def cerrar(cliente):
    if cliente is None:
        return
    try:
        cliente.sock.close()
    except ERRORES_DE_RED:
        pass


def perder_conexion(error):
    global conectado
    if conectado:
        print("Conexion perdida:", error)
    conectado = False


def usar_red(funcion, *argumentos):
    """True si se pudo usar la red"""
    if not conectado:
        return False
    try:
        funcion(*argumentos)
        return True
    except ERRORES_DE_RED as error:
        perder_conexion(error)
        return False


def enviar_hivemq(tema, datos):
    cliente_hivemq.publish(tema, ujson.dumps(datos))


def revisar_clientes():
    cliente_hivemq.check_msg()
    cliente_adafruit.check_msg()


def enviar_adafruit(datos):
    if datos["temperatura"] is not None:
        cliente_adafruit.publish(FEEDS + "temperatura", str(datos["temperatura"]))
    cliente_adafruit.publish(FEEDS + "luz", str(int(datos["luz"])))  # 0 o 1 para el indicador
    cliente_adafruit.publish(FEEDS + "bateria", str(datos["bateria"]))
    cliente_adafruit.publish(FEEDS + "estado", datos["estado"])
