class Indicador:
    # Representa un indicador economico con los datos que necesita el sistema

    def __init__(self, codigo, nombre, unidad_medida, valor, fecha):
        self.codigo = codigo
        self.nombre = nombre
        self.unidad_medida = unidad_medida
        self.valor = valor
        self.fecha = fecha

    def mostrar(self):
        print("Código:", self.codigo)
        print("Nombre:", self.nombre)
        print("Unidad de medida:", self.unidad_medida)
        print("Valor:", self.valor)
        print("Fecha del indicador:", self.fecha[:10])

    def convertir_desde_pesos(self, monto_pesos):
        # Sirve para saber cuanto es un pago en pesos en otra moneda
        return monto_pesos / self.valor
