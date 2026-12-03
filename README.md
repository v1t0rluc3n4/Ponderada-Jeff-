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

A sintaxe dos módulos foi validada. Os testes e o notebook ainda NÃO foram executados: o ambiente de preparação não dispõe de PyTorch e não conseguiu acessar o PyPI para instalá-lo. Não há resultados experimentais inventados nem declaração de testes aprovados.

O caderno HTML fornecido diverge deste starter: pede três seeds, entrada escalar e token de leitura separado. É necessário confirmar a versão correspondente antes de preencher seus campos. O HTML também contém uma declaração de preenchimento sem IA generativa; não se deve assinar uma declaração que não corresponda ao processo realizado.

## Checklist antes da entrega

- [ ] Todos os testes aprovados.
- [ ] Notebook executado e salvo com todas as saídas.
- [ ] `resultados.json` gerado pela execução.
- [ ] Caderno correspondente ao starter conferido e exportado como `caderno.pdf`.
- [ ] Repositório GitHub publicado com os arquivos exigidos.

## Execução automática

Com Python instalado, na pasta do projeto:

```sh
python executar.py
```

O script para se a instalação, os testes ou a execução falharem. Os dois limites de threads são ajustes de recursos de CPU, não alterações dos hiperparâmetros do modelo.
