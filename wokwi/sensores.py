from machine import Pin, ADC
import dht
import pines
import config

sensor_temperatura = dht.DHT22(Pin(pines.PIN_SENSOR_TEMPERATURA))
sensor_luz = ADC(Pin(pines.PIN_SENSOR_LUZ))
potenciometro = ADC(Pin(pines.PIN_POTENCIOMETRO))
boton = Pin(pines.PIN_BOTON, Pin.IN, Pin.PULL_UP)  # 0 presionado

ADC_MAXIMO = 65535


def leer_temperatura():
    """Grados o None"""
    try:
        sensor_temperatura.measure()
        return sensor_temperatura.temperature()
    except OSError:
        return None


def a_porcentaje(lectura):
    return int(lectura * 100 / ADC_MAXIMO)


def leer_luz():
    """0 a 100"""
    return 100 - a_porcentaje(sensor_luz.read_u16())  # el modulo baja con mas luz


def hay_luz():
    return leer_luz() > config.LUZ_MAX


def leer_bateria():
    """0 a 100"""
    return a_porcentaje(potenciometro.read_u16())
