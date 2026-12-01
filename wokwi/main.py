# Las interrupciones solo marcan, el loop hace el trabajo

from machine import Pin, Timer
from time import sleep
import sensores
import actuadores
import alarma
import mqtt
import config

cliente_hivemq = None
cliente_adafruit = None
conectado = False
boton_pendiente = False
toca_leer = False


def al_presionar(pin):
    global boton_pendiente
    boton_pendiente = True


def al_cumplir_tiempo(timer):
    global toca_leer
    toca_leer = True


def conectar_red():
    global cliente_hivemq, cliente_adafruit, conectado
    if not mqtt.revisar_wifi():
        return
    mqtt.cerrar(cliente_hivemq)
    mqtt.cerrar(cliente_adafruit)
    try:
        cliente_hivemq = mqtt.conectar_broker(al_recibir)
        cliente_adafruit = mqtt.conectar_adafruit(al_recibir)
        conectado = True
    except mqtt.ERRORES_DE_RED as error:
        print("No se pudo conectar:", error)


def perder_conexion(error):
    global conectado
    if conectado:
        print("Conexion perdida:", error)
    conectado = False


# Sin red la alarma sigue funcionando, solo no se comunica
def usar_red(funcion, *argumentos):
    if not conectado:
        return
    try:
        funcion(*argumentos)
    except mqtt.ERRORES_DE_RED as error:
        perder_conexion(error)


def publicar(tema, datos):
    usar_red(mqtt.publicar, cliente_hivemq, tema, datos)


def procesar_comando(accion, origen):
    resultado = alarma.ejecutar_comando(accion)
    datos = {"accion": accion, "origen": origen, "resultado": resultado}
    print("[CMD]", datos)
    publicar(mqtt.TEMA_RESPUESTAS, datos)


def al_recibir(topic, mensaje):
    if topic == mqtt.TEMA_COMANDOS:
        origen = "mqtt"
    else:
        origen = "adafruit"
    procesar_comando(mensaje.decode(), origen)


def enviar_datos():
    temperatura = sensores.leer_temperatura()
    luz = sensores.hay_luz()
    bateria = sensores.leer_bateria()

    for evento in alarma.revisar(temperatura, luz, bateria):
        print("[EVENTO]", evento)
        publicar(mqtt.TEMA_EVENTOS, {"tipo": evento})

    datos = {
        "temperatura": temperatura,
        "luz": luz,
        "bateria": bateria,
        "estado": alarma.estado,
    }
    print("[DATOS]", datos)
    publicar(mqtt.TEMA_DATOS, datos)
    actuadores.mostrar("Temp: " + str(temperatura) + " C", alarma.mensaje())
    return datos


def main():
    global boton_pendiente, toca_leer
    actuadores.iniciar()
    mqtt.conectar_wifi()
    conectar_red()
    actuadores.actualizar_indicadores(alarma.estado, alarma.silenciado)
    segundos_adafruit = 0
    segundos_sin_red = 0

    while True:
        usar_red(mqtt.revisar_mensajes, cliente_hivemq, cliente_adafruit)

        if boton_pendiente:
            boton_pendiente = False
            procesar_comando("silenciar", "boton")

        if toca_leer:
            toca_leer = False
            datos = enviar_datos()

            segundos_adafruit = segundos_adafruit + config.SEGUNDOS_ENTRE_LECTURAS
            if segundos_adafruit >= config.SEGUNDOS_ENTRE_ENVIOS_ADAFRUIT:
                segundos_adafruit = 0
                usar_red(mqtt.publicar_adafruit, cliente_adafruit, datos)

            if not conectado:
                segundos_sin_red = segundos_sin_red + config.SEGUNDOS_ENTRE_LECTURAS
                if segundos_sin_red >= config.SEGUNDOS_PARA_RECONECTAR:
                    segundos_sin_red = 0
                    conectar_red()

        sleep(0.05)


sensores.boton.irq(trigger=Pin.IRQ_FALLING, handler=al_presionar)
Timer(period=config.SEGUNDOS_ENTRE_LECTURAS * 1000, mode=Timer.PERIODIC, callback=al_cumplir_tiempo)  # en ms

main()
