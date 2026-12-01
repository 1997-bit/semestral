# Las interrupciones solo marcan, el loop hace el trabajo

from machine import Pin, Timer
from time import sleep, ticks_ms, ticks_diff
import ujson
import sensores
import actuadores
import alarma
import mqtt
import config
import secretos

boton_pendiente = False
toca_leer = False
ultimo_boton = 0
MILISEGUNDOS_ANTIRREBOTE = int(config.SEGUNDOS_ANTIRREBOTE * 1000)  # la interrupcion no puede usar decimales


def al_presionar(pin):
    global boton_pendiente, ultimo_boton
    ahora = ticks_ms()
    if ticks_diff(ahora, ultimo_boton) < MILISEGUNDOS_ANTIRREBOTE:
        return
    ultimo_boton = ahora
    boton_pendiente = True


def al_cumplir_tiempo(timer):
    global toca_leer
    toca_leer = True


def procesar_comando(accion, origen):
    resultado = alarma.ejecutar_comando(accion)
    datos = {"accion": accion, "origen": origen, "resultado": resultado, "momento": mqtt.momento()}
    print("[CMD]", datos)
    mqtt.publicar(mqtt.TEMA_RESPUESTAS, datos)


def leer_comando_hivemq(texto):
    """Accion o None si el token no es valido"""
    try:
        comando = ujson.loads(texto)
        if comando.get("token") != secretos.TOKEN_COMANDOS:
            return None
        return comando.get("accion")
    except (ValueError, AttributeError):  # no es JSON o no es un objeto
        return None


def al_recibir(topic, mensaje):
    try:
        texto = mensaje.decode()
    except UnicodeError:
        return
    if topic != mqtt.TEMA_COMANDOS:
        procesar_comando(texto, "adafruit")
        return
    accion = leer_comando_hivemq(texto)
    if accion is None:
        print("[SEGURIDAD] comando rechazado")
        mqtt.publicar(mqtt.TEMA_EVENTOS, {"tipo": "comando_rechazado", "momento": mqtt.momento()})
        return
    procesar_comando(accion, "mqtt")


def atender_lectura():
    temperatura = sensores.leer_temperatura()
    luz = sensores.hay_luz()
    bateria = sensores.leer_bateria()

    for evento in alarma.revisar(temperatura, luz, bateria):
        print("[EVENTO]", evento)
        mqtt.publicar(mqtt.TEMA_EVENTOS, {"tipo": evento, "momento": mqtt.momento()})

    datos = {
        "temperatura": temperatura,
        "luz": luz,
        "bateria": bateria,
        "estado": alarma.estado,
        "momento": mqtt.momento(),
    }
    print("[DATOS]", datos)
    mqtt.publicar(mqtt.TEMA_DATOS, datos)
    actuadores.mostrar("Temp: " + str(temperatura) + " C", alarma.mensaje())
    return datos


def main():
    global boton_pendiente, toca_leer
    actuadores.iniciar()
    mqtt.iniciar(al_recibir)
    actuadores.actualizar_indicadores(alarma.estado, alarma.silenciado)

    while True:
        mqtt.revisar_mensajes()

        if boton_pendiente:
            boton_pendiente = False
            procesar_comando("silenciar", "boton")

        if toca_leer:
            toca_leer = False
            datos = atender_lectura()
            mqtt.publicar_adafruit_si_toca(datos)
            mqtt.reconectar_si_toca()

        sleep(0.05)


sensores.boton.irq(trigger=Pin.IRQ_FALLING, handler=al_presionar)
milisegundos_entre_lecturas = config.SEGUNDOS_ENTRE_LECTURAS * 1000
Timer(period=milisegundos_entre_lecturas, mode=Timer.PERIODIC, callback=al_cumplir_tiempo)

main()
