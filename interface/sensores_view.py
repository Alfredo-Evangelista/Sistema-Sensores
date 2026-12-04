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


class SensoresView(tkinter.Frame):
    def __init__(self, pai, central):
        super().__init__(pai, bg=COR_FUNDO)
        self.central = central
        self.labels = {}
        self.criar_interface()

    def criar_interface(self):
        area_rolagem = tkinter.Frame(self, bg=COR_FUNDO)
        area_rolagem.pack(fill="both", expand=True)

        self.canvas = tkinter.Canvas(
            area_rolagem,
            bg=COR_FUNDO,
            highlightthickness=0
        )
        self.canvas.pack(side="left", fill="both", expand=True)

        barra = tkinter.Scrollbar(
            area_rolagem,
            orient="vertical",
            command=self.canvas.yview
        )
        barra.pack(side="right", fill="y")

        self.canvas.configure(yscrollcommand=barra.set)

        self.area_conteudo = tkinter.Frame(
            self.canvas,
            bg=COR_FUNDO
        )

        janela = self.canvas.create_window(
            (0, 0),
            window=self.area_conteudo,
            anchor="nw"
        )

        self.area_conteudo.bind(
            "<Configure>",
            lambda evento: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind(
            "<Configure>",
            lambda evento: self.canvas.itemconfigure(
                janela,
                width=evento.width
            )
        )

        self.canvas.bind("<Enter>", self.ativar_rolagem)
        self.canvas.bind("<Leave>", self.desativar_rolagem)

        titulo = criar_titulo(
            self.area_conteudo,
            "Sensores",
            "Informações e estado dos sensores"
        )
        titulo.pack(fill="x", pady=(0, 25))

        sensores_sala1 = self.central.obter_dados_sensores()
        sensores_sala2 = self.central.obter_dados_sensores_ficticios()

        self.criar_card_sala("Sala 1", sensores_sala1)
        self.criar_card_sala("Sala 2", sensores_sala2)

    def ativar_rolagem(self, evento):
        self.canvas.bind_all("<MouseWheel>", self.rolar_tela)

    def desativar_rolagem(self, evento):
        self.canvas.unbind_all("<MouseWheel>")

    def rolar_tela(self, evento):
        self.canvas.yview_scroll(
            int(-1 * (evento.delta / 120)),
            "units"
        )

    def criar_card_sala(self, nome_sala, sensores):
        sala = tkinter.Frame(
            self.area_conteudo,
            bg="white",
            padx=20,
            pady=18,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        sala.pack(fill="x", pady=(0, 18))

        tkinter.Label(
            sala,
            text=nome_sala,
            font=("Arial", 17, "bold"),
            bg="white",
            fg=COR_TEXTO
        ).pack(anchor="w", pady=(0, 15))

        conteudo = tkinter.Frame(sala, bg="white")
        conteudo.pack(fill="x")

        conteudo.grid_columnconfigure(0, weight=1)
        conteudo.grid_columnconfigure(1, weight=1)

        for indice, sensor in enumerate(sensores):
            linha = indice // 2
            coluna = indice % 2

            card_sensor = tkinter.Frame(
                conteudo,
                bg=COR_CARD,
                padx=15,
                pady=15,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )
            card_sensor.grid(
                row=linha,
                column=coluna,
                sticky="nsew",
                padx=(0 if coluna == 0 else 8, 0),
                pady=4
            )

            tkinter.Label(
                card_sensor,
                text=sensor["nome"],
                font=("Arial", 11, "bold"),
                bg=COR_CARD,
                fg=COR_TEXTO
            ).pack(anchor="w")

            leitura = tkinter.Label(
                card_sensor,
                text="Aguardando leitura...",
                font=("Arial", 17, "bold"),
                bg=COR_CARD,
                fg="#2563EB"
            )
            leitura.pack(anchor="w", pady=8)

            status = tkinter.Label(
                card_sensor,
                text="Aguardando",
                font=("Arial", 9),
                bg=COR_CARD,
                fg=COR_SECUNDARIA
            )
            status.pack(anchor="w")

            limites = tkinter.Label(
                card_sensor,
                text=self.formatar_limites(sensor),
                font=("Arial", 9),
                bg=COR_CARD,
                fg=COR_SECUNDARIA,
                wraplength=220,
                justify="left"
            )
            limites.pack(anchor="w", pady=(6, 0))

            self.labels[sensor["id"]] = {
                "leitura": leitura,
                "status": status,
                "limites": limites
            }

    @staticmethod
    def formatar_limites(sensor):
        if sensor["tipo"] == "movimento":
            return "Detecção de movimento"

        minimo = f"{sensor['minimo']:.2f}".replace(".", ",")
        maximo = f"{sensor['maximo']:.2f}".replace(".", ",")

        return (
            f"Limites: {minimo} a {maximo} "
            f"{sensor['unidade']}"
        )

    def atualizar(self):
        sensores_sala1 = self.central.obter_dados_sensores()
        sensores_sala2 = self.central.obter_dados_sensores_ficticios()

        for sensor in sensores_sala1 + sensores_sala2:
            if sensor["id"] not in self.labels:
                continue

            elementos = self.labels[sensor["id"]]
            leitura = sensor["ultima_leitura"]

            elementos["limites"].config(
                text=self.formatar_limites(sensor)
            )

            if leitura is None:
                elementos["leitura"].config(
                    text="Aguardando leitura..."
                )
                elementos["status"].config(
                    text="● Aguardando leitura",
                    fg=COR_SECUNDARIA
                )
                continue

            valor = leitura["valor"]

            if isinstance(valor, bool):
                valor_formatado = (
                    "Detectado" if valor else "Sem movimento"
                )
            else:
                valor_formatado = (
                    f"{valor:.2f}".replace(".", ",")
                )

            elementos["leitura"].config(
                text=f"{valor_formatado} {sensor['unidade']}".strip()
            )

            anomalia = leitura.get("anomalia", False)

            if anomalia:
                elementos["status"].config(
                    text="● Anomalia detectada",
                    fg=COR_VERMELHO
                )

            elif sensor["ativo"]:
                elementos["status"].config(
                    text="● Funcionando normalmente",
                    fg=COR_VERDE
                )

            else:
                elementos["status"].config(
                    text="● Sensor inativo",
                    fg=COR_VERMELHO
                )
