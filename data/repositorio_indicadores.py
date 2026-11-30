# Consultas a la tabla historial_indicadores.
# Todas usan variables bind (:codigo, :valor, etc.) para evitar inyeccion SQL.


class RepositorioIndicadores:

    def __init__(self, conexion):
        self.conexion = conexion

    def guardar(self, indicador, nombre_usuario):
        sql = """INSERT INTO historial_indicadores
                 (codigo_indicador, nombre_indicador, unidad_medida,
                  valor, fecha_indicador, usuario_consulta)
                 VALUES (:codigo, :nombre, :unidad, :valor, :fecha, :usuario)"""
        datos = {
            "codigo": indicador.codigo,
            "nombre": indicador.nombre,
            "unidad": indicador.unidad_medida,
            "valor": indicador.valor,
            "fecha": indicador.fecha,
            "usuario": nombre_usuario
        }
        self.conexion.ejecutar(sql, datos, "No se pudo guardar la consulta.")

    def buscar_historial(self, nombre_usuario):
        # Devuelve las ultimas 10 consultas del usuario
        sql = """SELECT codigo_indicador, valor, fecha_indicador, fecha_registro
                 FROM historial_indicadores
                 WHERE usuario_consulta = :usuario
                 ORDER BY id_consulta DESC
                 FETCH FIRST 10 ROWS ONLY"""
        return self.conexion.consultar(sql, {"usuario": nombre_usuario},
                                       "No se pudo leer el historial.")
