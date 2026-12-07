from typing import Iterator


class Sala:
    """Agrupa sensores sem controlar o ciclo de vida deles (agregação)."""

    def __init__(self, nome: str):
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome da sala não pode ser vazio.")
        self._nome = nome.strip()
        self._sensores = []

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def sensores(self) -> tuple:
        """Fornece uma visão imutável dos sensores associados."""
        return tuple(self._sensores)

    def adicionar_sensor(self, sensor: object) -> None:
        if sensor is None:
            raise ValueError("Não é possível adicionar um sensor vazio.")
        if any(atual is sensor for atual in self._sensores):
            raise ValueError("Este sensor já pertence à sala.")
        self._sensores.append(sensor)

    def remover_sensor(self, sensor: object) -> None:
        for indice, atual in enumerate(self._sensores):
            if atual is sensor:
                del self._sensores[indice]
                return
        raise ValueError("O sensor não pertence a esta sala.")

    def possui_sensor(self, sensor: object) -> bool:
        return any(atual is sensor for atual in self._sensores)

    def __len__(self) -> int:
        return len(self._sensores)

    def __iter__(self) -> Iterator[object]:
        return iter(tuple(self._sensores))

    def __contains__(self, sensor: object) -> bool:
        return self.possui_sensor(sensor)

    def __str__(self) -> str:
        return f"{self.nome} - {len(self)} sensor(es)"

    def __repr__(self) -> str:
        return f"Sala(nome={self.nome!r}, quantidade_sensores={len(self)})"
