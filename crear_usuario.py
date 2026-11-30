# Este programa se usa aparte para crear los usuarios del sistema
import logging
from getpass import getpass

from data.conexion import Conexion, ErrorBaseDatos
from data.repositorio_usuarios import RepositorioUsuarios
from services.autenticacion import Autenticacion


def main():
    logging.basicConfig(filename="errores.log", format="%(asctime)s %(message)s")

    conexion = Conexion()
    if conexion.faltan_variables():
        print("Faltan las variables de entorno de Oracle. Revise el README.")
        return

    autenticacion = Autenticacion(RepositorioUsuarios(conexion))

    nombre = input("Nombre de usuario: ").strip()
    if not autenticacion.nombre_valido(nombre):
        print("Use de 3 a 20 caracteres: letras, números o guion bajo.")
        return

    clave = getpass("Clave (mínimo 8 caracteres): ")
    if len(clave) < 8 or not autenticacion.clave_valida(clave):
        print("La clave no es válida.")
        return

    if clave != getpass("Repita la clave: "):
        print("Las claves no coinciden.")
        return

    try:
        autenticacion.registrar(nombre, clave)
        print("Usuario creado correctamente.")
    except ErrorBaseDatos as error:
        print(error)


if __name__ == "__main__":
    main()
