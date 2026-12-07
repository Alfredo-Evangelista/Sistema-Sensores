import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from excecoes import (
    ErroConfiguracao,
    ErroDadosRequisicao,
    ErroPersistencia,
    FalhaLeituraError,
    SensorInativoError,
)
from monitoramento.central import CentralMonitoramento
from sensores.temperatura import SensorTemperatura


class TestExcecoesSenseTrack(unittest.TestCase):
    def setUp(self):
        self.central = CentralMonitoramento()

    def test_sensor_inativo_dispara_excecao_especifica(self):
        sensor = SensorTemperatura(
            "T-TESTE", "Temperatura de teste", "Sala teste", "°C", 0, 40
        )
        sensor.ativo = False

        with self.assertRaises(SensorInativoError):
            sensor.coletar()

    def test_leitura_com_falha_preserva_causa_original(self):
        sensor = SensorTemperatura(
            "T-TESTE", "Temperatura de teste", "Sala teste", "°C", 0, 40
        )

        def leitura_com_erro():
            raise ValueError("valor de leitura inválido")

        sensor.ler = leitura_com_erro

        with self.assertRaises(FalhaLeituraError) as contexto:
            sensor.coletar()

        self.assertIsInstance(contexto.exception.__cause__, ValueError)

    def test_requisicao_sem_campos_obrigatorios(self):
        with self.assertRaises(ErroDadosRequisicao) as contexto:
            self.central.receber_leituras({"temperatura": 23.5})

        self.assertIsInstance(contexto.exception.__cause__, KeyError)

    def test_intervalo_de_coleta_invalido(self):
        with self.assertRaises(ErroConfiguracao):
            self.central.atualizar_configuracoes(
                18, 28, 40, 70, "07:00", "22:00", 0
            )

    def test_horario_invalido_preserva_causa_original(self):
        with self.assertRaises(ErroConfiguracao) as contexto:
            self.central.atualizar_configuracoes_ficticias(
                18, 28, 40, 70, "25:90", "22:00", 8
            )

        self.assertIsInstance(contexto.exception.__cause__, ValueError)

    def test_falha_ao_salvar_configuracoes_tem_causa_original(self):
        with TemporaryDirectory() as pasta:
            # Abrir um diretório como arquivo força um erro de E/S controlado.
            self.central.arquivo_configuracoes = Path(pasta)

            with self.assertRaises(ErroPersistencia) as contexto:
                self.central._salvar_arquivo_configuracoes({"teste": True})

            self.assertIsNotNone(contexto.exception.__cause__)

    def test_hierarquia_de_excecoes_do_projeto(self):
        self.assertTrue(issubclass(SensorInativoError, Exception))
        self.assertTrue(issubclass(ErroConfiguracao, Exception))
        self.assertTrue(issubclass(ErroPersistencia, Exception))


if __name__ == "__main__":
    unittest.main(verbosity=2)
