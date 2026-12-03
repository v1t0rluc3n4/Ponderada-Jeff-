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

Validação local em 03/12/2026 (Windows, Python 3.12.14, PyTorch 2.15.0): **23 testes aprovados**, incluindo o aprendizado de um abM pequeno e três testes do executor. `pip check` não encontrou dependências incompatíveis, e `nbformat.validate` validou as 26 células do notebook.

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

O caderno HTML fornecido diverge deste starter: pede três seeds, entrada escalar e token de leitura separado. É necessário confirmar a versão correspondente antes de preencher seus campos. O HTML também contém uma declaração de preenchimento sem IA generativa; não se deve assinar uma declaração que não corresponda ao processo realizado.

## Checklist antes da entrega

- [x] Todos os testes aprovados (23 testes).
- [x] Notebook executado e salvo com todas as saídas.
- [x] `resultados.json` gerado pela execução e conferido.
- [ ] Caderno correspondente ao starter conferido e exportado como `caderno.pdf`.
- [ ] Repositório GitHub publicado com os arquivos exigidos.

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
