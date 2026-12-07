import tkinter

from .componentes import (
    COR_FUNDO,
    COR_CARD,
    COR_TEXTO,
    COR_SECUNDARIA,
    COR_VERMELHO,
    COR_VERDE
)


class AlertasView(tkinter.Frame):
    def __init__(self, pai, central):
        super().__init__(pai, bg=COR_FUNDO)

        self.central = central
        self.cards_alertas = {}

        titulo = tkinter.Label(
            self,
            text="Alertas",
            font=("Arial", 22, "bold"),
            bg=COR_FUNDO,
            fg=COR_TEXTO
        )
        titulo.pack(
            anchor="w",
            padx=20,
            pady=(15, 10)
        )

        container = tkinter.Frame(
            self,
            bg=COR_FUNDO
        )
        container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.canvas = tkinter.Canvas(
            container,
            bg=COR_FUNDO,
            highlightthickness=0
        )

        scrollbar = tkinter.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.lista_alertas = tkinter.Frame(
            self.canvas,
            bg=COR_FUNDO
        )

        self.id_janela = self.canvas.create_window(
            (0, 0),
            window=self.lista_alertas,
            anchor="nw"
        )

        self.lista_alertas.bind(
            "<Configure>",
            self._atualizar_area_rolagem
        )

        self.canvas.bind(
            "<Configure>",
            self._ajustar_largura
        )

        self.canvas.bind(
            "<Enter>",
            self._ativar_rolagem
        )

        self.canvas.bind(
            "<Leave>",
            self._desativar_rolagem
        )

        self.label_vazio = tkinter.Label(
            self.lista_alertas,
            text="Nenhuma anomalia detectada.",
            font=("Arial", 12),
            bg=COR_FUNDO,
            fg=COR_SECUNDARIA
        )

        self.label_vazio.pack(pady=30)

    # ---------------------------------------------------------
    # ROLAGEM
    # ---------------------------------------------------------

    def _atualizar_area_rolagem(self, evento=None):
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def _ajustar_largura(self, evento):
        self.canvas.itemconfigure(
            self.id_janela,
            width=evento.width
        )

    def _ativar_rolagem(self, evento=None):
        self.canvas.bind_all(
            "<MouseWheel>",
            self._rolar_mouse
        )

        self.canvas.bind_all(
            "<Button-4>",
            self._rolar_linux
        )

        self.canvas.bind_all(
            "<Button-5>",
            self._rolar_linux
        )

    def _desativar_rolagem(self, evento=None):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _rolar_mouse(self, evento):
        self.canvas.yview_scroll(
            int(-1 * (evento.delta / 120)),
            "units"
        )

    def _rolar_linux(self, evento):
        if evento.num == 4:
            self.canvas.yview_scroll(-1, "units")

        elif evento.num == 5:
            self.canvas.yview_scroll(1, "units")

    # ---------------------------------------------------------
    # FORMATAÇÃO
    # ---------------------------------------------------------

    def formatar_horario(self, timestamp):
        if timestamp is None:
            return "--:--:--"

        if isinstance(timestamp, str):
            from datetime import datetime

            try:
                timestamp = datetime.fromisoformat(timestamp)

            except ValueError:
                return str(timestamp)

        return timestamp.strftime("%H:%M:%S")

    def formatar_valor(self, alerta):
        valor = alerta.get("valor")
        tipo = alerta.get("tipo")
        unidade = alerta.get("unidade", "")

        if tipo == "movimento":
            return "Movimento detectado"

        return f"{valor} {unidade}".strip()

    def _chave_alerta(self, alerta, indice):
        sensor_id = alerta.get(
            "sensor_id",
            alerta.get("sensor", "sensor")
        )

        timestamp = alerta.get("timestamp")

        if timestamp is not None:
            return f"{sensor_id}|{timestamp}"

        return f"{sensor_id}|sem_timestamp|{indice}"

    def _atualizar_label(self, label, texto, cor=None):
        configuracoes = {
            "text": texto
        }

        if cor is not None:
            configuracoes["fg"] = cor

        if any(
            label.cget(chave) != valor
            for chave, valor in configuracoes.items()
        ):
            label.configure(**configuracoes)

    # ---------------------------------------------------------
    # CONFIRMAÇÃO DE MOVIMENTO
    # ---------------------------------------------------------

    def confirmar_alerta(self, sensor_id):
        confirmado = self.central.confirmar_alerta(
            sensor_id
        )

        if confirmado:
            self.atualizar()

    # ---------------------------------------------------------
    # ORGANIZAÇÃO DOS CARDS
    # ---------------------------------------------------------

    def reorganizar_cards(self):
        cards = [
            item["card"]
            for item in self.cards_alertas.values()
            if item["card"].winfo_exists()
        ]

        # Esconde temporariamente o texto de lista vazia.
        self.label_vazio.pack_forget()

        # Retira os cards da ordem atual.
        for widget in cards:
            widget.pack_forget()

        # Reinsere do mais recente para o mais antigo.
        for widget in reversed(cards):
            widget.pack(
                fill="x",
                padx=8,
                pady=7
            )

    # ---------------------------------------------------------
    # CRIAÇÃO DOS CARDS
    # ---------------------------------------------------------

    def criar_card_alerta(self, alerta, chave):
        tipo = alerta.get("tipo")

        card = tkinter.Frame(
            self.lista_alertas,
            bg=COR_CARD,
            highlightbackground=COR_SECUNDARIA,
            highlightthickness=1
        )

        conteudo = tkinter.Frame(
            card,
            bg=COR_CARD
        )

        conteudo.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=12
        )

        label_titulo = tkinter.Label(
            conteudo,
            font=("Arial", 13, "bold"),
            bg=COR_CARD,
            fg=COR_VERMELHO,
            anchor="w"
        )

        label_titulo.pack(fill="x")

        label_sensor = tkinter.Label(
            conteudo,
            font=("Arial", 11, "bold"),
            bg=COR_CARD,
            fg=COR_TEXTO,
            anchor="w"
        )

        label_sensor.pack(
            fill="x",
            pady=(8, 2)
        )

        label_valor = tkinter.Label(
            conteudo,
            font=("Arial", 10),
            bg=COR_CARD,
            fg=COR_SECUNDARIA,
            anchor="w"
        )

        label_valor.pack(fill="x")

        label_horario = tkinter.Label(
            conteudo,
            font=("Arial", 10),
            bg=COR_CARD,
            fg=COR_SECUNDARIA,
            anchor="w"
        )

        label_horario.pack(
            fill="x",
            pady=(2, 8)
        )

        label_acao = tkinter.Label(
            conteudo,
            font=("Arial", 11, "bold"),
            bg=COR_CARD,
            fg=COR_TEXTO,
            anchor="w",
            wraplength=750,
            justify="left"
        )

        label_acao.pack(
            fill="x",
            pady=(2, 8)
        )

        label_status = tkinter.Label(
            conteudo,
            font=("Arial", 10, "bold"),
            bg=COR_CARD,
            anchor="w"
        )

        label_status.pack(
            fill="x",
            pady=(0, 8)
        )

        botao_confirmar = None

        if tipo == "movimento":
            botao_confirmar = tkinter.Button(
                conteudo,
                text="Confirmar alerta",
                font=("Arial", 10, "bold"),
                bg=COR_VERDE,
                fg="white",
                activebackground=COR_VERDE,
                activeforeground="white",
                relief="flat",
                cursor="hand2",
                padx=12,
                pady=7,
                command=lambda sid=alerta.get("sensor_id"): (
                    self.confirmar_alerta(sid)
                )
            )

        self.cards_alertas[chave] = {
            "card": card,
            "titulo": label_titulo,
            "sensor": label_sensor,
            "valor": label_valor,
            "horario": label_horario,
            "acao": label_acao,
            "status": label_status,
            "botao": botao_confirmar,
            "botao_visivel": False
        }

        self.atualizar_card_alerta(
            alerta,
            chave
        )

        self.reorganizar_cards()

    # ---------------------------------------------------------
    # ATUALIZAÇÃO DOS CARDS
    # ---------------------------------------------------------

    def atualizar_card_alerta(self, alerta, chave):
        componentes = self.cards_alertas[chave]

        sensor = alerta.get("sensor", "Sensor")
        local = alerta.get(
            "local",
            "Local não informado"
        )

        tipo = alerta.get("tipo")

        horario = self.formatar_horario(
            alerta.get("timestamp")
        )

        valor = self.formatar_valor(alerta)

        self._atualizar_label(
            componentes["titulo"],
            alerta.get(
                "mensagem",
                "Anomalia detectada"
            ),
            COR_VERMELHO
        )

        self._atualizar_label(
            componentes["sensor"],
            f"{sensor} - {local}"
        )

        self._atualizar_label(
            componentes["valor"],
            f"Valor registrado: {valor}"
        )

        self._atualizar_label(
            componentes["horario"],
            f"Horário do alerta: {horario}"
        )

        self._atualizar_label(
            componentes["acao"],
            f"Ação: {alerta.get('acao', 'Ação simulada')}"
        )

        if tipo == "movimento":

            if alerta.get("confirmado"):
                horario_confirmacao = self.formatar_horario(
                    alerta.get("confirmado_em")
                )

                texto_status = (
                    f"Alerta confirmado às {horario_confirmacao}"
                )

                cor_status = COR_VERDE
                botao_visivel = False

            elif alerta.get("ativo"):
                texto_status = (
                    "Movimento detectado. "
                    "Aguardando confirmação."
                )

                cor_status = COR_VERMELHO
                botao_visivel = True

            else:
                texto_status = (
                    "Movimento cessou, mas o alerta "
                    "ainda aguarda confirmação."
                )

                cor_status = COR_VERMELHO
                botao_visivel = True

            if componentes["botao"] is not None:

                if (
                    botao_visivel
                    and not componentes["botao_visivel"]
                ):
                    componentes["botao"].pack(
                        anchor="w",
                        pady=(3, 0)
                    )

                    componentes["botao_visivel"] = True

                elif (
                    not botao_visivel
                    and componentes["botao_visivel"]
                ):
                    componentes["botao"].pack_forget()
                    componentes["botao_visivel"] = False

        else:
            if alerta.get("ativo"):
                texto_status = "Ação em andamento"
                cor_status = COR_VERMELHO

            else:
                horario_normalizacao = self.formatar_horario(
                    alerta.get("normalizado_em")
                )

                texto_status = (
                    "Situação normalizada às "
                    f"{horario_normalizacao}"
                )

                cor_status = COR_VERDE

        self._atualizar_label(
            componentes["status"],
            texto_status,
            cor_status
        )

        cor_borda = (
            COR_VERMELHO
            if alerta.get("ativo")
            or (
                tipo == "movimento"
                and not alerta.get("confirmado")
            )
            else COR_SECUNDARIA
        )

        if (
            componentes["card"].cget("highlightbackground")
            != cor_borda
        ):
            componentes["card"].configure(
                highlightbackground=cor_borda
            )

    # ---------------------------------------------------------
    # ATUALIZAÇÃO DA TELA
    # ---------------------------------------------------------

    def atualizar(self):
        alertas = self.central.obter_alertas()

        chaves_atuais = set()

        for indice, alerta in enumerate(alertas):
            chave = self._chave_alerta(
                alerta,
                indice
            )

            chaves_atuais.add(chave)

            if chave not in self.cards_alertas:
                self.criar_card_alerta(
                    alerta,
                    chave
                )

            else:
                self.atualizar_card_alerta(
                    alerta,
                    chave
                )

        # Remove somente cards que não existem mais na central.
        for chave in list(self.cards_alertas):
            if chave not in chaves_atuais:
                self.cards_alertas[chave]["card"].destroy()
                del self.cards_alertas[chave]

        if not alertas:
            if not self.label_vazio.winfo_manager():
                self.label_vazio.pack(pady=30)

        else:
            if self.label_vazio.winfo_manager():
                self.label_vazio.pack_forget()

        self.lista_alertas.update_idletasks()

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )
