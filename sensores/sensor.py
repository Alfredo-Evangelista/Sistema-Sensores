from abc import ABC, abstractmethod
from datetime import datetime
from math import isfinite
from excecoes import SensorInativoError, FalhaLeituraError


class Sensor(ABC):
    """Classe-base dos sensores, com estado encapsulado e validado."""

    def __init__(self, sensor_id, nome, local, unidade, minimo, maximo):
        if not isinstance(sensor_id, str) or not sensor_id.strip():
            raise ValueError("O identificador do sensor é obrigatório.")
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do sensor é obrigatório.")
        if not isinstance(local, str) or not local.strip():
            raise ValueError("O local do sensor é obrigatório.")
        if not isinstance(unidade, str):
            raise TypeError("A unidade do sensor deve ser um texto.")

        self._id = sensor_id.strip()
        self._nome = nome.strip()
        self._local = local.strip()
        self._unidade = unidade
        self._minimo = self._validar_limite(minimo, "mínimo")
        self._maximo = self._validar_limite(maximo, "máximo")
        if self._minimo >= self._maximo:
            raise ValueError("O limite mínimo deve ser menor que o máximo.")
        self._ativo = True
        self._ultima_leitura = None

    @staticmethod
    def _validar_limite(valor, nome):
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise TypeError(f"O limite {nome} deve ser numérico.")
        if not isfinite(float(valor)):
            raise ValueError(f"O limite {nome} deve ser finito.")
        return float(valor)

    @property
    def id(self):
        return self._id

    @property
    def nome(self):
        return self._nome

    @property
    def local(self):
        return self._local

    @property
    def unidade(self):
        return self._unidade

    @property
    def minimo(self):
        return self._minimo

    @minimo.setter
    def minimo(self, valor):
        valor = self._validar_limite(valor, "mínimo")
        if valor >= self._maximo:
            raise ValueError("O limite mínimo deve ser menor que o máximo.")
        self._minimo = valor

    @property
    def maximo(self):
        return self._maximo

    @maximo.setter
    def maximo(self, valor):
        valor = self._validar_limite(valor, "máximo")
        if valor <= self._minimo:
            raise ValueError("O limite máximo deve ser maior que o mínimo.")
        self._maximo = valor

    def definir_limites(self, minimo, maximo):
        """Atualiza os dois limites em conjunto, validando o intervalo."""
        novo_minimo = self._validar_limite(minimo, "mínimo")
        novo_maximo = self._validar_limite(maximo, "máximo")
        if novo_minimo >= novo_maximo:
            raise ValueError("O limite mínimo deve ser menor que o máximo.")
        self._minimo = novo_minimo
        self._maximo = novo_maximo

    @property
    def ativo(self):
        return self._ativo

    @ativo.setter
    def ativo(self, valor):
        if not isinstance(valor, bool):
            raise TypeError("O estado do sensor deve ser True ou False.")
        self._ativo = valor

    @property
    def ultima_leitura(self):
        return self._ultima_leitura

    @ultima_leitura.setter
    def ultima_leitura(self, valor):
        if valor is not None and not isinstance(valor, dict):
            raise TypeError("A última leitura deve ser um dicionário ou None.")
        self._ultima_leitura = valor

    @property
    def tipo(self):
        return self.__class__.__name__.replace("Sensor", "").lower()

    @abstractmethod
    def ler(self):
        """Obtém uma medição bruta do sensor concreto."""
        raise NotImplementedError

    def coletar(self):
        if not self.ativo:
            raise SensorInativoError(f"O sensor {self.nome} está desativado.")

        try:
            valor = self.ler()
            if not isinstance(valor, bool):
                valor = float(valor)
        except (TypeError, ValueError, OverflowError) as erro:
            raise FalhaLeituraError(
                f"Não foi possível converter a leitura do sensor {self.nome}."
            ) from erro
        except Exception as erro:
            raise FalhaLeituraError(
                f"Falha inesperada ao ler o sensor {self.nome}: {erro}"
            ) from erro

        leitura = {
            "sensor_id": self.id,
            "sensor": self.nome,
            "local": self.local,
            "tipo": self.tipo,
            "valor": valor,
            "unidade": self.unidade,
            "timestamp": datetime.now()
        }
        self.ultima_leitura = leitura
        return leitura

    def dados_publicos(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "tipo": self.tipo,
            "local": self.local,
            "unidade": self.unidade,
            "ativo": self.ativo,
            "minimo": self.minimo,
            "maximo": self.maximo,
            "ultima_leitura": self.ultima_leitura
        }

    def __str__(self):
        estado = "ativo" if self.ativo else "inativo"
        return f"{self.nome} ({self.local}) - {estado}"

    def __repr__(self):
        return (
            f"{self.__class__.__name__}(sensor_id={self.id!r}, "
            f"nome={self.nome!r}, local={self.local!r})"
        )

    def __eq__(self, outro):
        if not isinstance(outro, Sensor):
            return NotImplemented
        return self.id == outro.id

    def __lt__(self, outro):
        if not isinstance(outro, Sensor):
            return NotImplemented
        return self.id < outro.id
