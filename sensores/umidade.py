import random
from sensores.sensor import Sensor


class SensorUmidade(Sensor):
    def __init__(self, sensor_id, nome, local, unidade, minimo, maximo, faixa_geracao=(10, 95)):
        super().__init__(sensor_id, nome, local, unidade, minimo, maximo)
        self.faixa_geracao = faixa_geracao

    def ler(self):
        return round(random.uniform(*self.faixa_geracao), 2)
