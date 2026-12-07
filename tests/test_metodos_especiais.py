import unittest

from monitoramento.central import CentralMonitoramento
from monitoramento.sala import Sala
from sensores.temperatura import SensorTemperatura
from sensores.umidade import SensorUmidade


class TestSala(unittest.TestCase):
    def setUp(self):
        self.sala = Sala("Laboratório")
        self.sensor = SensorTemperatura(
            "T-01", "Temperatura", "Laboratório", "°C", 10, 40
        )

    def test_agrega_sensor_e_conta_com_len(self):
        self.sala.adicionar_sensor(self.sensor)
        self.assertEqual(len(self.sala), 1)
        self.assertIn(self.sensor, self.sala)

    def test_iteracao_percorre_sensores(self):
        self.sala.adicionar_sensor(self.sensor)
        self.assertEqual(list(self.sala), [self.sensor])

    def test_impede_adicionar_mesma_instancia_duas_vezes(self):
        self.sala.adicionar_sensor(self.sensor)
        with self.assertRaises(ValueError):
            self.sala.adicionar_sensor(self.sensor)

    def test_sensores_expostos_em_tupla(self):
        self.sala.adicionar_sensor(self.sensor)
        self.assertIsInstance(self.sala.sensores, tuple)

    def test_representacoes_da_sala(self):
        self.assertIn("Laboratório", str(self.sala))
        self.assertIn("Sala(nome=", repr(self.sala))


class TestSensor(unittest.TestCase):
    def test_encapsulamento_e_validacao_dos_limites(self):
        sensor = SensorTemperatura(
            "T-01", "Temperatura", "Sala 1", "°C", 10, 30
        )
        with self.assertRaises(ValueError):
            sensor.minimo = 35
        with self.assertRaises(TypeError):
            sensor.ativo = "sim"

    def test_atualizacao_conjunta_dos_limites(self):
        sensor = SensorTemperatura(
            "T-01", "Temperatura", "Sala 1", "°C", 10, 30
        )
        sensor.definir_limites(35, 45)
        self.assertEqual((sensor.minimo, sensor.maximo), (35.0, 45.0))

    def test_metodos_especiais_de_sensor(self):
        primeiro = SensorTemperatura(
            "T-01", "Temperatura", "Sala 1", "°C", 10, 30
        )
        segundo = SensorUmidade(
            "U-01", "Umidade", "Sala 1", "%", 20, 80
        )
        repetido = SensorTemperatura(
            "T-01", "Temperatura duplicada", "Sala 2", "°C", 10, 30
        )
        self.assertEqual(primeiro, repetido)
        self.assertLess(primeiro, segundo)
        self.assertIn("Temperatura", str(primeiro))
        self.assertIn("SensorTemperatura", repr(primeiro))


class TestCentralMonitoramento(unittest.TestCase):
    def setUp(self):
        self.central = CentralMonitoramento()

    def test_salas_integradas_e_quantidade_total(self):
        self.assertEqual(len(self.central.sala1), 3)
        self.assertEqual(len(self.central.sala2), 3)
        self.assertEqual(len(self.central), 6)

    def test_configuracoes_expostas_somente_para_leitura(self):
        with self.assertRaises(TypeError):
            self.central.configuracoes["intervalo_coleta_sala1"] = 99

    def test_metodos_especiais_da_central(self):
        self.assertIn("Central de Monitoramento", str(self.central))
        self.assertIn("CentralMonitoramento(", repr(self.central))


if __name__ == "__main__":
    unittest.main(verbosity=2)
