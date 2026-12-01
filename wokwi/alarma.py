# NORMAL verde, AVISO amarillo, ALARMA rojo

import config
import actuadores

estado = "NORMAL"
nivel_temperatura = "normal"  # normal, alta o baja
segundos_luz = 0
luz_aviso = False
bateria_baja = False
silenciado = False
segundos_silencio = 0


def controlar_frio(temperatura):
    if temperatura is None:
        return

    # Enfria hasta TEMP_APAGAR_FRIO, no hasta congelar
    if temperatura > config.TEMP_MAX:
        actuadores.encender_frio()
    elif temperatura <= config.TEMP_APAGAR_FRIO:
        actuadores.apagar_frio()


def revisar_temperatura(temperatura):
    global nivel_temperatura
    if temperatura is None:
        return None

    if temperatura > config.TEMP_MAX:
        nuevo = "alta"
    elif temperatura < config.TEMP_MIN:
        nuevo = "baja"
    else:
        nuevo = "normal"

    if nuevo == nivel_temperatura:
        return None
    nivel_temperatura = nuevo
    return "temperatura_" + nuevo


def revisar_luz(luz):
    global segundos_luz, luz_aviso
    if luz:
        segundos_luz = segundos_luz + config.SEGUNDOS_ENTRE_LECTURAS
    else:
        segundos_luz = 0

    if not luz_aviso and segundos_luz >= config.SEGUNDOS_CON_LUZ_PARA_AVISO:
        luz_aviso = True
        return "exposicion_luz"
    if luz_aviso and not luz:
        luz_aviso = False
        return "luz_normal"
    return None


def revisar_bateria(bateria):
    global bateria_baja
    nueva = bateria < config.BATERIA_MIN
    if nueva == bateria_baja:
        return None
    bateria_baja = nueva
    if bateria_baja:
        return "bateria_baja"
    return "bateria_normal"


def revisar_silencio():
    global silenciado, segundos_silencio
    if not silenciado:
        return None
    segundos_silencio = segundos_silencio + config.SEGUNDOS_ENTRE_LECTURAS
    if segundos_silencio >= config.SEGUNDOS_SILENCIO:
        silenciado = False
        return "alarma_reactivada"
    return None


def revisar(temperatura, luz, bateria):
    """Lista de eventos"""
    global estado, silenciado
    controlar_frio(temperatura)
    eventos = []
    for evento in (
        revisar_temperatura(temperatura),
        revisar_luz(luz),
        revisar_bateria(bateria),
        revisar_silencio(),
    ):
        if evento:
            eventos.append(evento)

    if nivel_temperatura != "normal":
        nuevo = "ALARMA"
    elif luz_aviso or bateria_baja:
        nuevo = "AVISO"
    else:
        nuevo = "NORMAL"
    if nuevo != estado:
        print("[ALARMA]", estado, "->", nuevo)
        estado = nuevo
        silenciado = False
    actuadores.actualizar_indicadores(estado, silenciado)
    return eventos


def mensaje():
    """Linea 2 de la LCD"""
    if estado == "AVISO" and luz_aviso:
        return "AVISO luz"
    if estado == "AVISO" and bateria_baja:
        return "AVISO bateria"
    if silenciado:
        return "ALARMA silencio"
    return estado


def ejecutar_comando(accion):
    global silenciado, segundos_silencio
    if accion == "encender_frio":
        actuadores.encender_frio()
    elif accion == "apagar_frio":
        actuadores.apagar_frio()
    elif accion == "silenciar" and estado == "ALARMA":
        silenciado = True
        segundos_silencio = 0
        actuadores.actualizar_indicadores(estado, silenciado)
    else:
        return "error"
    return "ok"
