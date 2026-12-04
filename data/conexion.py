import logging
import os
import oracledb

from dotenv import load_dotenv

load_dotenv()

# Codigo de Oracle cuando se repite un valor UNIQUE (ORA-00001)
CODIGO_DATO_REPETIDO = 1


class ErrorBaseDatos(Exception):
    pass


class ErrorDatoRepetido(ErrorBaseDatos):
    pass


class Conexion:
    # Esta clase es la unica que sabe como conectarse a Oracle.
    # Los repositorios la usan para ejecutar sus consultas.

    def __init__(self):
        # Las credenciales se leen del sistema, no se escriben en el codigo
        self.usuario = os.environ.get("ORACLE_USER")
        self.clave = os.environ.get("ORACLE_PASSWORD")
        self.dsn = os.environ.get("ORACLE_DSN")

    def faltan_variables(self):
        return not self.usuario or not self.clave or not self.dsn

    def abrir(self):
        return oracledb.connect(user=self.usuario, password=self.clave, dsn=self.dsn)

    def cerrar(self, conexion, cursor):
        # Se cierra la conexion aunque falle el cierre del cursor
        try:
            if cursor is not None:
                cursor.close()
        finally:
            if conexion is not None:
                conexion.close()

    def registrar_error(self, mensaje, error):
        # Se guarda solo el codigo del error (ej: ORA-00942), sin datos de conexion
        codigo_error = str(error).split(":")[0]
        logging.error("Error de base de datos (%s): %s", mensaje, codigo_error)

    def ejecutar(self, sql, datos, mensaje_error):
        # Para INSERT, UPDATE y DELETE. Si algo falla se hace rollback.
        conexion = None
        cursor = None
        try:
            conexion = self.abrir()
            cursor = conexion.cursor()
            cursor.execute(sql, datos)
            conexion.commit()
        except oracledb.IntegrityError as error:
            if conexion is not None:
                conexion.rollback()
            self.registrar_error(mensaje_error, error)
            if error.args[0].code == CODIGO_DATO_REPETIDO:
                raise ErrorDatoRepetido(mensaje_error)
            raise ErrorBaseDatos(mensaje_error)
        except (oracledb.DatabaseError, oracledb.InterfaceError) as error:
            if conexion is not None:
                conexion.rollback()
            self.registrar_error(mensaje_error, error)
            raise ErrorBaseDatos(mensaje_error)
        finally:
            self.cerrar(conexion, cursor)

    def consultar(self, sql, datos, mensaje_error):
        # Para SELECT. Devuelve una lista con las filas encontradas.
        conexion = None
        cursor = None
        try:
            conexion = self.abrir()
            cursor = conexion.cursor()
            cursor.execute(sql, datos)
            return cursor.fetchall()
        except (oracledb.DatabaseError, oracledb.InterfaceError) as error:
            self.registrar_error(mensaje_error, error)
            raise ErrorBaseDatos(mensaje_error)
        finally:
            self.cerrar(conexion, cursor)
