import json
from datetime import datetime
from pathlib import Path
from threading import Event, Lock, Thread
from sensores.temperatura import SensorTemperatura
from sensores.umidade import SensorUmidade
from sensores.movimento import SensorMovimento
from excecoes import SensorInativoError


class CentralMonitoramento:
    def __init__(self):
        self.arquivo_configuracoes = (
            Path(__file__).resolve().parent.parent
            / "configuracoes.json"
        )
        self.configuracoes = self._carregar_configuracoes()
        self.sensores = [
            SensorTemperatura(
                "SALA-T",
                "Temperatura",
                "Sala 1",
                "°C",
                self.configuracoes["temperatura_minima"],
                self.configuracoes["temperatura_maxima"]
            ),
            SensorUmidade(
                "SALA-U",
                "Umidade",
                "Sala 1",
                "%",
                self.configuracoes["umidade_minima"],
                self.configuracoes["umidade_maxima"]
            ),
            SensorMovimento(
                "SALA-M",
                "Movimento",
                "Sala 1",
                "",
                0,
                1
            )
        ]
        self.sensores_ficticios = [
            SensorTemperatura(
                "SALA2-T",
                "Temperatura",
                "Sala 2",
                "°C",
                self.configuracoes["temperatura_ficticia_minima"],
                self.configuracoes["temperatura_ficticia_maxima"]
            ),
            SensorUmidade(
                "SALA2-U",
                "Umidade",
                "Sala 2",
                "%",
                self.configuracoes["umidade_ficticia_minima"],
                self.configuracoes["umidade_ficticia_maxima"]
            ),
            SensorMovimento(
                "SALA2-M",
                "Movimento",
                "Sala 2",
                "",
                0,
                1
            )
        ]
        for sensor in self.sensores_ficticios:
            sensor.ativo = self.configuracoes[f"{sensor.id.lower()}_ativo"]

        self.historico = []
        self.alertas = []
        self.ultima_coleta = None
        self.ultima_coleta_ficticia = None
        self._lock = Lock()
        self._parar_simulacao = Event()
        self._acordar_simulacao = Event()
        self._thread_simulacao = None

    def _carregar_configuracoes(self):
        padrao = {
            "intervalo_coleta_sala1": 8,
            "intervalo_coleta_sala2": 8,
            "temperatura_minima": 18.0,
            "temperatura_maxima": 28.0,
            "umidade_minima": 40.0,
            "umidade_maxima": 70.0,
            "horario_movimento_inicio": "07:00",
            "horario_movimento_fim": "22:00",
            "temperatura_ficticia_minima": 18.0,
            "temperatura_ficticia_maxima": 28.0,
            "umidade_ficticia_minima": 40.0,
            "umidade_ficticia_maxima": 70.0,
            "horario_movimento_ficticio_inicio": "07:00",
            "horario_movimento_ficticio_fim": "22:00",
            "sala2-t_ativo": True,
            "sala2-u_ativo": True,
            "sala2-m_ativo": True
        }

        if not self.arquivo_configuracoes.exists():
            self._salvar_arquivo_configuracoes(padrao)
            return padrao

        try:
            with open(
                self.arquivo_configuracoes,
                "r",
                encoding="utf-8"
            ) as arquivo:
                dados = json.load(arquivo)
            if (
                "intervalo_coleta" in dados
                and "intervalo_coleta_sala1" not in dados
            ):
                padrao["intervalo_coleta_sala1"] = dados["intervalo_coleta"]

            padrao.update(dados)
            padrao.pop("intervalo_coleta", None)
        except (json.JSONDecodeError, OSError, TypeError):
            print("Não foi possível carregar as configurações. Usando valores padrão.")
            self._salvar_arquivo_configuracoes(padrao)
        else:
            self._salvar_arquivo_configuracoes(padrao)
        return padrao

    def _salvar_arquivo_configuracoes(self, configuracoes):
        with open(
            self.arquivo_configuracoes,
            "w",
            encoding="utf-8"
        ) as arquivo:
            json.dump(
                configuracoes,
                arquivo,
                indent=4,
                ensure_ascii=False
            )

    @property
    def intervalo_coleta_sala1_segundos(self):
        return self.configuracoes["intervalo_coleta_sala1"]

    @property
    def intervalo_coleta_sala2_segundos(self):
        return self.configuracoes["intervalo_coleta_sala2"]

    @property
    def intervalo_coleta_segundos(self):
        # Compatibilidade com partes antigas do projeto.
        return self.intervalo_coleta_sala1_segundos

    def atualizar_configuracoes(self,
        temperatura_minima,
        temperatura_maxima,
        umidade_minima,
        umidade_maxima,
        horario_inicio,
        horario_fim,
        intervalo_coleta
    ):
        if intervalo_coleta <= 0:
            raise ValueError("O intervalo de coleta da Sala 1 deve ser maior que zero.")

        novas_configuracoes = {
            "intervalo_coleta_sala1": intervalo_coleta,
            "temperatura_minima": temperatura_minima,
            "temperatura_maxima": temperatura_maxima,
            "umidade_minima": umidade_minima,
            "umidade_maxima": umidade_maxima,
            "horario_movimento_inicio": horario_inicio,
            "horario_movimento_fim": horario_fim
        }
        self.sensores[0].minimo = temperatura_minima
        self.sensores[0].maximo = temperatura_maxima
        self.sensores[1].minimo = umidade_minima
        self.sensores[1].maximo = umidade_maxima
        self.configuracoes.update(novas_configuracoes)
        self._salvar_arquivo_configuracoes(self.configuracoes)

    def atualizar_configuracoes_ficticias(self,
        temperatura_minima,
        temperatura_maxima,
        umidade_minima,
        umidade_maxima,
        horario_inicio,
        horario_fim,
        intervalo_coleta
    ):
        if temperatura_minima >= temperatura_maxima:
            raise ValueError("A temperatura fictícia mínima deve ser menor que a máxima.")
        if umidade_minima >= umidade_maxima:
            raise ValueError("A umidade fictícia mínima deve ser menor que a máxima.")
        if intervalo_coleta <= 0:
            raise ValueError("O intervalo de coleta da Sala 2 deve ser maior que zero.")
        datetime.strptime(horario_inicio, "%H:%M")
        datetime.strptime(horario_fim, "%H:%M")

        novas_configuracoes = {
            "temperatura_ficticia_minima": temperatura_minima,
            "temperatura_ficticia_maxima": temperatura_maxima,
            "umidade_ficticia_minima": umidade_minima,
            "umidade_ficticia_maxima": umidade_maxima,
            "horario_movimento_ficticio_inicio": horario_inicio,
            "horario_movimento_ficticio_fim": horario_fim,
            "intervalo_coleta_sala2": intervalo_coleta
        }
        self.sensores_ficticios[0].minimo = temperatura_minima
        self.sensores_ficticios[0].maximo = temperatura_maxima
        self.sensores_ficticios[1].minimo = umidade_minima
        self.sensores_ficticios[1].maximo = umidade_maxima
        self.configuracoes.update(novas_configuracoes)
        self._salvar_arquivo_configuracoes(self.configuracoes)
        self._acordar_simulacao.set()

    def atualizar_status_sensor_ficticio(self, sensor_id, ativo):
        sensor = next(
            (sensor for sensor in self.sensores_ficticios if sensor.id == sensor_id),
            None
        )
        if sensor is None:
            raise ValueError(f"Sensor fictício não encontrado: {sensor_id}")
        if not isinstance(ativo, bool):
            raise ValueError("O status do sensor deve ser True ou False.")

        sensor.ativo = ativo
        self.configuracoes[f"{sensor.id.lower()}_ativo"] = ativo
        self._salvar_arquivo_configuracoes(self.configuracoes)

    def _movimento_fora_do_horario(self, timestamp, ficticio=False):
        if ficticio:
            chave_inicio = "horario_movimento_ficticio_inicio"
            chave_fim = "horario_movimento_ficticio_fim"
        else:
            chave_inicio = "horario_movimento_inicio"
            chave_fim = "horario_movimento_fim"

        horario_inicio = datetime.strptime(
            self.configuracoes[chave_inicio],
            "%H:%M"
        ).time()
        horario_fim = datetime.strptime(
            self.configuracoes[chave_fim],
            "%H:%M"
        ).time()
        horario_atual = timestamp.time()

        if horario_inicio == horario_fim:
            return False
        if horario_inicio < horario_fim:
            return not (horario_inicio <= horario_atual < horario_fim)
        return not (
            horario_atual >= horario_inicio
            or horario_atual < horario_fim
        )

    def _detectar_anomalia(self, sensor, valor, timestamp, ficticio=False):
        if sensor.tipo == "movimento":
            return (
                valor is True
                and self._movimento_fora_do_horario(timestamp, ficticio)
            )
        return valor < sensor.minimo or valor > sensor.maximo

    def _registrar_leitura(self, sensor, valor, timestamp, ficticio=False):
        leitura = {
            "sensor_id": sensor.id,
            "sensor": sensor.nome,
            "local": sensor.local,
            "tipo": sensor.tipo,
            "valor": valor,
            "unidade": sensor.unidade,
            "timestamp": timestamp
        }
        anomalia = self._detectar_anomalia(
            sensor,
            valor,
            timestamp,
            ficticio
        )
        leitura["anomalia"] = anomalia
        sensor.ultima_leitura = leitura
        self.historico.append(leitura)

        if anomalia:
            alerta = {
                "sensor": sensor.nome,
                "sensor_id": sensor.id,
                "local": sensor.local,
                "valor": valor,
                "timestamp": timestamp,
                "mensagem": f"Anomalia detectada no sensor {sensor.nome}"
            }
            self.alertas.append(alerta)

        print(
            f"{sensor.local} - {sensor.nome}: {valor} "
            f"{sensor.unidade} "
            f"{' - ANOMALIA' if anomalia else ''}"
        )
        return leitura

    def receber_leituras(self, dados):
        timestamp = datetime.now()
        leituras = []
        valores = [
            dados["temperatura"],
            dados["umidade"],
            dados["movimento"]
        ]

        with self._lock:
            for sensor, valor in zip(self.sensores, valores):
                if sensor.tipo == "movimento":
                    if not isinstance(valor, bool):
                        raise ValueError("Valor de movimento inválido.")
                else:
                    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
                        raise ValueError(f"Valor inválido para {sensor.nome}.")
                    valor = float(valor)

                leitura = self._registrar_leitura(sensor, valor, timestamp)
                leituras.append(leitura)

            self.ultima_coleta = timestamp
        return leituras

    def coletar_ficticios(self):
        timestamp = datetime.now()
        leituras = []

        with self._lock:
            for sensor in self.sensores_ficticios:
                if not sensor.ativo:
                    continue
                try:
                    valor = sensor.coletar()["valor"]
                except SensorInativoError:
                    continue
                if not isinstance(valor, bool):
                    valor = float(valor)
                leitura = self._registrar_leitura(
                    sensor,
                    valor,
                    timestamp,
                    ficticio=True
                )
                sensor.ultima_leitura = leitura
                leituras.append(leitura)

            if leituras:
                self.ultima_coleta_ficticia = timestamp
        return leituras

    def iniciar_simulacao_ficticia(self):
        if self._thread_simulacao and self._thread_simulacao.is_alive():
            return
        self._parar_simulacao.clear()
        self._acordar_simulacao.clear()
        self._thread_simulacao = Thread(
            target=self._executar_simulacao_ficticia,
            daemon=True
        )
        self._thread_simulacao.start()

    def _executar_simulacao_ficticia(self):
        while not self._parar_simulacao.is_set():
            self.coletar_ficticios()
            self._acordar_simulacao.wait(
                self.intervalo_coleta_sala2_segundos
            )
            self._acordar_simulacao.clear()

    def parar_simulacao_ficticia(self):
        self._parar_simulacao.set()
        self._acordar_simulacao.set()
        if self._thread_simulacao and self._thread_simulacao.is_alive():
            self._thread_simulacao.join(timeout=2)

    def coletar_todos(self):
        return self.coletar_ficticios()

    def obter_dados_sensores(self):
        return [sensor.dados_publicos() for sensor in self.sensores]

    def obter_dados_sensores_ficticios(self):
        return [sensor.dados_publicos() for sensor in self.sensores_ficticios]

    def obter_status_leds(self):
        with self._lock:
            sensores_sala1 = self.sensores
            sensores_sala2 = self.sensores_ficticios

            def status_sensor(sensor):
                if not getattr(sensor, "ativo", True):
                    return False
                leitura = sensor.ultima_leitura
                return bool(leitura and leitura.get("anomalia", False))

            return {
                "sala1": {
                    "temperatura": status_sensor(sensores_sala1[0]),
                    "umidade": status_sensor(sensores_sala1[1]),
                    "movimento": status_sensor(sensores_sala1[2])
                },
                "sala2": {
                    "temperatura": status_sensor(sensores_sala2[0]),
                    "umidade": status_sensor(sensores_sala2[1]),
                    "movimento": status_sensor(sensores_sala2[2])
                }
            }

    def obter_historico(self):
        return self.historico

    def obter_alertas(self):
        return self.alertas
