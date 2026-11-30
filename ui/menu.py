import logging
from getpass import getpass

from data.conexion import ErrorBaseDatos
from services.servicio_api import INDICADORES_PERMITIDOS, ErrorAPI

# Monedas que sirven para convertir un pago en pesos
MONEDAS_PAGO = ["dolar", "euro", "uf"]
MAXIMO_INTENTOS = 3


class Menu:
    # Todo lo que se muestra o se pide por consola esta en esta clase

    def __init__(self, autenticacion, servicio, repositorio_indicadores):
        self.autenticacion = autenticacion
        self.servicio = servicio
        self.repositorio = repositorio_indicadores

    def iniciar_sesion(self):
        for intento in range(1, MAXIMO_INTENTOS + 1):
            print("\nInicio de sesión, intento", intento, "de", MAXIMO_INTENTOS)
            nombre = input("Usuario: ").strip()
            clave = getpass("Clave: ")

            if nombre == "" or clave.strip() == "":
                print("El usuario y la clave no pueden estar vacíos.")
                continue

            try:
                if self.autenticacion.iniciar_sesion(nombre, clave):
                    print("Bienvenido,", nombre)
                    return True
                print("Usuario o clave incorrectos.")
            except ErrorBaseDatos as error:
                print(error)

        return False

    def guardar_consulta(self, indicador):
        try:
            self.repositorio.guardar(indicador, self.autenticacion.usuario_actual)
            print("La consulta quedó guardada.")
        except ErrorBaseDatos as error:
            print(error)

    def consultar_indicador(self):
        print("Indicadores disponibles:", ", ".join(INDICADORES_PERMITIDOS))
        codigo = input("Indicador: ").strip().lower()

        if codigo not in INDICADORES_PERMITIDOS:
            print("Ese indicador no está permitido.")
            return

        indicador = self.servicio.consultar(codigo)
        indicador.mostrar()
        self.guardar_consulta(indicador)

    def calcular_pago(self):
        codigo = input("Moneda del pago (dolar, euro, uf): ").strip().lower()

        if codigo not in MONEDAS_PAGO:
            print("Moneda no permitida.")
            return

        try:
            monto = float(input("Monto en pesos chilenos (sin puntos): "))
        except ValueError:
            print("Debe ingresar un número.")
            return

        # Esta forma de preguntar tambien rechaza "nan" e "inf"
        if not (0 < monto <= 1000000000):
            print("El monto debe ser mayor que 0 y menor o igual a 1000000000.")
            return

        indicador = self.servicio.consultar(codigo)
        resultado = indicador.convertir_desde_pesos(monto)

        print("Valor usado:", indicador.valor, "pesos, fecha", indicador.fecha[:10])
        print("El pago equivale a", round(resultado, 2), codigo)
        self.guardar_consulta(indicador)

    def ver_historial(self):
        filas = self.repositorio.buscar_historial(self.autenticacion.usuario_actual)

        if len(filas) == 0:
            print("Todavía no tiene consultas guardadas.")
            return

        print("\nÚltimas consultas:")
        for codigo, valor, fecha_indicador, fecha_registro in filas:
            print(codigo, "| valor:", valor, "| fecha:", fecha_indicador[:10],
                  "| consultado:", fecha_registro.strftime("%d-%m-%Y %H:%M"))

    def mostrar(self):
        while self.autenticacion.usuario_actual is not None:
            print("\n--- EcoTech Solutions ---")
            print("1. Consultar un indicador")
            print("2. Calcular un pago en otra moneda")
            print("3. Ver mi historial")
            print("4. Salir")
            opcion = input("Seleccione una opción: ").strip()

            try:
                if opcion == "1":
                    self.consultar_indicador()
                elif opcion == "2":
                    self.calcular_pago()
                elif opcion == "3":
                    self.ver_historial()
                elif opcion == "4":
                    self.autenticacion.cerrar_sesion()
                    print("Sesión cerrada.")
                else:
                    print("Opción no válida.")
            except (ErrorAPI, ErrorBaseDatos) as error:
                print(error)
            except Exception as error:
                # Ultimo resguardo para que el menu no se caiga
                logging.error("Error no esperado: %s", type(error).__name__)
                print("Ocurrió un error inesperado. Intente nuevamente.")
