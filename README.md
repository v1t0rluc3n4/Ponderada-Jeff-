# Ponderada: um Transformer para o abM

**Nome:** Vitor Lopes Lucena  
**Matrícula:** A2025.1A.0278

A função original `abm.variante` calcula matrícula numérica 202510278, gap 5,
k=2 (a/b) e semente 509672. O experimento principal usa sequências de 16 posições;
o longo usa 40. A resposta do Transformer é lida na posição do M.

## Entrega principal

- `modelo.py` e `analise.py`: os cinco TODO implementados, com as interfaces preservadas.
- `abm.py` e os testes fornecidos: idênticos ao ZIP recebido.
- `ponderada.ipynb`: código original, 14 células de código executadas em ordem,
  saídas e mapas de atenção salvos.
- `resultados.json`: produzido pela última célula dessa execução.
- `caderno.html` e `caderno.pdf`: formulário ajustado de 04/12/2026, cujos quadros usam
  exclusivamente `resultados.json`. O PDF contém seis páginas de atividade e o registro.
- `evidencias/`: auditoria, resultados dos testes e verificação em ambiente novo.

O novo ZIP trouxe `caderno-ajustado.html`, revisto em 04/12/2026 para este starter:
leitura no M, uma execução por condição, k definido pela matrícula e extensão
escalar apenas teórica. Essa versão substitui a adaptação anterior. Foram
preservados os enunciados, quadros e 34 identificadores `nb:` usados na correção.
A incompatibilidade técnica entre formulário e notebook foi resolvida com o
material atualizado. `evidencias/caderno-referencia.json` registra a origem e os
hashes do arquivo recebido, além dos ajustes editoriais nos avisos de preenchimento.

## Instalação e testes

Recomendado: Python 3.12. Na raiz do repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest testes -q
```

Com o ambiente ativado, o comando equivalente é `python -m pytest testes -q`.
Em Linux/macOS, use `.venv/bin/python` no lugar de `.\.venv\Scripts\python.exe`.
`requirements-lock.txt` registra as versões do ambiente Windows utilizado, incluindo
ferramentas opcionais de exportação. A instalação básica exige apenas `requirements.txt`.

Foram aprovados **35 testes: 20 fornecidos no ZIP e 15 adicionais**, sem falhas ou
testes ignorados. O checklist recebido menciona 21 testes fornecidos, mas os dois
arquivos originais contêm 20; nenhum teste foi retirado ou reclassificado como original.
O teste de aprendizado exige acurácia superior a 90% e passou.

`evidencias/testes.xml` registra a execução local. `evidencias/testes-ambiente-limpo.xml`,
`evidencias/ambiente-limpo.txt` e `evidencias/dependencias-ambiente-limpo.txt` registram
os testes em um ambiente novo, instalado somente com `requirements.txt`.

## Executar o notebook

```powershell
.\.venv\Scripts\python.exe -m notebook ponderada.ipynb
```

Use **Restart Kernel and Run All**, sem alterar matrícula, hiperparâmetros ou
offsets de sementes, e salve o notebook. Para executar automaticamente:

```powershell
.\.venv\Scripts\python.exe executar.py --sem-instalar
```

Sem `--sem-instalar`, o executor instala as dependências antes dos testes. Com
`--somente-testes`, não inicia os experimentos. Qualquer falha de instalação,
testes ou execução interrompe o fluxo. Os comandos usam o mesmo interpretador e
a pasta do projeto, mesmo quando o executor é chamado de outro diretório.

Em ambientes com escrita restrita, configure pastas locais antes da execução:

```powershell
$env:JUPYTER_CONFIG_DIR = Join-Path (Get-Location) '.venv\jupyter-config'
$env:JUPYTER_RUNTIME_DIR = Join-Path (Get-Location) '.venv\jupyter-runtime'
$env:IPYTHONDIR = Join-Path (Get-Location) '.venv\ipython'
```

## Resultados principais e interpretação

Execução registrada: Python 3.12.14, PyTorch 2.15.0+cpu, 2,5 minutos.

| Condição | Resultado |
| --- | ---: |
| Acaso | 50% |
| Maioria e Transformer sem posição | 61% |
| Concordância sem posição × maioria | 100% |
| Transformer completo | 100% |
| Fração do teste presente no treino | 2,15% |
| Posições vistas / não vistas após treino restrito | 100% / 50,45% |
| Escalas 0 / 0,1 / 0,3 / 1 / 3 | 61% / 67,4% / 100% / 100% / 100% |
| Transformer / RNN / LSTM, 40 posições | 100% / 48,45% / 100% |

Sem posição, o acerto acima do acaso acompanha a maioria, não a localização do
alvo. No teste principal existe sobreposição entre treino e teste; o starter
não calcula acurácia excluindo essas repetições. Sequências novas e posições
novas são condições diferentes, e o desempenho nas posições não vistas ficou
próximo do acaso.

No teste de troca do modelo completo, `segue_troca=1` significa acertar o novo
símbolo do alvo; não significa apenas mudar a previsão. `muda_controle=0` mede
a ausência de mudança quando se troca o vizinho. Os pesos de atenção são evidência
de distribuição de pesos, não prova isolada de um mecanismo causal.

Os modelos longos foram treinados **do zero com 40 posições**, não extrapolados
de 16 para 40. As comparações usam mesmos dados e épocas, mas capacidades distintas
e uma inicialização por condição; não sustentam superioridade universal.
Grupos sem amostras aparecem como `null`, sem valores inventados.

## Gerar e verificar o caderno principal

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-caderno.txt
.\.venv\Scripts\python.exe preencher_caderno.py
.\.venv\Scripts\python.exe exportar_caderno.py
```

A exportação usa Edge instalado. Para Chrome, acrescente `--canal chrome`.
O gerador preenche o formulário ajustado sem substituir seus quadros experimentais.
Os 34 campos experimentais são resolvidos diretamente por suas chaves em
`resultados.json`; os 111 campos teóricos e as 10 respostas abertas também estão
preenchidos. Os exemplos com token de leitura são explicitamente
didáticos; não são atribuídos ao modelo entregue. A matrícula aparece na primeira
página. O registro contabiliza somente as edições realizadas no navegador.

Auditoria reproduzível (substitua o argumento pelo caminho do ZIP recebido):

```powershell
.\.venv\Scripts\python.exe auditar_entrega.py --zip ponderada-abm-implementado.zip
```

Para conferir também o formulário contra o ZIP atualizado, acrescente:
`--caderno-zip drive-download-20261204T144215Z-1-001.zip`.

O ZIP já estava implementado. A auditoria comprova igualdade com o material
recebido, mas não comprova o estado de um starter anterior que não foi fornecido.
Ela também verifica a identidade do código do notebook, ordem de execução,
57 valores impressos versus JSON, mapas salvos e os 34 valores experimentais do
caderno. Os mesmos 34 identificadores e valores foram extraídos do bloco de dados
embutido no PDF e conferidos com o JSON. As 16 linhas do registro seguem o formato
novo, com o tamanho das respostas e sem tempos de digitação inventados.
O PDF foi exportado e suas sete páginas foram revisadas visualmente.

## Arquivos para entrega

Use `caderno.pdf`, `ponderada.ipynb`, `resultados.json` e os módulos do starter.
`caderno.html` é a cópia editável. O caderno complementar é histórico opcional e
não deve ser confundido com o caderno principal. Nenhum resultado complementar
é usado para preencher o formulário ajustado.

## Experimentos complementares: fora da entrega principal

`modelo_caderno.py`, `experimentos_caderno.py`, `caderno_experimentos.ipynb` e
`resultados_caderno.json` preservam a adaptação adicional realizada anteriormente:
token final de leitura, posições aleatórias fixas, entrada escalar e três seeds.
Esses experimentos não substituem as condições fixas nem fornecem os números
do PDF principal. Os arquivos `caderno_complementar.html` e
`caderno_complementar.pdf` são identificados separadamente.

Reprodução opcional:

```powershell
.\.venv\Scripts\python.exe experimentos_caderno.py
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace caderno_experimentos.ipynb
.\.venv\Scripts\python.exe preencher_complementar.py
.\.venv\Scripts\python.exe exportar_caderno.py --nome caderno_complementar
```

O notebook complementar apresenta o JSON gerado pelo script; `REEXECUTAR=True`
repete seus treinamentos. Essa opção não altera o notebook original.
