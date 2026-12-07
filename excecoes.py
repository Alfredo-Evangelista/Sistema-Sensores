"""Exceções específicas utilizadas pelo SenseTrack."""


class ErroSenseTrack(Exception):
    """Classe-base para erros conhecidos da aplicação."""


class ErroMonitoramento(ErroSenseTrack):
    """Erro ocorrido durante a coleta ou o monitoramento."""


class SensorInativoError(ErroMonitoramento):
    """Tentativa de leitura de um sensor desativado."""


class FalhaLeituraError(ErroMonitoramento):
    """Falha ao obter, converter ou validar uma leitura."""


class ErroConfiguracao(ErroSenseTrack):
    """Configuração ausente, inválida ou inconsistente."""


class ErroPersistencia(ErroSenseTrack):
    """Falha ao ler ou gravar dados persistidos."""


class ErroDadosRequisicao(ErroSenseTrack):
    """Dados recebidos pela API estão ausentes ou são inválidos."""
