from data.conexion import ErrorBaseDatos, ErrorDatoRepetido

# Consultas a la tabla usuarios. Aqui solo se guarda el hash de la clave,
# nunca la clave en texto plano.


class RepositorioUsuarios:

    def __init__(self, conexion):
        self.conexion = conexion

    def guardar(self, nombre_usuario, clave_hash):
        sql = """INSERT INTO usuarios (nombre_usuario, clave_hash)
                 VALUES (:nombre, :clave_hash)"""
        datos = {"nombre": nombre_usuario, "clave_hash": clave_hash}
        try:
            self.conexion.ejecutar(sql, datos, "No se pudo crear el usuario.")
        except ErrorDatoRepetido:
            raise ErrorBaseDatos("Ese nombre de usuario ya existe.")

    def buscar_clave_hash(self, nombre_usuario):
        # Devuelve None si el usuario no existe
        sql = "SELECT clave_hash FROM usuarios WHERE nombre_usuario = :nombre"
        filas = self.conexion.consultar(sql, {"nombre": nombre_usuario},
                                        "No se pudo conectar con la base de datos.")
        if len(filas) == 0:
            return None
        return filas[0][0]
