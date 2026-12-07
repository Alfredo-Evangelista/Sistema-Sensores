import json
from datetime import datetime
from pathlib import Path
from types import MappingProxyType
from threading import Event, Lock, Thread

from sensores.temperatura import SensorTemperatura
from sensores.umidade import SensorUmidade
from sensores.movimento import SensorMovimento
from monitoramento.sala import Sala
from excecoes import (
    SensorInativoError,
    ErroConfiguracao,
    ErroPersistencia,
    ErroDadosRequisicao
)


class CentralMonitoramento:
    def __init__(self):
        self._arquivo_configuracoes = (
            Path(__file__).resolve().parent.parent
            / "configuracoes.json"
        )

        self._configuracoes = self._carregar_configuracoes()

        self._sala1 = Sala("Sala 1")
        sensores_sala1 = [
            SensorTemperatura(
                "SALA-T",
                "Temperatura",
                "Sala 1",
                "°C",
                self._configuracoes["temperatura_minima"],
                self._configuracoes["temperatura_maxima"]
            ),
            SensorUmidade(
                "SALA-U",
                "Umidade",
                "Sala 1",
                "%",
                self._configuracoes["umidade_minima"],
                self._configuracoes["umidade_maxima"]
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

        self._sala2 = Sala("Sala 2")
        sensores_sala2 = [
            SensorTemperatura(
                "SALA2-T",
                "Temperatura",
                "Sala 2",
                "°C",
                self._configuracoes["temperatura_ficticia_minima"],
                self._configuracoes["temperatura_ficticia_maxima"]
            ),
            SensorUmidade(
                "SALA2-U",
                "Umidade",
                "Sala 2",
                "%",
                self._configuracoes["umidade_ficticia_minima"],
                self._configuracoes["umidade_ficticia_maxima"]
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

        for sensor in sensores_sala1:
            self._sala1.adicionar_sensor(sensor)

        for sensor in sensores_sala2:
            self._sala2.adicionar_sensor(sensor)
            sensor.ativo = self._configuracoes[
                f"{sensor.id.lower()}_ativo"
            ]

        self._historico = []
        self._alertas = []

        self._ultima_coleta = None
        self._ultima_coleta_ficticia = None

        self._lock = Lock()

        # Sensores de movimento com alerta aguardando confirmação.
        # O LED permanece aceso enquanto o ID estiver neste conjunto.
        self._movimentos_pendentes = set()

        self._parar_simulacao = Event()
        self._acordar_simulacao = Event()
        self._thread_simulacao = None

    @property
    def sala1(self):
        return self._sala1

    @property
    def sala2(self):
        return self._sala2

    @property
    def sensores(self):
        """Sensores físicos da Sala 1, em coleção somente para leitura."""
        return self.sala1.sensores

    @property
    def sensores_ficticios(self):
        """Sensores simulados da Sala 2, em coleção somente para leitura."""
        return self.sala2.sensores

    @property
    def configuracoes(self):
        """Visão somente para leitura das configurações atuais."""
        return MappingProxyType(self._configuracoes)

    @property
    def arquivo_configuracoes(self):
        return self._arquivo_configuracoes

    @arquivo_configuracoes.setter
    def arquivo_configuracoes(self, caminho):
        self._arquivo_configuracoes = Path(caminho)

    @property
    def historico(self):
        return tuple(self._historico)

    @property
    def alertas(self):
        return tuple(dict(alerta) for alerta in self._alertas)

    @property
    def ultima_coleta(self):
        return self._ultima_coleta

    @property
    def ultima_coleta_ficticia(self):
        return self._ultima_coleta_ficticia

    def __len__(self):
        """Quantidade total de sensores físicos e simulados."""
        return len(self.sala1) + len(self.sala2)

    def __str__(self):
        return (
            f"Central de Monitoramento: {len(self.sala1)} sensor(es) "
            f"na Sala 1 e {len(self.sala2)} na Sala 2"
        )

    def __repr__(self):
        return (
            f"CentralMonitoramento(sensores_sala1={len(self.sala1)}, "
            f"sensores_sala2={len(self.sala2)})"
        )

    # ---------------------------------------------------------
    # CONFIGURAÇÕES
    # ---------------------------------------------------------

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

        if not self._arquivo_configuracoes.exists():
            self._salvar_arquivo_configuracoes(padrao)
            return padrao

        try:
            with open(
                self._arquivo_configuracoes,
                "r",
                encoding="utf-8"
            ) as arquivo:
                dados = json.load(arquivo)

            if not isinstance(dados, dict):
                raise TypeError("O conteúdo do JSON deve ser um objeto.")

            if (
                "intervalo_coleta" in dados
                and "intervalo_coleta_sala1" not in dados
            ):
                padrao["intervalo_coleta_sala1"] = dados["intervalo_coleta"]

            padrao.update(dados)
            padrao.pop("intervalo_coleta", None)

        except (json.JSONDecodeError, OSError, TypeError) as erro:
            print(
                "ERRO DE PERSISTÊNCIA: não foi possível carregar "
                f"{self._arquivo_configuracoes}: {erro}. "
                "Serão utilizados os valores padrão."
            )
            try:
                self._salvar_arquivo_configuracoes(padrao)
            except ErroPersistencia as erro_salvamento:
                raise ErroPersistencia(
                    "Não foi possível recuperar nem recriar o arquivo "
                    "de configurações."
                ) from erro_salvamento
        else:
            # Regrava o arquivo com eventuais chaves novas e valores padrão.
            self._salvar_arquivo_configuracoes(padrao)

        return padrao

    def _salvar_arquivo_configuracoes(self, configuracoes):
        try:
            with open(
                self._arquivo_configuracoes,
                "w",
                encoding="utf-8"
            ) as arquivo:
                json.dump(
                    configuracoes,
                    arquivo,
                    indent=4,
                    ensure_ascii=False
                )
        except (OSError, TypeError, ValueError) as erro:
            raise ErroPersistencia(
                "Não foi possível salvar o arquivo de configurações: "
                f"{self._arquivo_configuracoes}. Verifique permissões e dados."
            ) from erro

    @property
    def intervalo_coleta_sala1_segundos(self):
        return self._configuracoes["intervalo_coleta_sala1"]

    @property
    def intervalo_coleta_sala2_segundos(self):
        return self._configuracoes["intervalo_coleta_sala2"]

    @property
    def intervalo_coleta_segundos(self):
        return self.intervalo_coleta_sala1_segundos

    def atualizar_configuracoes(
        self,
        temperatura_minima,
        temperatura_maxima,
        umidade_minima,
        umidade_maxima,
        horario_inicio,
        horario_fim,
        intervalo_coleta
    ):
        if temperatura_minima >= temperatura_maxima:
            raise ErroConfiguracao(
                "A temperatura mínima da Sala 1 deve ser menor que a máxima."
            )
        if umidade_minima >= umidade_maxima:
            raise ErroConfiguracao(
                "A umidade mínima da Sala 1 deve ser menor que a máxima."
            )
        if intervalo_coleta <= 0:
            raise ErroConfiguracao(
                "O intervalo de coleta da Sala 1 deve ser maior que zero."
            )

        try:
            datetime.strptime(horario_inicio, "%H:%M")
            datetime.strptime(horario_fim, "%H:%M")
        except (TypeError, ValueError) as erro:
            raise ErroConfiguracao(
                "Os horários da Sala 1 devem estar no formato HH:MM."
            ) from erro

        novas_configuracoes = {
            "intervalo_coleta_sala1": intervalo_coleta,
            "temperatura_minima": temperatura_minima,
            "temperatura_maxima": temperatura_maxima,
            "umidade_minima": umidade_minima,
            "umidade_maxima": umidade_maxima,
            "horario_movimento_inicio": horario_inicio,
            "horario_movimento_fim": horario_fim
        }

        self.sensores[0].definir_limites(
            temperatura_minima, temperatura_maxima
        )
        self.sensores[1].definir_limites(
            umidade_minima, umidade_maxima
        )

        self._configuracoes.update(novas_configuracoes)
        self._salvar_arquivo_configuracoes(self._configuracoes)

    def atualizar_configuracoes_ficticias(
        self,
        temperatura_minima,
        temperatura_maxima,
        umidade_minima,
        umidade_maxima,
        horario_inicio,
        horario_fim,
        intervalo_coleta
    ):
        if temperatura_minima >= temperatura_maxima:
            raise ErroConfiguracao(
                "A temperatura fictícia mínima deve ser menor que a máxima."
            )

        if umidade_minima >= umidade_maxima:
            raise ErroConfiguracao(
                "A umidade fictícia mínima deve ser menor que a máxima."
            )

        if intervalo_coleta <= 0:
            raise ErroConfiguracao(
                "O intervalo de coleta da Sala 2 deve ser maior que zero."
            )

        try:
            datetime.strptime(horario_inicio, "%H:%M")
            datetime.strptime(horario_fim, "%H:%M")
        except (TypeError, ValueError) as erro:
            raise ErroConfiguracao(
                "Os horários da Sala 2 devem estar no formato HH:MM."
            ) from erro

        novas_configuracoes = {
            "temperatura_ficticia_minima": temperatura_minima,
            "temperatura_ficticia_maxima": temperatura_maxima,
            "umidade_ficticia_minima": umidade_minima,
            "umidade_ficticia_maxima": umidade_maxima,
            "horario_movimento_ficticio_inicio": horario_inicio,
            "horario_movimento_ficticio_fim": horario_fim,
            "intervalo_coleta_sala2": intervalo_coleta
        }

        self.sensores_ficticios[0].definir_limites(
            temperatura_minima, temperatura_maxima
        )
        self.sensores_ficticios[1].definir_limites(
            umidade_minima, umidade_maxima
        )

        self._configuracoes.update(novas_configuracoes)
        self._salvar_arquivo_configuracoes(self._configuracoes)

        self._acordar_simulacao.set()

    def atualizar_status_sensor_ficticio(self, sensor_id, ativo):
        sensor = next(
            (
                sensor
                for sensor in self.sensores_ficticios
                if sensor.id == sensor_id
            ),
            None
        )

        if sensor is None:
            raise ErroConfiguracao(
                f"Sensor fictício não encontrado: {sensor_id}"
            )

        if not isinstance(ativo, bool):
            raise ErroConfiguracao(
                "O status do sensor deve ser True ou False."
            )

        sensor.ativo = ativo
        self._configuracoes[f"{sensor.id.lower()}_ativo"] = ativo

        self._salvar_arquivo_configuracoes(self._configuracoes)

    # ---------------------------------------------------------
    # DETECÇÃO DE ANOMALIAS
    # ---------------------------------------------------------

    def _movimento_fora_do_horario(
        self,
        timestamp,
        ficticio=False
    ):
        if ficticio:
            chave_inicio = "horario_movimento_ficticio_inicio"
            chave_fim = "horario_movimento_ficticio_fim"
        else:
            chave_inicio = "horario_movimento_inicio"
            chave_fim = "horario_movimento_fim"

        horario_inicio = datetime.strptime(
            self._configuracoes[chave_inicio],
            "%H:%M"
        ).time()

        horario_fim = datetime.strptime(
            self._configuracoes[chave_fim],
            "%H:%M"
        ).time()

        horario_atual = timestamp.time()

        if horario_inicio == horario_fim:
            return False

        if horario_inicio < horario_fim:
            return not (
                horario_inicio <= horario_atual < horario_fim
            )

        return not (
            horario_atual >= horario_inicio
            or horario_atual < horario_fim
        )

    def _detectar_anomalia(
        self,
        sensor,
        valor,
        timestamp,
        ficticio=False
    ):
        if sensor.tipo == "movimento":
            return (
                valor is True
                and self._movimento_fora_do_horario(
                    timestamp,
                    ficticio
                )
            )

        return valor < sensor.minimo or valor > sensor.maximo

    # ---------------------------------------------------------
    # AÇÕES SIMULADAS
    # ---------------------------------------------------------

    def _obter_acao(self, sensor, valor):
        if sensor.tipo == "temperatura":
            if valor > sensor.maximo:
                return "Ligando ar-condicionado"

            return "Acionando aquecimento"

        if sensor.tipo == "umidade":
            if valor > sensor.maximo:
                return (
                    "Acionando umidificador para reduzir "
                    "a umidade"
                )

            return (
                "Acionando umidificador para aumentar "
                "a umidade"
            )

        if sensor.tipo == "movimento":
            return "Acionando alarme"

        return "Ação simulada"

    # ---------------------------------------------------------
    # CONTROLE DOS ALERTAS
    # ---------------------------------------------------------

    def _buscar_alerta_ativo(self, sensor_id):
        for alerta in reversed(self._alertas):
            if (
                alerta["sensor_id"] == sensor_id
                and alerta.get("ativo", False)
            ):
                return alerta

        return None

    def _criar_alerta(self, sensor, valor, timestamp):
        alerta = {
            "sensor": sensor.nome,
            "sensor_id": sensor.id,
            "local": sensor.local,
            "tipo": sensor.tipo,
            "valor": valor,
            "unidade": sensor.unidade,
            "timestamp": timestamp,
            "mensagem": (
                f"Anomalia detectada no sensor {sensor.nome}"
            ),
            "acao": self._obter_acao(sensor, valor),
            "ativo": True,
            "normalizado_em": None,
            "confirmado": False
        }

        self._alertas.append(alerta)

        if sensor.tipo == "movimento":
            self._movimentos_pendentes.add(sensor.id)

        return alerta

    def _normalizar_alerta(self, alerta, timestamp):
        alerta["ativo"] = False
        alerta["normalizado_em"] = timestamp

    def confirmar_alerta(self, sensor_id):
        """
        Confirma o alerta de movimento e libera o LED correspondente.
        """

        with self._lock:
            alerta = None

            for item in reversed(self._alertas):
                if (
                    item["sensor_id"] == sensor_id
                    and item["tipo"] == "movimento"
                    and not item.get("confirmado", False)
                ):
                    alerta = item
                    break

            if alerta is None:
                return False

            alerta["confirmado"] = True
            alerta["confirmado_em"] = datetime.now()

            self._movimentos_pendentes.discard(sensor_id)

            return True

    def _registrar_leitura(
        self,
        sensor,
        valor,
        timestamp,
        ficticio=False
    ):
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

        alerta_ativo = self._buscar_alerta_ativo(sensor.id)

        if anomalia:
            if alerta_ativo is None:
                self._criar_alerta(sensor, valor, timestamp)
            else:
                # Atualiza o último valor observado sem criar
                # outro alerta para a mesma ocorrência.
                alerta_ativo["valor"] = valor

        elif alerta_ativo is not None:
            self._normalizar_alerta(alerta_ativo, timestamp)

        sensor.ultima_leitura = leitura
        self._historico.append(leitura)

        print(
            f"{sensor.local} - {sensor.nome}: {valor} "
            f"{sensor.unidade} "
            f"{' - ANOMALIA' if anomalia else ''}"
        )

        return leitura

    # ---------------------------------------------------------
    # RECEBIMENTO DAS LEITURAS REAIS
    # ---------------------------------------------------------

    def receber_leituras(self, dados):
        timestamp = datetime.now()
        leituras = []

        try:
            valores = [
                dados["temperatura"],
                dados["umidade"],
                dados["movimento"]
            ]
        except (KeyError, TypeError) as erro:
            raise ErroDadosRequisicao(
                "A requisição deve conter temperatura, umidade e movimento."
            ) from erro

        with self._lock:
            for sensor, valor in zip(self.sensores, valores):
                if sensor.tipo == "movimento":
                    if not isinstance(valor, bool):
                        raise ErroDadosRequisicao(
                            "O valor de movimento deve ser booleano (true/false)."
                        )
                else:
                    if (
                        isinstance(valor, bool)
                        or not isinstance(valor, (int, float))
                    ):
                        raise ErroDadosRequisicao(
                            f"O valor de {sensor.nome} deve ser numérico."
                        )

                    valor = float(valor)

                leitura = self._registrar_leitura(
                    sensor,
                    valor,
                    timestamp
                )

                leituras.append(leitura)

            self._ultima_coleta = timestamp

        return leituras

    # ---------------------------------------------------------
    # SENSORES FICTÍCIOS DA SALA 2
    # ---------------------------------------------------------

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
                self._ultima_coleta_ficticia = timestamp

        return leituras

    def iniciar_simulacao_ficticia(self):
        if (
            self._thread_simulacao
            and self._thread_simulacao.is_alive()
        ):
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

        if (
            self._thread_simulacao
            and self._thread_simulacao.is_alive()
        ):
            self._thread_simulacao.join(timeout=2)

    def coletar_todos(self):
        return self.coletar_ficticios()

    # ---------------------------------------------------------
    # DADOS PARA A INTERFACE
    # ---------------------------------------------------------

    def obter_dados_sensores(self):
        with self._lock:
            return [
                sensor.dados_publicos()
                for sensor in self.sensores
            ]

    def obter_dados_sensores_ficticios(self):
        with self._lock:
            return [
                sensor.dados_publicos()
                for sensor in self.sensores_ficticios
            ]

    def obter_status_leds(self):
        with self._lock:
            sensores_sala1 = self.sensores
            sensores_sala2 = self.sensores_ficticios

            def status_sensor(sensor):
                if not getattr(sensor, "ativo", True):
                    return False

                if sensor.tipo == "movimento":
                    return sensor.id in self._movimentos_pendentes

                leitura = sensor.ultima_leitura

                return bool(
                    leitura
                    and leitura.get("anomalia", False)
                )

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
        with self._lock:
            return list(self._historico)

    def obter_alertas(self):
        with self._lock:
            return [
                dict(alerta)
                for alerta in self._alertas
            ]
