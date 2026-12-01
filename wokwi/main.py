# Orientado a eventos. La interrupcion del boton y el temporizador solo marcan,
# el loop hace el trabajo porque MQTT no se puede usar dentro de una interrupcion

from machine import Pin, Timer
from time import sleep_ms
import sensores
import actuadores
import alarma
import mqtt

cliente = None
boton_pendiente = False
lectura_pendiente = False


def al_presionar(pin):
    global boton_pendiente
    boton_pendiente = True


def al_tocar(timer):
    global lectura_pendiente
    lectura_pendiente = True


def procesar_comando(accion, origen):
    resultado = alarma.ejecutar_comando(accion)
    datos = {"accion": accion, "origen": origen, "resultado": resultado}
    print("[CMD]", datos)
    mqtt.publicar(cliente, mqtt.TOPIC_PUB_ACK, datos)


def al_recibir(topic, msg):
    if topic == mqtt.TOPIC_SUB_COMANDOS:
        origen = "mqtt"
    else:
        origen = "adafruit"
    procesar_comando(msg.decode(), origen)


def enviar_datos():
    temperatura = sensores.leer_temperatura()

    evento = alarma.revisar(temperatura)
    if evento:
        print("[EVENTO]", evento)
        mqtt.publicar(cliente, mqtt.TOPIC_PUB_EVENTOS, {"tipo": evento})

    datos = {
        "temperatura": temperatura,
        "puerta": sensores.puerta_abierta(),
        "bateria": sensores.leer_bateria(),
        "estado": alarma.estado,
    }
    print("[DATOS]", datos)
    mqtt.publicar(cliente, mqtt.TOPIC_PUB_DATOS, datos)
    actuadores.mostrar("Temp: " + str(temperatura) + " C", alarma.estado)
    return datos


def main():
    global cliente, boton_pendiente, lectura_pendiente
    actuadores.iniciar()
    mqtt.conectar_wifi()
    cliente = mqtt.conectar_broker(al_recibir)
    cliente_aio = mqtt.conectar_adafruit(al_recibir)
    actuadores.actualizar_indicadores(alarma.estado)  # ya conectado, verde o rojo
    lecturas = 0

    while True:
        cliente.check_msg()
        cliente_aio.check_msg()

        if boton_pendiente:
            boton_pendiente = False
            procesar_comando("silenciar", "boton")

        if lectura_pendiente:
            lectura_pendiente = False
            datos = enviar_datos()
            lecturas = lecturas + 1
            if lecturas == 5:  # Adafruit cada 10 s, limite 30 datos/min
                lecturas = 0
                mqtt.publicar_adafruit(cliente_aio, datos)

        sleep_ms(50)


sensores.boton.irq(trigger=Pin.IRQ_FALLING, handler=al_presionar)
Timer(period=2000, mode=Timer.PERIODIC, callback=al_tocar)  # DHT22 minimo 2 s

# Si se cae la red, reconecta todo
while True:
    try:
        main()
    except OSError as error:
        print("Conexion perdida:", error)
        sleep_ms(5000)
