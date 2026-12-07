import random
from sensores.sensor import Sensor


class SensorTemperatura(Sensor):
    def __init__(self, sensor_id, nome, local, unidade, minimo, maximo, faixa_geracao=(-10,20)):
        super().__init__(sensor_id, nome, local, unidade, minimo, maximo)
        self.faixa_geracao = faixa_geracao

    @property
    def faixa_geracao(self):
        return self._faixa_geracao

    @faixa_geracao.setter
    def faixa_geracao(self, faixa):
        if not isinstance(faixa, (tuple, list)) or len(faixa) != 2:
            raise ValueError("A faixa de geração deve conter dois limites.")
        minimo, maximo = faixa
        if (
            isinstance(minimo, bool) or isinstance(maximo, bool)
            or not isinstance(minimo, (int, float))
            or not isinstance(maximo, (int, float))
            or minimo >= maximo
        ):
            raise ValueError("A faixa de geração deve ter limites numéricos crescentes.")
        self._faixa_geracao = (float(minimo), float(maximo))

    def ler(self):
        return round(random.uniform(*self.faixa_geracao), 2)
