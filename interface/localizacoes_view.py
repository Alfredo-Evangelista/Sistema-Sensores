import tkinter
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

    def atualizar(self):
        salas = {
            "Sala 1": {
                "sensores": self.central.obter_dados_sensores(),
                "grupos": [
                    ["SALA-T", "SALA-U"],
                    ["SALA-M"]
                ]
            },
            "Sala 2": {
                "sensores": self.central.obter_dados_sensores_ficticios(),
                "grupos": [
                    ["SALA2-T"],
                    ["SALA2-U"],
                    ["SALA2-M"]
                ]
            }
        }

        for nome, dados in salas.items():
            sensores = dados["sensores"]
            grupos = dados["grupos"]

            ativos = 0

            for grupo in grupos:
                sensores_grupo = [
                    sensor for sensor in sensores
                    if sensor["id"] in grupo
                ]

                if sensores_grupo and all(
                    sensor["ativo"] for sensor in sensores_grupo
                ):
                    ativos += 1

            total = len(grupos)

            self.labels[nome].config(
                text=f"● {ativos}/{total} sensores ativos",
                fg=COR_VERDE if ativos == total else COR_VERMELHO
            )
