# Contrato

## Pines

`wokwi/pines.py`, igual que `diagram.json`. Rangos y tiempos en `wokwi/config.py`.

## Sensores

```python
leer_temperatura()  # grados
leer_luz()  # 0 a 100, LDR
hay_luz()  # True con luz / False oscuro
leer_bateria()  # 0 a 100, potenciómetro
boton  # Pin, interrupcion en main.py
```

## Actuadores

```python
establecer_color(rojo, verde, azul)  # LED RGB
encender_buzzer() / apagar_buzzer()
encender_frio() / apagar_frio()  # relay
mostrar(linea1, linea2="")  # LCD
```

## Estados

| Estado | Condición | Salida |
|---|---|---|
| Iniciando | Conectando | LED azul |
| `NORMAL` | 2 a 8 °C | LED verde |
| `AVISO` | Luz durante 30 s o batería bajo 20% | LED amarillo |
| `ALARMA` | Fuera de rango o luz durante 2 min | LED rojo y buzzer |

Comandos `encender_frio`, `apagar_frio` y `silenciar`. El botón envía `silenciar`. Si a los 2 min sigue en `ALARMA`, vuelve a sonar.

El relay se enciende sobre 8 °C y se apaga al bajar a 5 °C. `encender_frio` y `apagar_frio` mueven el relay; en la siguiente lectura el automático corrige si la temperatura lo pide.

## MQTT

Broker `broker.hivemq.com`

| Tema | Mensaje |
|---|---|
| `ds8/frio/datos` | `{"temperatura":5,"luz":false,"bateria":90,"estado":"NORMAL","momento":1796083200}` |
| `ds8/frio/eventos` | `{"tipo":"temperatura_alta","momento":1796083200}`, `temperatura_baja`, `temperatura_normal`, `exposicion_luz`, `exposicion_luz_larga`, `luz_normal`, `bateria_baja`, `bateria_normal`, `alarma_reactivada` |
| `ds8/frio/comandos` | `encender_frio` |
| `ds8/frio/respuestas` | `{"accion":"encender_frio","origen":"mqtt","resultado":"ok","momento":1796083200}` |

## SQLite

`puente/frio.db`. `logger.py` guarda cada mensaje tal cual en `mensajes` (tema, texto JSON). La base valida el JSON y lo separa en vistas:

| Vista | Columnas |
|---|---|
| `lecturas` | id, temperatura, luz, bateria, estado, fecha |
| `eventos` | id, tipo, fecha |
| `comandos` | id, accion, origen, resultado, fecha |

`momento` es la hora Unix de la Pico (NTP). Si es `null`, la fecha es la hora de llegada (`recibido`).

Sin red, datos, eventos y respuestas se guardan en memoria (máximo 100, se borra el más viejo) y se envían en orden al reconectar. Si la Pico se reinicia sin red, se pierden.

## Adafruit IO

Cuenta en `wokwi/secretos.py`.

| Feed | Dato |
|---|---|
| `temperatura` | grados |
| `luz` | 0 oscuro, 1 con luz |
| `bateria` | 0 a 100 |
| `estado` | NORMAL / AVISO / ALARMA |
| `comandos` | `encender_frio`, `apagar_frio`, `silenciar` |
