# Dominio: Entidad para la conversión de divisas
class Conversion:
    def __init__(self, valor_cop: float, trm: float):
        self.valor_cop = valor_cop
        self.trm = trm

    def a_dolares(self) -> float:
        return round(self.valor_cop / self.trm, 2)
