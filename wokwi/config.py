# Ajustes de la alarma

# Grados
TEMP_MIN = 2
TEMP_MAX = 8
TEMP_APAGAR_FRIO = 5  # apaga el relay

# Porcentaje
LUZ_MAX = 55
BATERIA_MIN = 20

# Segundos
SEGUNDOS_ENTRE_LECTURAS = 2  # DHT22 minimo 2
SEGUNDOS_ENTRE_ENVIOS_ADAFRUIT = 10  # Adafruit maximo 30 datos/min
SEGUNDOS_CON_LUZ_PARA_AVISO = 30
SEGUNDOS_SILENCIO = 120
SEGUNDOS_PARA_RECONECTAR = 6
SEGUNDOS_ESPERA_WIFI = 15  # solo al encender
SEGUNDOS_ESPERA_HORA = 5  # NTP, por defecto 1 no alcanza en Wokwi
SEGUNDOS_ESPERA_SERVIDOR = 5  # MQTT, sin limite la Pico se queda esperando
SEGUNDOS_ANTIRREBOTE = 0.25  # boton

# Mensajes guardados sin red
MAXIMO_PENDIENTES = 100  # unos 3 min de lecturas

# Buzzer
BUZZER_TONO = 2000  # Hz
