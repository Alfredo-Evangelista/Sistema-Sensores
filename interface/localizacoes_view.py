import tkinter
from datetime import datetime, timedelta

from .componentes import (
    criar_titulo,
    COR_FUNDO,
    COR_CARD,
    COR_TEXTO,
    COR_SECUNDARIA,
    COR_VERDE,
    COR_VERMELHO
)


class LocalizacoesView(tkinter.Frame):
    def __init__(self, pai, central):
        super().__init__(pai, bg=COR_FUNDO)
        self.central = central
        self.labels = {}

        self.criar_interface()

    def criar_interface(self):
        titulo = criar_titulo(
            self,
            "Localizações",
            "Ambientes cadastrados no sistema"
        )
        titulo.pack(fill="x", pady=(0, 25))

        ambientes = [
            ("Sala 1", "2 sensores"),
            ("Sala 2", "3 sensores")
        ]

        for nome, quantidade in ambientes:
            card = tkinter.Frame(
                self,
                bg=COR_CARD,
                padx=20,
                pady=20,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )
            card.pack(fill="x", pady=8)

            tkinter.Label(
                card,
                text=nome,
                font=("Arial", 14, "bold"),
                bg=COR_CARD,
                fg=COR_TEXTO
            ).pack(anchor="w")

            tkinter.Label(
                card,
                text=quantidade,
                font=("Arial", 10),
                bg=COR_CARD,
                fg=COR_SECUNDARIA
            ).pack(anchor="w", pady=5)

            estado = tkinter.Label(
                card,
                text="● Aguardando",
                font=("Arial", 10),
                bg=COR_CARD,
                fg=COR_SECUNDARIA
            )
            estado.pack(anchor="w")

            self.labels[nome] = estado

        self.atualizar()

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

        tolerancia = max(intervalo * 2, 15)

        tempo_decorrido = datetime.now() - timestamp

        return tempo_decorrido <= timedelta(seconds=tolerancia)

    def atualizar(self):
        sensores_sala1 = self.central.obter_dados_sensores()
        sensores_sala2 = self.central.obter_dados_sensores_ficticios()

        intervalo_sala1 = (
            self.central.intervalo_coleta_sala1_segundos
        )

        intervalo_sala2 = (
            self.central.intervalo_coleta_sala2_segundos
        )

        salas = {
            "Sala 1": {
                "sensores": sensores_sala1,
                "intervalo": intervalo_sala1,
                "grupos": [
                    ["SALA-T", "SALA-U"],
                    ["SALA-M"]
                ]
            },
            "Sala 2": {
                "sensores": sensores_sala2,
                "intervalo": intervalo_sala2,
                "grupos": [
                    ["SALA2-T"],
                    ["SALA2-U"],
                    ["SALA2-M"]
                ]
            }
        }

        for nome, dados in salas.items():
            sensores = dados["sensores"]
            intervalo = dados["intervalo"]
            grupos = dados["grupos"]

            ativos = 0

            for grupo in grupos:
                sensores_grupo = [
                    sensor for sensor in sensores
                    if sensor["id"] in grupo
                ]

                if len(sensores_grupo) != len(grupo):
                    continue

                if all(
                    self.sensor_online(sensor, intervalo)
                    for sensor in sensores_grupo
                ):
                    ativos += 1

            total = len(grupos)

            cor = (
                COR_VERDE
                if ativos == total
                else COR_VERMELHO
            )

            self.labels[nome].config(
                text=f"● {ativos}/{total} sensores ativos",
                fg=cor
            )
