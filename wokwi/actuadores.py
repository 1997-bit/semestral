from machine import Pin, PWM, I2C
from i2c_lcd import I2cLcd
import pines
import config

led_rojo = Pin(pines.PIN_LED_ROJO, Pin.OUT)
led_verde = Pin(pines.PIN_LED_VERDE, Pin.OUT)
led_azul = Pin(pines.PIN_LED_AZUL, Pin.OUT)
relay = Pin(pines.PIN_RELAY, Pin.OUT)

buzzer = PWM(Pin(pines.PIN_BUZZER))
buzzer.freq(config.BUZZER_TONO)

i2c = I2C(0, sda=Pin(pines.LCD_SDA), scl=Pin(pines.LCD_SCL), freq=pines.LCD_FRECUENCIA)
pantalla = I2cLcd(i2c, pines.LCD_DIRECCION, pines.LCD_FILAS, pines.LCD_COLUMNAS)

# LED RGB
def establecer_color(rojo, verde, azul):
    led_rojo.value(rojo)
    led_verde.value(verde)
    led_azul.value(azul)

# Buzzer
def encender_buzzer():
    buzzer.duty_u16(32768)  # 50%


def apagar_buzzer():
    buzzer.duty_u16(0)

# Relay
def encender_frio():
    relay.value(1)


def apagar_frio():
    relay.value(0)

# LCD
def mostrar(linea1, linea2=""):
    pantalla.clear()
    pantalla.putstr(linea1)
    pantalla.move_to(0, 1)
    pantalla.putstr(linea2)


def actualizar_indicadores(estado, silenciado):
    if estado == "NORMAL":
        establecer_color(0, 1, 0)  # verde
    elif estado == "AVISO":
        establecer_color(1, 1, 0)  # amarillo
    elif estado == "ALARMA":
        establecer_color(1, 0, 0)  # rojo

    if estado == "ALARMA" and not silenciado:
        encender_buzzer()
    else:
        apagar_buzzer()


def iniciar():
    establecer_color(0, 0, 1)  # azul, conectando
    apagar_buzzer()
    mostrar("Cadena de Frio", "Iniciando...")
