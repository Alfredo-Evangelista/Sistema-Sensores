
import sys
from pathlib import Path

# Obtém a pasta principal do projeto
PASTA_PROJETO = Path(__file__).resolve().parent.parent

# Adiciona a pasta principal ao caminho de importação
if str(PASTA_PROJETO) not in sys.path:
    sys.path.insert(0, str(PASTA_PROJETO))
