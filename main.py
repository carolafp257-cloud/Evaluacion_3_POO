import logging

from data.conexion import Conexion
from data.repositorio_indicadores import RepositorioIndicadores
from data.repositorio_usuarios import RepositorioUsuarios
from ui.menu import Menu
from services.autenticacion import Autenticacion
from services.servicio_api import ServicioIndicadores


def main():
    logging.basicConfig(filename="errores.log", format="%(asctime)s %(message)s")

    conexion = Conexion()
    if conexion.faltan_variables():
        print("Faltan las variables de entorno de Oracle. Revise el README.")
        return

    # Se crean los objetos y se le entrega a cada uno lo que necesita
    autenticacion = Autenticacion(RepositorioUsuarios(conexion))
    servicio = ServicioIndicadores(autenticacion)
    menu = Menu(autenticacion, servicio, RepositorioIndicadores(conexion))

    try:
        if menu.iniciar_sesion():
            menu.mostrar()
        else:
            print("Se acabaron los intentos.")
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado.")
    except Exception as error:
        logging.error("Error no esperado: %s", type(error).__name__)
        print("Ocurrió un error inesperado y el programa se cerrará.")


if __name__ == "__main__":
    main()
