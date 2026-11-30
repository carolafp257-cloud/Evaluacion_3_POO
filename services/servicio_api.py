import logging
import math
import time
from datetime import datetime

import requests

from models.indicador import Indicador

URL_BASE = "https://mindicador.cl/api/"
INDICADORES_PERMITIDOS = ["dolar", "euro", "uf", "utm", "ipc"]


class ErrorAPI(Exception):
    pass


class ServicioIndicadores:

    def __init__(self, autenticacion):
        self.autenticacion = autenticacion

    def consultar(self, codigo):
        # Solo un usuario con sesion iniciada puede usar la API
        if self.autenticacion.usuario_actual is None:
            raise ErrorAPI("Debe iniciar sesión para consultar.")

        # Se revisa antes de armar la URL
        if codigo not in INDICADORES_PERMITIDOS:
            raise ErrorAPI("Indicador no permitido.")

        datos = self.pedir_datos(codigo)
        return self.crear_indicador(codigo, datos)

    def pedir_datos(self, codigo):
        mensaje = ""

        # Se intenta hasta 3 veces cuando la falla puede ser momentanea
        for intento in range(1, 4):
            try:
                respuesta = requests.get(URL_BASE + codigo, timeout=5)
                respuesta.raise_for_status()
                return respuesta.json()

            except requests.exceptions.Timeout:
                logging.error("Timeout al consultar %s", codigo)
                mensaje = "El servicio demoró demasiado en responder."

            except requests.exceptions.ConnectionError:
                logging.error("Error de conexion al consultar %s", codigo)
                mensaje = "No se pudo conectar. Revise su conexión a internet."

            except requests.exceptions.HTTPError as error:
                estado = error.response.status_code
                logging.error("Error HTTP %s al consultar %s", estado, codigo)

                if estado == 404:
                    raise ErrorAPI("No se encontró el indicador en el servicio.")
                elif estado == 429:
                    raise ErrorAPI("Demasiadas consultas. Espere un momento.")
                elif estado >= 500:
                    mensaje = "El servicio externo tiene problemas. Intente más tarde."
                else:
                    raise ErrorAPI("El servicio rechazó la consulta.")

            # Va antes de RequestException porque el error de JSON de requests
            # tambien es un RequestException
            except ValueError:
                logging.error("Respuesta que no es JSON en %s", codigo)
                raise ErrorAPI("El servicio entregó una respuesta no válida.")

            except requests.exceptions.RequestException:
                logging.error("Error en la solicitud de %s", codigo)
                raise ErrorAPI("No se pudo realizar la consulta.")

            if intento < 3:
                print("Reintentando...")
                time.sleep(2)

        raise ErrorAPI(mensaje)

    def crear_indicador(self, codigo, datos):
        # Del JSON se sacan solo los datos que se van a usar
        try:
            codigo_recibido = datos["codigo"]
            nombre = str(datos["nombre"])
            unidad = str(datos["unidad_medida"])
            ultimo = datos["serie"][0]
            valor = float(ultimo["valor"])
            fecha = str(ultimo["fecha"])
            datetime.strptime(fecha[:10], "%Y-%m-%d")
        except (KeyError, IndexError, TypeError, ValueError):
            logging.error("Datos incompletos en la respuesta de %s", codigo)
            raise ErrorAPI("El servicio entregó datos incompletos.")

        if codigo_recibido != codigo:
            raise ErrorAPI("El servicio respondió con otro indicador.")

        # El IPC puede ser 0 o negativo, los demas no
        if not math.isfinite(valor) or (codigo != "ipc" and valor <= 0):
            raise ErrorAPI("El servicio entregó un valor no válido.")

        # Largos maximos aceptados para cada texto
        if len(nombre) > 100 or len(unidad) > 30 or len(fecha) > 30:
            raise ErrorAPI("El servicio entregó datos demasiado largos.")

        return Indicador(codigo, nombre, unidad, valor, fecha)
