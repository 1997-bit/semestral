# Las interrupciones solo marcan, el loop hace el trabajo

from machine import Pin, Timer
from time import sleep, ticks_ms, ticks_diff
import sensores
import actuadores
import alarma
import mqtt
import config

boton_pendiente = False
toca_leer = False
ultimo_boton = 0
SEGUNDOS_ENTRE_VUELTAS = 0.05  # atiende comandos rapido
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
    datos = {"accion": accion, "origen": origen, "resultado": resultado, "momento": mqtt.leer_hora()}
    print("[CMD]", datos)
    mqtt.publicar(mqtt.TEMA_RESPUESTAS, datos)


def al_recibir(tema, mensaje):
    try:
        texto = mensaje.decode()
    except UnicodeError:
        return
    if tema == mqtt.TEMA_COMANDOS:
        origen = "mqtt"
    else:
        origen = "adafruit"
    procesar_comando(texto, origen)


def atender_lectura():
    temperatura = sensores.leer_temperatura()
    luz = sensores.hay_luz()
    bateria = sensores.leer_bateria()

    for evento in alarma.revisar(temperatura, luz, bateria):
        print("[EVENTO]", evento)
        mqtt.publicar(mqtt.TEMA_EVENTOS, {"tipo": evento, "momento": mqtt.leer_hora()})

    datos = {
        "temperatura": temperatura,
        "luz": luz,
        "bateria": bateria,
        "estado": alarma.estado,
        "momento": mqtt.leer_hora(),
    }
    print("[DATOS]", datos)
    mqtt.publicar(mqtt.TEMA_DATOS, datos)
    actuadores.mostrar("Temp: " + str(temperatura) + " C", alarma.armar_mensaje())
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

        sleep(SEGUNDOS_ENTRE_VUELTAS)


sensores.boton.irq(trigger=Pin.IRQ_FALLING, handler=al_presionar)
milisegundos_entre_lecturas = config.SEGUNDOS_ENTRE_LECTURAS * 1000
Timer(period=milisegundos_entre_lecturas, mode=Timer.PERIODIC, callback=al_cumplir_tiempo)

main()
