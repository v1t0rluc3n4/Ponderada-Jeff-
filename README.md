# Ponderada: um Transformer para o abM

**Nome:** Vitor Lopes Lucena  
**Matrícula:** A2025.1A.0278

## Variante

A função original `abm.variante` extrai 202510278: gap 5, k = 2 (a e b), semente 509672. As sequências têm 16 posições no experimento principal e 40 no experimento longo.

## Instalação e testes

```sh
python -m pip install -r requirements.txt
python -m pytest testes -q
```

## Executar os experimentos

```sh
python -m jupyter notebook ponderada.ipynb
```

Execute todas as células em ordem e salve o notebook com as saídas. A matrícula já está configurada. Os hiperparâmetros e as sementes do starter foram preservados. A última célula grava `resultados.json`.

## Implementação

- Codificação senoidal com seno nas dimensões pares e cosseno nas ímpares.
- Atenção com projeções Q/K/V, separação de cabeças, produto escalado, softmax e projeção de saída.
- Encoder com pré-normalização e duas conexões residuais.
- Maioria ignorando M e desempate pelo menor id.
- Trocas independentes no alvo e no controle, sem modificar os dados originais.

Somente os cinco TODO foram implementados nos módulos. `abm.py` e os testes originais foram preservados.

## Estado de validação

Validação local em 03/12/2026 (Windows, Python 3.12.14, PyTorch 2.15.0): **31 testes aprovados**, incluindo o aprendizado de um abM pequeno, três testes do executor e oito verificações da adaptação complementar. `pip check` não encontrou dependências incompatíveis, e `nbformat.validate` validou os dois notebooks.

O notebook completo foi executado em CPU em 2,5 minutos. As 14 células de código
foram executadas em ordem, sem erros, e salvas com suas saídas e o gráfico de
atenção. Os códigos das células, hiperparâmetros e sementes foram preservados.
Os 57 valores de resultados impressos na última célula foram conferidos contra
`resultados.json` e coincidem.

## Resultados desta execução

| Experimento | Acurácia |
| --- | ---: |
| Transformer completo, 16 símbolos | 100% |
| Sem posição | 61% |
| Regra da maioria, 16 símbolos | 61% |
| Treino restrito: teste em posições vistas | 100% |
| Treino restrito: teste em posições não vistas | 50,45% |
| Transformer, 40 símbolos | 100% |
| RNN simples, 40 símbolos | 48,45% |
| LSTM, 40 símbolos | 100% |

No teste de troca, o Transformer completo seguiu a alteração do alvo em 100%
das sequências e mudou a resposta em 0% das alterações do controle. Sem posição,
as previsões coincidiram integralmente com a regra da maioria. O desempenho nas
posições não vistas ficou próximo do acaso (50%): o acerto no teste principal
não implica generalização para novas posições. As faixas de distância sem
amostras aparecem como `null` no JSON, não como acurácia zero.

O caderno HTML fornecido diverge deste starter. Para preencher seus campos, foi
implementada uma adaptação complementar, descrita abaixo. O original foi
preservado em `caderno_base.html`; o HTML preenchido informa a assistência de IA,
sem declarar preenchimento independente.

### Diferenças verificadas entre os materiais

| Item | Caderno HTML fornecido | Notebook e código do ZIP |
| --- | --- | --- |
| Posição da resposta | Token de leitura acrescentado ao final | Vetor na posição do M, sem token adicional |
| Contagem das posições | Exemplos didáticos contam a partir de 1 | Índices dos experimentos contam a partir de 0 |
| Repetições | Três seeds por configuração | Uma inicialização por configuração, com offsets diferentes |
| Posição | Descreve posições sorteadas | Codificação senoidal determinística |
| Teste sem repetição | Solicita acurácia excluindo sequências presentes no treino | Mede a fração repetida; acurácias usam o teste completo |
| Atenção | Consulta do token de leitura | Consulta do M |
| Troca de outra letra | Solicita alteração de outra letra | Altera uma posição de controle vizinha do alvo |
| Distância na RNN | Divide exemplos em duas metades, perto e longe | Agrupa por intervalos fixos de distância |
| Entrada escalar | Solicita três execuções com projeção de um número | Usa embedding; não contém esse experimento |

Essas diferenças envolvem arquitetura e protocolo experimental. Os campos do
caderno usam `resultados_caderno.json`, não os números do experimento original
em `resultados.json`.

### Adaptação complementar do caderno

`modelo_caderno.py` reutiliza os blocos de atenção implementados do zero, acrescenta
um token de leitura e lê a saída nessa posição. A codificação posicional contém
vetores fixos sorteados de N(0,1). A versão escalar projeta os ids acrescidos de 1
por uma camada afim; para k=2, a/b/M/leitura entram como 1/2/3/4.

`experimentos_caderno.py` executa três seeds (0, 1 e 2), mantendo os dados da
matrícula, 30 épocas, Adam com lr=0,003 e lotes de 128. As seeds inicializam os
pesos e o embaralhamento; os conjuntos de dados são os mesmos entre execuções.
O Transformer tem d=32, duas cabeças, dois blocos e FF=64; a RNN usa embedding 32
e estado oculto 96. As capacidades não são idênticas, portanto os resultados não
isolam o efeito da arquitetura.

O teste sem repetição exclui as sequências de teste idênticas às de treino. Para
a RNN longa, os exemplos são ordenados pela distância do alvo ao token de leitura
e separados em duas metades; empates conservam a ordem original. O teste de troca
mede separadamente mudança da previsão e acerto do novo símbolo; o controle é
o vizinho do alvo. O experimento de posições restritas usa a seed 0.

O HTML não fornece todas as especificações do starter correspondente. Assim,
esta é uma adaptação documentada para completar os experimentos, não uma alegação
de reprodução exata desse starter ausente. Os exemplos didáticos do caderno
mantêm as variantes e tabelas fornecidas; os quadros do aluno usam a matrícula.

Para reproduzir:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-caderno.txt
.\.venv\Scripts\python.exe experimentos_caderno.py
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace caderno_experimentos.ipynb
.\.venv\Scripts\python.exe preencher_caderno.py
.\.venv\Scripts\python.exe exportar_caderno.py
```

A exportação usa Microsoft Edge instalado; para Google Chrome, use
`exportar_caderno.py --canal chrome`. O notebook complementar apresenta o JSON
da execução real; sua opção `REEXECUTAR = True` repete os treinamentos. O HTML é
editável e guarda revisões no navegador. Os valores iniciais são identificados
como pré-carregados com IA; não são gerados registros fictícios de digitação.

As 22 execuções complementares terminaram em 7,55 minutos. O HTML contém 147
respostas curtas e 10 respostas abertas preenchidas; o PDF tem seis páginas de
atividade e uma de registro de revisão. Todas as páginas foram inspecionadas
visualmente. O JSON integral foi conferido contra a saída do notebook complementar.

| Experimento complementar | Seed 0 | Seed 1 | Seed 2 |
| --- | ---: | ---: | ---: |
| Transformer completo, teste inédito | 100% | 100% | 100% |
| RNN, teste inédito | 100% | 100% | 100% |
| Transformer, entrada escalar | 84,7% | 100% | 81,4% |
| Transformer, 40 símbolos | 59,15% | 99,9% | 87,25% |
| RNN, 40 símbolos | 47,6% | 49,75% | 49,95% |

O desempenho varia entre seeds, especialmente nas sequências longas. Esses
resultados não substituem os do protocolo original e não devem ser misturados.


## Execução automática

Com Python instalado, na pasta do projeto:

```sh
python executar.py
```

O script para se a instalação, os testes ou a execução falharem. Os dois limites de threads são ajustes de recursos de CPU, não alterações dos hiperparâmetros do modelo.

## Ambiente isolado e execução por etapas

Crie um ambiente local com Python 3.12 e instale as dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para reproduzir as versões utilizadas nesta execução em Windows com Python 3.12,
use `requirements-lock.txt` no lugar de `requirements.txt`.

Não é necessário ativar o ambiente. Para executar somente os testes:

```powershell
.\.venv\Scripts\python.exe executar.py --sem-instalar --somente-testes
```

Para executar os testes e depois todos os experimentos:

```powershell
.\.venv\Scripts\python.exe executar.py --sem-instalar
```

O executor usa o mesmo Python com que foi iniciado e resolve os arquivos pela
pasta do projeto, mesmo quando chamado de outro diretório. Uma falha nos testes
interrompe o fluxo antes dos experimentos. Importar `executar` não instala pacotes
nem inicia treinamentos. A pasta `.venv` não deve ser versionada.

O notebook é executado diretamente com `python -m nbconvert`, sem depender do
lançador executável do Jupyter. Em ambientes com escrita restrita à pasta do
projeto, configure os diretórios temporários antes da execução:

```powershell
$env:JUPYTER_CONFIG_DIR = Join-Path (Get-Location) '.venv\jupyter-config'
$env:JUPYTER_RUNTIME_DIR = Join-Path (Get-Location) '.venv\jupyter-runtime'
$env:IPYTHONDIR = Join-Path (Get-Location) '.venv\ipython'
.\.venv\Scripts\python.exe executar.py --sem-instalar
```
