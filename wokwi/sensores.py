from machine import Pin, ADC
import dht
import pines
import config

sensor_temperatura = dht.DHT22(Pin(pines.DHT_PIN))
sensor_luz = ADC(Pin(pines.LDR_PIN))
potenciometro = ADC(Pin(pines.POT_PIN))
boton = Pin(pines.BOTON_PIN, Pin.IN, Pin.PULL_UP)  # 0 presionado


def leer_temperatura():
    """Grados o None"""
    try:
        sensor_temperatura.measure()
        return sensor_temperatura.temperature()
    except OSError:
        return None


def leer_luz():
    """0 a 100"""
    return 100 - int(sensor_luz.read_u16() * 100 / 65535)  # el modulo baja con mas luz


def hay_luz():
    return leer_luz() > config.LUZ_MAX


def leer_bateria():
    """0 a 100"""
    return int(potenciometro.read_u16() * 100 / 65535)
