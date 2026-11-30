import bcrypt


class Autenticacion:

    def __init__(self, repositorio_usuarios):
        self.repositorio = repositorio_usuarios
        self.usuario_actual = None

    def nombre_valido(self, nombre):
        # Entre 3 y 20 caracteres: letras, numeros o guion bajo
        if len(nombre) < 3 or len(nombre) > 20:
            return False
        return nombre.replace("_", "a").isalnum()

    def clave_valida(self, clave):
        # bcrypt acepta como maximo 72 bytes
        if clave.strip() == "":
            return False
        return len(clave.encode("utf-8")) <= 72

    def registrar(self, nombre, clave):
        clave_hash = bcrypt.hashpw(clave.encode("utf-8"), bcrypt.gensalt())
        self.repositorio.guardar(nombre, clave_hash.decode("utf-8"))

    def iniciar_sesion(self, nombre, clave):
        if not self.nombre_valido(nombre) or not self.clave_valida(clave):
            return False

        clave_hash = self.repositorio.buscar_clave_hash(nombre)
        if clave_hash is None:
            return False

        if bcrypt.checkpw(clave.encode("utf-8"), clave_hash.encode("utf-8")):
            self.usuario_actual = nombre
            return True
        return False

    def cerrar_sesion(self):
        self.usuario_actual = None
