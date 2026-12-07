
import tkinter
from datetime import datetime, timedelta

from .componentes import (
    criar_titulo,
    criar_card,
    COR_FUNDO,
    COR_CARD,
    COR_TEXTO,
    COR_SECUNDARIA,
    COR_VERDE,
    COR_VERMELHO
)


class Dashboard(tkinter.Frame):
    def __init__(self, pai, central):
        super().__init__(pai, bg=COR_FUNDO)

        self.central = central

        titulo = criar_titulo(
            self,
            "Dashboard",
            "Visão geral do monitoramento"
        )
        titulo.pack(fill="x", pady=(0, 15))

        # Área com rolagem
        container = tkinter.Frame(self, bg=COR_FUNDO)
        container.pack(fill="both", expand=True)

        self.canvas = tkinter.Canvas(
            container,
            bg=COR_FUNDO,
            highlightthickness=0
        )
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tkinter.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.conteudo = tkinter.Frame(
            self.canvas,
            bg=COR_FUNDO
        )

        self.janela_canvas = self.canvas.create_window(
            (0, 0),
            window=self.conteudo,
            anchor="nw"
        )

        self.conteudo.bind(
            "<Configure>",
            self.atualizar_scroll
        )

        self.canvas.bind(
            "<Configure>",
            self.redimensionar_conteudo
        )

        self.canvas.bind_all(
            "<MouseWheel>",
            self.rolar_mouse
        )

        indicadores = tkinter.Frame(
            self.conteudo,
            bg=COR_FUNDO
        )
        indicadores.pack(fill="x")

        indicadores.columnconfigure((0, 1), weight=1)

        # Sala 1
        self.card_temperatura_sala1 = criar_card(
            indicadores, "Temperatura - Sala 1", "--", "Aguardando leitura"
        )
        self.card_temperatura_sala1.grid(
            row=0, column=0, padx=5, pady=5, sticky="nsew"
        )

        self.card_umidade_sala1 = criar_card(
            indicadores, "Umidade - Sala 1", "--", "Aguardando leitura"
        )
        self.card_umidade_sala1.grid(
            row=0, column=1, padx=5, pady=5, sticky="nsew"
        )

        self.card_movimento_sala1 = criar_card(
            indicadores, "Movimento - Sala 1", "--", "Aguardando leitura"
        )
        self.card_movimento_sala1.grid(
            row=1, column=0, padx=5, pady=5, sticky="nsew"
        )

        # Sala 2
        self.card_temperatura_sala2 = criar_card(
            indicadores, "Temperatura - Sala 2", "--", "Aguardando leitura"
        )
        self.card_temperatura_sala2.grid(
            row=1, column=1, padx=5, pady=5, sticky="nsew"
        )

        self.card_umidade_sala2 = criar_card(
            indicadores, "Umidade - Sala 2", "--", "Aguardando leitura"
        )
        self.card_umidade_sala2.grid(
            row=2, column=0, padx=5, pady=5, sticky="nsew"
        )

        self.card_movimento_sala2 = criar_card(
            indicadores, "Movimento - Sala 2", "--", "Aguardando leitura"
        )
        self.card_movimento_sala2.grid(
            row=2, column=1, padx=5, pady=5, sticky="nsew"
        )

        # Sensores ativos
        self.card_sensores = criar_card(
            indicadores, "Sensores ativos", "--", "Sensores conectados"
        )
        self.card_sensores.grid(
            row=3, column=0, columnspan=2,
            padx=5, pady=5, sticky="nsew"
        )

        # Localização
        localizacao = tkinter.Frame(
            self.conteudo,
            bg=COR_CARD,
            padx=18,
            pady=15
        )
        localizacao.pack(fill="x", pady=20)

        tkinter.Label(
            localizacao,
            text="Localizações monitoradas",
            font=("Arial", 13, "bold"),
            bg=COR_CARD,
            fg=COR_TEXTO
        ).pack(anchor="w")

        tkinter.Label(
            localizacao,
            text="Sala 1 e Sala 2",
            font=("Arial", 11),
            bg=COR_CARD,
            fg=COR_SECUNDARIA
        ).pack(anchor="w", pady=8)

        # Status do sistema
        status = tkinter.Frame(
            self.conteudo,
            bg=COR_CARD,
            padx=18,
            pady=15
        )
        status.pack(fill="x", pady=(0, 15))

        tkinter.Label(
            status,
            text="Status do sistema",
            font=("Arial", 13, "bold"),
            bg=COR_CARD,
            fg=COR_TEXTO
        ).pack(anchor="w")

        self.label_status = tkinter.Label(
            status,
            text="Aguardando primeira coleta",
            font=("Arial", 11, "bold"),
            bg=COR_CARD,
            fg=COR_SECUNDARIA
        )
        self.label_status.pack(anchor="w", pady=8)

    def atualizar_scroll(self, event=None):
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def redimensionar_conteudo(self, event):
        self.canvas.itemconfigure(
            self.janela_canvas,
            width=event.width
        )

    def rolar_mouse(self, event):
        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    def sensor_online(self, sensor, intervalo):
        if not sensor.get("ativo", True):
            return False

        leitura = sensor.get("ultima_leitura")

        if leitura is None:
            return False

        timestamp = leitura.get("timestamp")

        if timestamp is None:
            return False

        if isinstance(timestamp, str):
            try:
                timestamp = datetime.fromisoformat(timestamp)
            except ValueError:
                return False

        if not isinstance(timestamp, datetime):
            return False

        tempo_decorrido = datetime.now() - timestamp
        tolerancia = max(intervalo * 2, 15)

        return (
            timedelta(0)
            <= tempo_decorrido
            <= timedelta(seconds=tolerancia)
        )

    def atualizar(self):
        sensores_sala1 = self.central.obter_dados_sensores()
        sensores_sala2 = self.central.obter_dados_sensores_ficticios()

        intervalo_sala1 = (
            self.central.intervalo_coleta_sala1_segundos
        )

        intervalo_sala2 = (
            self.central.intervalo_coleta_sala2_segundos
        )

        self.atualizar_sala(
            sensores_sala1,
            intervalo_sala1,
            "SALA-T",
            "SALA-U",
            "SALA-M",
            self.card_temperatura_sala1,
            self.card_umidade_sala1,
            self.card_movimento_sala1
        )

        self.atualizar_sala(
            sensores_sala2,
            intervalo_sala2,
            "SALA2-T",
            "SALA2-U",
            "SALA2-M",
            self.card_temperatura_sala2,
            self.card_umidade_sala2,
            self.card_movimento_sala2
        )

        # Sala 1:
        # Temperatura e umidade são leituras do mesmo DHT11.
        # Portanto, só contam como um sensor físico.
        dht11_online = (
            len(sensores_sala1) >= 2
            and self.sensor_online(
                sensores_sala1[0], intervalo_sala1
            )
            and self.sensor_online(
                sensores_sala1[1], intervalo_sala1
            )
        )

        ativos = int(dht11_online)

        # Sensor físico de movimento da Sala 1.
        if len(sensores_sala1) >= 3:
            ativos += int(
                self.sensor_online(
                    sensores_sala1[2], intervalo_sala1
                )
            )

        # Sala 2:
        # Cada sensor simulado é contado individualmente.
        ativos += sum(
            1
            for sensor in sensores_sala2
            if self.sensor_online(sensor, intervalo_sala2)
        )

        # Total:
        # 2 sensores físicos na Sala 1 + 3 simulados na Sala 2.
        total = max(0, len(sensores_sala1) - 1) + len(sensores_sala2)

        self.atualizar_card(
            self.card_sensores,
            f"{ativos} / {total}",
            "Sensores conectados"
        )

        if ativos == total and total > 0:
            self.label_status.config(
                text="● Todos os sensores estão funcionando",
                fg=COR_VERDE
            )

        elif ativos > 0:
            self.label_status.config(
                text="● Sistema funcionando com sensores desconectados",
                fg=COR_VERMELHO
            )

        else:
            self.label_status.config(
                text="● Nenhum sensor conectado",
                fg=COR_VERMELHO
            )

    def atualizar_sala(
        self,
        sensores,
        intervalo,
        id_temperatura,
        id_umidade,
        id_movimento,
        card_temperatura,
        card_umidade,
        card_movimento
    ):
        sensores_por_id = {
            sensor["id"]: sensor
            for sensor in sensores
        }

        configuracoes = [
            (id_temperatura, card_temperatura, "°C"),
            (id_umidade, card_umidade, "%"),
            (id_movimento, card_movimento, "")
        ]

        for sensor_id, card, unidade in configuracoes:
            sensor = sensores_por_id.get(sensor_id)

            if sensor is None:
                self.atualizar_card(
                    card,
                    "Indisponível",
                    "Sensor não encontrado"
                )
                continue

            if not self.sensor_online(sensor, intervalo):
                self.atualizar_card(
                    card,
                    "Offline",
                    "Sem leitura recente"
                )
                continue

            leitura = sensor.get("ultima_leitura")

            if leitura is None:
                self.atualizar_card(
                    card,
                    "Aguardando",
                    "Aguardando leitura"
                )
                continue

            dado = leitura["valor"]
            timestamp = leitura["timestamp"]

            if isinstance(timestamp, datetime):
                horario = timestamp.strftime("%H:%M:%S")
            else:
                horario = str(timestamp)[11:19]

            if isinstance(dado, bool):
                valor = (
                    "Detectado"
                    if dado
                    else "Sem movimento"
                )
            else:
                valor = f"{dado:.2f} {unidade}".replace(".", ",")

            self.atualizar_card(
                card,
                valor,
                f"Última leitura: {horario}"
            )

    @staticmethod
    def atualizar_card(card, valor, descricao):
        labels = card.winfo_children()

        if len(labels) >= 3:
            labels[1].config(text=valor)
            labels[2].config(text=descricao)
