from data.conexion import Conexion

db = Conexion()

try:
    conexion = db.abrir()
    cursor = conexion.cursor()

    cursor.execute("SELECT USER FROM DUAL")
    print("Conexión correcta:", cursor.fetchone())

    cursor.execute("""
        INSERT INTO usuarios (nombre_usuario, clave_hash)
        VALUES ('prueba_oracle', 'hash_temporal')
    """)

    conexion.rollback()
    print("INSERT permitido. La tabla acepta registros.")

    cursor.close()
    conexion.close()

except Exception as error:
    print("ERROR REAL:", repr(error))