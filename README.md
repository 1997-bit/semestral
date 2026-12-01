# Cadena de Frío Farmacéutica

Proyecto Final, Desarrollo de Software VIII.

Arles, Gloria, Luis, Juan, Alex.

Monitoreo de nevera de vacunas entre 2 y 8 °C.

![Circuito](documentos/capturas/wokwi.png)

| | |
|---|---|
| Placa | Raspberry Pi Pico W en Wokwi |
| Sensores | DHT22, LDR, potenciómetro, botón |
| Actuadores | LED RGB, buzzer, relay, LCD |
| MQTT | HiveMQ |
| Base de datos | SQLite |
| Nube | Adafruit IO |

## Pines

| Componente | Pin | Uso |
|---|---|---|
| DHT22 | GP9 | Temperatura |
| LDR | GP27 | Luz (vacunas fotosensibles) |
| Potenciómetro | GP26 | Batería |
| Botón | GP15 | Silenciar |
| LED RGB | GP18, GP17, GP16 | Estado |
| Buzzer | GP21 | Alarma |
| Relay | GP28 | Compresor |
| LCD I2C | GP0, GP1 | Pantalla |

## Flujo

1. Lectura cada 2 s, publica en `ds8/frio/datos`.
2. Fuera de rango pasa a `ALARMA` y publica en `ds8/frio/eventos`. Sobre 8 °C enciende el relay y lo apaga al bajar a 5 °C. Los comandos `encender_frio` y `apagar_frio` mueven el relay y el automático corrige en la siguiente lectura si hace falta.
3. Luz durante 30 s o batería bajo 20% pasa a `AVISO` (LED amarillo). Luz durante 2 min pasa a `ALARMA`.
4. Adafruit IO cada 10 s.
5. Comandos por `ds8/frio/comandos` o Adafruit IO, respuesta en `ds8/frio/respuestas`.
6. `puente/` guarda todo en SQLite (`puente/frio.db`).

## Estructura

| Carpeta | Contenido |
|---|---|
| `wokwi/` | Pico W y diagram.json |
| `puente/` | MQTT a SQLite |
| `sql/` | Tablas y consultas |
| `documentos/` | Enunciado, contrato, tareas, capturas |

## Uso

### Base de datos

```
sqlite3 puente/frio.db < sql/schema.sql
sqlite3 puente/frio.db < sql/consultas.sql
```

### Puente

```
pip install -r requirements.txt
python puente/logger.py
```

### Consultas

```
sqlite3 -box puente/frio.db "SELECT * FROM ultimos_eventos"
sqlite3 -box puente/frio.db "SELECT * FROM lecturas WHERE fecha BETWEEN '2026-12-01 08:00' AND '2026-12-01 12:00'"
```

### Wokwi

1. Proyecto Pico W con MicroPython.
2. Subir `wokwi/`.
3. Poner la cuenta de Adafruit IO en `secretos.py`.

## Documentos

- [Contrato](documentos/contrato.md)
- [Tareas](documentos/tareas.md)
- [Enunciado](documentos/enunciado.md)
