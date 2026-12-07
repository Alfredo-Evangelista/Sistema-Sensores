# SenseTrack

Aplicação em Python para monitoramento de sensores de temperatura, umidade e movimento. O sistema possui uma sala física, que recebe dados de um ESP8266, e uma sala simulada para demonstrar o funcionamento da aplicação sem depender de outro dispositivo.

## Organização do projeto

- `main.py`: inicializa a central, o servidor HTTP, a simulação e a interface.
- `servidor.py`: recebe as leituras do ESP8266 pela rota `POST /leituras`.
- `excecoes.py`: define a hierarquia de exceções específicas do SenseTrack.
- `sensores/`: classe abstrata `Sensor` e implementações de temperatura, umidade e movimento.
- `monitoramento/central.py`: coordena sensores, configurações, leituras, alertas e simulação.
- `monitoramento/sala.py`: representa cada ambiente e agrega os sensores associados.
- `interface/`: telas Tkinter do dashboard, sensores, histórico, alertas, configurações e localizações.
- `tests/`: testes automatizados de exceções, encapsulamento e métodos especiais.
- `configuracoes.json`: configurações persistidas da aplicação.
- `esp.txt`: código/instruções relacionados ao ESP8266.

## Execução

Requisitos: Python 3.10 ou superior. O projeto utiliza apenas a biblioteca padrão do Python.

1. Abra a pasta `SenseTrack` no VS Code.
2. Abra o terminal nessa pasta.
3. Execute:

   ```bash
   python main.py
   ```

O servidor HTTP é iniciado na porta `5000` e recebe as leituras em `/leituras`. A simulação da Sala 2 é executada em uma thread separada. Para encerrar a aplicação, feche a janela; a simulação é sinalizada para parar e sua thread é aguardada.

## Encapsulamento e métodos especiais

### Sensores

A classe-base `Sensor` mantém seu estado em atributos protegidos (`_id`, `_nome`, `_local`, `_unidade`, `_minimo`, `_maximo`, `_ativo` e `_ultima_leitura`). Propriedades controlam o acesso aos limites e ao estado ativo, validando os valores recebidos. `definir_limites()` atualiza mínimo e máximo em conjunto, evitando intervalos inconsistentes.

A classe também implementa:

- `__str__`: descrição legível do sensor.
- `__repr__`: representação útil para depuração.
- `__eq__`: compara sensores pelo identificador.
- `__lt__`: permite ordenar sensores pelo identificador.

As subclasses de temperatura e umidade encapsulam e validam a faixa usada para gerar valores simulados.

### Salas

`Sala` agrupa sensores por ambiente por meio de agregação: a sala mantém referências aos sensores, mas não controla a existência deles. A coleção é exposta como tupla para impedir alterações externas diretas. A classe implementa `__len__`, `__iter__`, `__contains__`, `__str__` e `__repr__`.

### Central de monitoramento

A `CentralMonitoramento` mantém seu estado interno em atributos protegidos. As configurações são disponibilizadas como visão somente para leitura; sensores, histórico e alertas também são expostos por propriedades que evitam a substituição direta das coleções internas. A central implementa `__len__`, `__str__` e `__repr__`.

## Tratamento de exceções

A hierarquia de exceções está definida em `excecoes.py`:

- `ErroSenseTrack`: classe-base dos erros conhecidos da aplicação.
- `ErroMonitoramento`: erros durante o monitoramento.
  - `SensorInativoError`: tentativa de leitura de sensor desativado.
  - `FalhaLeituraError`: falha ao obter ou converter uma leitura.
- `ErroConfiguracao`: valores ou horários de configuração inválidos.
- `ErroPersistencia`: falha ao carregar ou salvar o JSON de configurações.
- `ErroDadosRequisicao`: dados enviados pelo ESP8266 ausentes ou inválidos.

Os erros que encapsulam uma causa original utilizam `raise ... from erro`. O servidor diferencia erros de entrada, comunicação e falhas inesperadas; estas últimas são registradas com traceback. O processamento da requisição utiliza `except`, `else` e `finally`.

## Testes automatizados

Na pasta principal do projeto, execute:

```bash
python -m unittest discover -s tests -v
```

Os testes cobrem tratamento de exceções, agregação de sensores em salas, validação de propriedades, acesso somente para leitura e métodos especiais.
