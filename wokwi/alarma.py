# NORMAL verde, AVISO amarillo, ALARMA rojo

import config
import actuadores

estado = "NORMAL"
nivel_temperatura = "normal"  # normal, alta o baja
segundos_luz = 0
luz_aviso = False
luz_alarma = False
bateria_baja = False
silenciado = False
segundos_silencio = 0


def revisar(temperatura, luz, bateria):
    """Lista de eventos"""
    global estado, silenciado
    controlar_frio(temperatura)
    eventos = []
    revisar_temperatura(temperatura, eventos)
    revisar_luz(luz, eventos)
    revisar_bateria(bateria, eventos)
    revisar_silencio(eventos)

    nuevo = calcular_estado()
    if nuevo != estado:
        print("[ALARMA]", estado, "->", nuevo)
        estado = nuevo
        silenciado = False
    actuadores.actualizar_indicadores(estado, silenciado)
    return eventos


def calcular_estado():
    if nivel_temperatura != "normal" or luz_alarma:
        return "ALARMA"
    if luz_aviso or bateria_baja:
        return "AVISO"
    return "NORMAL"


def armar_mensaje():
    """Linea 2 de la LCD"""
    if estado == "AVISO" and luz_aviso:
        return "AVISO luz"
    if estado == "AVISO" and bateria_baja:
        return "AVISO bateria"
    if silenciado:
        return "ALARMA silencio"
    if luz_alarma:
        return "ALARMA luz"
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


def controlar_frio(temperatura):
    if temperatura is None:
        return

    # Enfria hasta TEMP_APAGAR_FRIO, no hasta congelar
    if temperatura > config.TEMP_MAX:
        actuadores.encender_frio()
    elif temperatura <= config.TEMP_APAGAR_FRIO:
        actuadores.apagar_frio()


def revisar_temperatura(temperatura, eventos):
    global nivel_temperatura
    if temperatura is None:
        return

    if temperatura > config.TEMP_MAX:
        nuevo = "alta"
    elif temperatura < config.TEMP_MIN:
        nuevo = "baja"
    else:
        nuevo = "normal"

    if nuevo == nivel_temperatura:
        return
    nivel_temperatura = nuevo
    eventos.append("temperatura_" + nuevo)


def revisar_luz(luz, eventos):
    global segundos_luz, luz_aviso, luz_alarma
    if luz:
        segundos_luz = segundos_luz + config.SEGUNDOS_ENTRE_LECTURAS
    else:
        segundos_luz = 0

    if not luz_aviso and segundos_luz >= config.SEGUNDOS_CON_LUZ_PARA_AVISO:
        luz_aviso = True
        eventos.append("exposicion_luz")
    if not luz_alarma and segundos_luz >= config.SEGUNDOS_CON_LUZ_PARA_ALARMA:
        luz_alarma = True
        eventos.append("exposicion_luz_larga")
    if luz_aviso and not luz:
        luz_aviso = False
        luz_alarma = False
        eventos.append("luz_normal")


def revisar_bateria(bateria, eventos):
    global bateria_baja
    nueva = bateria < config.BATERIA_MIN
    if nueva == bateria_baja:
        return
    bateria_baja = nueva
    if bateria_baja:
        eventos.append("bateria_baja")
    else:
        eventos.append("bateria_normal")


def revisar_silencio(eventos):
    global silenciado, segundos_silencio
    if not silenciado:
        return
    segundos_silencio = segundos_silencio + config.SEGUNDOS_ENTRE_LECTURAS
    if segundos_silencio >= config.SEGUNDOS_SILENCIO:
        silenciado = False
        eventos.append("alarma_reactivada")
