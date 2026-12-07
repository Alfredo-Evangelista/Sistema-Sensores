import tkinter
from tkinter import messagebox
from datetime import datetime
from excecoes import ErroConfiguracao, ErroPersistencia


class ConfiguracoesView(tkinter.Frame):
    def __init__(self, pai, central):
        super().__init__(pai, bg="#F1F5F9")
        self.central = central
        self.campos = {}
        self.criar_interface()

    def criar_interface(self):
        area_rolagem = tkinter.Frame(self, bg="#F1F5F9")
        area_rolagem.pack(fill="both", expand=True)

        self.canvas = tkinter.Canvas(
            area_rolagem,
            bg="#F1F5F9",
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
            bg="#F1F5F9"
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

        tkinter.Label(
            self.area_conteudo,
            text="Configurações",
            font=("Arial", 24, "bold"),
            fg="#1E293B",
            bg="#F1F5F9"
        ).pack(anchor="w", pady=(0, 20))

        configuracoes = self.central.configuracoes

        self.criar_sala(
            "Sala 1",
            configuracoes,
            [
                ("temperatura_minima", "Temperatura mínima (°C)"),
                ("temperatura_maxima", "Temperatura máxima (°C)"),
                ("umidade_minima", "Umidade mínima (%)"),
                ("umidade_maxima", "Umidade máxima (%)"),
                ("horario_movimento_inicio", "Horário inicial permitido (HH:MM)"),
                ("horario_movimento_fim", "Horário final permitido (HH:MM)")
            ],
            "intervalo_coleta_sala1",
            "Intervalo entre coletas (segundos)"
        )

        self.criar_sala(
            "Sala 2",
            configuracoes,
            [
                ("temperatura_ficticia_minima", "Temperatura mínima (°C)"),
                ("temperatura_ficticia_maxima", "Temperatura máxima (°C)"),
                ("umidade_ficticia_minima", "Umidade mínima (%)"),
                ("umidade_ficticia_maxima", "Umidade máxima (%)"),
                ("horario_movimento_ficticio_inicio", "Horário inicial permitido (HH:MM)"),
                ("horario_movimento_ficticio_fim", "Horário final permitido (HH:MM)")
            ],
            "intervalo_coleta_sala2",
            "Intervalo entre coletas (segundos)"
        )

        tkinter.Button(
            self.area_conteudo,
            text="Salvar configurações",
            font=("Arial", 11, "bold"),
            fg="white",
            bg="#16A34A",
            activebackground="#15803D",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=12,
            cursor="hand2",
            command=self.salvar
        ).pack(anchor="w", pady=20)

    def ativar_rolagem(self, evento):
        self.canvas.bind_all("<MouseWheel>", self.rolar_tela)

    def desativar_rolagem(self, evento):
        self.canvas.unbind_all("<MouseWheel>")

    def rolar_tela(self, evento):
        self.canvas.yview_scroll(
            int(-1 * (evento.delta / 120)),
            "units"
        )

    def criar_sala(
        self,
        titulo,
        configuracoes,
        campos_sensores,
        chave_intervalo,
        descricao_intervalo
    ):
        sala = tkinter.Frame(
            self.area_conteudo,
            bg="white",
            padx=25,
            pady=20,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        sala.pack(fill="x", pady=(0, 18))

        tkinter.Label(
            sala,
            text=titulo,
            font=("Arial", 17, "bold"),
            fg="#1E293B",
            bg="white"
        ).pack(anchor="w", pady=(0, 15))

        conteudo = tkinter.Frame(sala, bg="white")
        conteudo.pack(fill="x")
        conteudo.grid_columnconfigure(0, weight=1)
        conteudo.grid_columnconfigure(1, weight=1)

        secoes = [
            ("Temperatura", campos_sensores[0:2]),
            ("Umidade", campos_sensores[2:4]),
            ("Movimento", campos_sensores[4:6])
        ]

        for indice, (nome, campos) in enumerate(secoes):
            linha = indice // 2
            coluna = indice % 2
            secao = tkinter.Frame(conteudo, bg="white")
            secao.grid(
                row=linha,
                column=coluna,
                sticky="nsew",
                padx=(0, 20),
                pady=(0, 14)
            )

            tkinter.Label(
                secao,
                text=nome,
                font=("Arial", 12, "bold"),
                fg="#334155",
                bg="white"
            ).pack(anchor="w", pady=(0, 8))

            for chave, descricao in campos:
                self.criar_campo(secao, chave, descricao, configuracoes)

        monitoramento = tkinter.Frame(sala, bg="white")
        monitoramento.pack(fill="x", pady=(4, 0))

        tkinter.Frame(
            monitoramento,
            bg="#E2E8F0",
            height=1
        ).pack(fill="x", pady=(0, 12))

        tkinter.Label(
            monitoramento,
            text="Monitoramento",
            font=("Arial", 12, "bold"),
            fg="#334155",
            bg="white"
        ).pack(anchor="w", pady=(0, 8))

        self.criar_campo(
            monitoramento,
            chave_intervalo,
            descricao_intervalo,
            configuracoes
        )

    def criar_campo(self, pai, chave, descricao, configuracoes):
        linha = tkinter.Frame(pai, bg="white")
        linha.pack(fill="x", pady=4)

        tkinter.Label(
            linha,
            text=descricao,
            font=("Arial", 10),
            fg="#475569",
            bg="white",
            anchor="w"
        ).pack(side="left", padx=(0, 10))

        entrada = tkinter.Entry(
            linha,
            font=("Arial", 10),
            width=12,
            relief="solid",
            bd=1
        )
        entrada.pack(side="right")
        entrada.insert(0, str(configuracoes[chave]))
        self.campos[chave] = entrada

    def salvar(self):
        try:
            # Sala 1
            temperatura_minima = self.ler_numero("temperatura_minima")
            temperatura_maxima = self.ler_numero("temperatura_maxima")
            umidade_minima = self.ler_numero("umidade_minima")
            umidade_maxima = self.ler_numero("umidade_maxima")
            horario_inicio = self.campos["horario_movimento_inicio"].get().strip()
            horario_fim = self.campos["horario_movimento_fim"].get().strip()
            intervalo_sala1 = self.ler_intervalo("intervalo_coleta_sala1")

            # Sala 2
            temperatura_ficticia_minima = self.ler_numero("temperatura_ficticia_minima")
            temperatura_ficticia_maxima = self.ler_numero("temperatura_ficticia_maxima")
            umidade_ficticia_minima = self.ler_numero("umidade_ficticia_minima")
            umidade_ficticia_maxima = self.ler_numero("umidade_ficticia_maxima")
            horario_ficticio_inicio = self.campos[
                "horario_movimento_ficticio_inicio"
            ].get().strip()
            horario_ficticio_fim = self.campos[
                "horario_movimento_ficticio_fim"
            ].get().strip()
            intervalo_sala2 = self.ler_intervalo("intervalo_coleta_sala2")

            if temperatura_minima >= temperatura_maxima:
                raise ValueError(
                    "Na Sala 1, a temperatura mínima deve ser menor que a máxima."
                )
            if umidade_minima >= umidade_maxima:
                raise ValueError(
                    "Na Sala 1, a umidade mínima deve ser menor que a máxima."
                )
            if temperatura_ficticia_minima >= temperatura_ficticia_maxima:
                raise ValueError(
                    "Na Sala 2, a temperatura mínima deve ser menor que a máxima."
                )
            if umidade_ficticia_minima >= umidade_ficticia_maxima:
                raise ValueError(
                    "Na Sala 2, a umidade mínima deve ser menor que a máxima."
                )

            datetime.strptime(horario_inicio, "%H:%M")
            datetime.strptime(horario_fim, "%H:%M")
            datetime.strptime(horario_ficticio_inicio, "%H:%M")
            datetime.strptime(horario_ficticio_fim, "%H:%M")

            self.central.atualizar_configuracoes(
                temperatura_minima,
                temperatura_maxima,
                umidade_minima,
                umidade_maxima,
                horario_inicio,
                horario_fim,
                intervalo_sala1
            )

            self.central.atualizar_configuracoes_ficticias(
                temperatura_ficticia_minima,
                temperatura_ficticia_maxima,
                umidade_ficticia_minima,
                umidade_ficticia_maxima,
                horario_ficticio_inicio,
                horario_ficticio_fim,
                intervalo_sala2
            )

            messagebox.showinfo(
                "Configurações",
                "Configurações salvas com sucesso!"
            )

        except (ValueError, ErroConfiguracao) as erro:
            messagebox.showerror(
                "Erro nas configurações",
                str(erro)
            )
        except (OSError, ErroPersistencia) as erro:
            messagebox.showerror(
                "Erro ao salvar",
                f"Não foi possível salvar as configurações:\n{erro}"
            )

    def ler_numero(self, chave):
        return float(self.campos[chave].get().replace(",", "."))

    def ler_intervalo(self, chave):
        intervalo = int(self.campos[chave].get())
        if intervalo <= 0:
            raise ValueError("Os intervalos de coleta devem ser maiores que zero.")
        return intervalo
