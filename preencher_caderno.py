"""Gera a versão alinhada ao starter usando exclusivamente resultados.json.

Os exemplos teóricos preenchidos são preservados do caderno complementar.
A aceitação desta adaptação de formulário depende do professor.
"""
import json
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent


def preencher():
    r = json.loads((ROOT / 'resultados.json').read_text(encoding='utf-8'))
    soup = BeautifulSoup((ROOT / 'caderno_complementar.html').read_text(encoding='utf-8'), 'html.parser')
    soup.title.string = 'Transformer no abM - caderno alinhado ao starter'
    estilo = soup.new_tag('style')
    estilo.string = ('@media print{.page{gap:1.2mm}.seu{padding:2mm 4mm}'
                     '.seu p{font-size:12px;line-height:1.35}'
                     '.cab{flex-wrap:wrap;gap:1mm}.cab>div:first-child{width:100%}'
                     '.cab .grupo{margin-left:auto}}')
    soup.head.append(estilo)

    def valor(chave):
        v = r
        for k in chave.split('/'):
            v = v[k]
        texto = 'sem amostras' if v is None else str(v).replace('.', ',')
        return f'<b data-json="{escape(chave)}">{escape(texto)}</b>'

    def linha(rotulo, chave):
        return f'<p>{rotulo}: {valor(chave)}.</p>'

    def tabela(titulos, linhas):
        return '<table class="compacta"><tr>'+''.join(f'<th>{t}</th>' for t in titulos)+'</tr>'+''.join(
            '<tr>'+''.join(f'<td>{v}</td>' for v in row)+'</tr>' for row in linhas)+'</table>'

    def quadro(pid, conteudo):
        atual = soup.select_one(f'#{pid} .seu')
        novo = BeautifulSoup('<div class="seu"><div><span class="tag">Notebook original · resultados.json</span></div>'
                             + conteudo + '</div>', 'html.parser').div
        atual.replace_with(novo)

    quadro('p1',
        '<p>Alfabeto: a/b (k=2); comprimento: 16 posições, incluindo M.</p>'
        + linha('Sem posição: acurácia', 'sem_posicao/acc')
        + linha('Maioria: acurácia', 'dados/regra_maioria_acc')
        + linha('Concordância sem posição × maioria', 'sem_posicao/concordancia_com_maioria')
        + tabela(['Escala senoidal', '0', '0,1', '0,3', '1', '3'],
                 [['Acurácia']+[valor('escala/'+e) for e in ['0.0','0.1','0.3','1.0','3.0']]])
        + '<p>Acaso: '+valor('dados/acaso')+'. O modelo sem posição coincide com a maioria; '
          'acertar acima do acaso não demonstra a regra posicional. As escalas são condições diferentes, não seeds repetidas.</p>')
    quadro('p2',
        linha('Fração do teste presente no treino', 'dados/fracao_teste_no_treino')
        + linha('Transformer completo: acurácia', 'completo/acc')
        + linha('Parâmetros treináveis', 'completo/params')
        + linha('Perda final, arredondada', 'completo/perda_final')
        + '<p>Corte do M: '+valor('posicoes_nao_vistas/corte')+' (índice inicial 0). Vistas: '
        + valor('posicoes_nao_vistas/acc_vistas')+'; não vistas: '+valor('posicoes_nao_vistas/acc_nao_vistas')+'.</p>'
        + '<p>A sobreposição de 2,15% deve ser considerada. O starter não calcula acurácia excluindo repetições. '
          'O resultado em posições novas fica perto do acaso: sequências novas não equivalem a novas posições.</p>')
    quadro('p3', '<p>No modelo entregue, a consulta é o M, sem token de leitura adicional. Pesos médios M → alvo:</p>'
        + tabela(['Camada (índice 0)', 'Cabeça 0', 'Cabeça 1'],
                 [[str(c)]+[valor(f'atencao_no_alvo/camada{c}_cabeca{h}') for h in range(2)] for c in range(2)])
        + linha('Referência uniforme: 1/16', 'atencao_no_alvo/uniforme')
        + '<p>A tabela calculada à mão acima é um exemplo didático com leitura separada; não é o mapa deste modelo. '
          'Os três mapas do modelo estão salvos em ponderada.ipynb.</p>')
    quadro('p4',
        tabela(['Modelo', 'segue_troca', 'muda_controle'],
               [[nome, valor(f'troca/{chave}/segue_troca'),valor(f'troca/{chave}/muda_controle')]
                for nome,chave in [('Completo','completo'),('Sem posição','sem_posicao')]])
        + '<p>segue_troca é acertar o novo símbolo do alvo, não apenas mudar a resposta. muda_controle '
          'compara a previsão após trocar o vizinho com a previsão original.</p>'
        + '<p>O completo segue o novo alvo em todas as amostras e não muda com o controle. Isso sustenta '
          'dependência do alvo nas intervenções testadas; atenção sozinha não prova um circuito interno único.</p>')
    quadro('p5',
        tabela(['Modelo','Parâmetros','Acc. T=16','Acc. T=40'],
               [[nome,valor(f'rnn/{chave}/params'),valor(f'rnn/{chave}/acc'),valor(f'longo/{chave}/acc')]
                for nome,chave in [('Transformer','transformer'),('RNN','rnn'),('LSTM','lstm')]])
        + '<p>Mesmos dados e 30 épocas; capacidades diferentes e uma inicialização por condição. '
          'Para T=40, cada modelo foi treinado do zero nesse comprimento; não se trata de extrapolação '
          'do modelo treinado em T=16.</p>'
        + linha('Maioria, T=40', 'longo/regra_maioria_acc')
        + '<p>A RNN simples perdeu desempenho em T=40; a LSTM e o Transformer acertaram o teste. '
          'Isso não demonstra superioridade universal: há efeitos de capacidade, otimização e memória.</p>')
    quadro('p6',
        '<p>Entrada escalar: não faz parte do starter. O exemplo teórico acima é respondido sem atribuir '
        'a ele métricas de um experimento inexistente no notebook original.</p>'
        + tabela(['Distância ao fim, T=40','Transformer','RNN','LSTM'],
                 [[faixa]+[valor(f'longo/{m}/por_distancia/{faixa}') for m in ['transformer','rnn','lstm']]
                  for faixa in ['0-9','10-19','20-29','30+']])
        + '<p>Em T=16, todos atingiram 1,0 nas faixas 5–9 e 10+. A faixa 0–4 não possui amostras '
          'e aparece como null no JSON, sem inventar acurácia.</p>')

    aviso = soup.select_one('.aviso')
    aviso.string = ('Caderno adaptado ao starter recebido. '
                    'A aceitação deste formulário ainda depende de confirmação do professor. '
                    'Os quadros usam somente resultados.json; não há seleção de seeds ou substituição por resultados adicionais.')
    nota = aviso.find_next_sibling('p')
    nota.string = ('Vitor Lopes Lucena · A2025.1A.0278. Variante original: gap 5, k=2 (a/b), semente 509672. '
                   'Modelo: leitura na posição do M; codificação senoidal; índices a partir de 0. '
                   'Exemplos teóricos conservam suas próprias variantes e arquiteturas. Métricas são frações de 0 a 1.')
    primeiro = soup.select_one('#p1 > p:not(.nota)')
    primeiro.string = ('Nos exemplos didáticos 1 e 2: gap 2, comprimento 8, posições contadas a partir de 1. '
                       'Em a b b a b M a a, o M está na posição 6 e o alvo é a posição 4 (a). '
                       'O token adicional de leitura pertence aos exemplos do formulário; o modelo do starter lê no M.')
    declaracao = soup.select_one('#p6 .nome:last-child p')
    declaracao.string = ('Fonte dos resultados. Os números dos quadros foram obtidos na execução de '
                         'ponderada.ipynb e estão registrados em resultados.json.')
    # Destaque a natureza didática dos mapas do exemplo, distinta do modelo entregue.
    soup.select_one('#p4 > p').string = ('Exemplo didático fornecido: outro Transformer, com token de leitura, '
                                        'gap 4 e 13 posições. Estes mapas não são resultados do modelo entregue.')
    soup.select_one('#p5 > p').string = ('Tabela didática fornecida: gap 4, comprimento 13, várias seeds. '
                                        'Não são resultados da matrícula; estes estão no quadro inferior. Acurácias em %.')
    contas = soup.new_tag('p', attrs={'class': 'nota'})
    contas.string = ('Contas: (46+67+69+51+52+99,8)/6 = 64,13%; (100+100+80)/3 = 93,33%. '
                     'Parâmetros: 8+64+8+9 = 89; razão do exemplo: 26.050/194 ≈ 134,3.')
    soup.select_one('#p5 .seu').insert_before(contas)
    soup.select_one('#p6 > p').string = ('Exemplo didático de entrada escalar: a=1, b=2, M=3 e leitura=4. '
                                        'Não é a entrada do modelo entregue. Uma projeção afim produz x × w + c; '
                                        'aqui w=(1,2) e c=(1,−1), em duas dimensões.')
    for element in soup.select('span.ans, .linhas'):
        assert element.get('data-resposta'), 'Resposta teórica ausente'
    assert not soup.select('[data-id^="nb-"]'), 'Campo incompatível do protocolo anterior'
    html = str(soup).replace('A RNN do starter tem 194 parâmetros', 'No exemplo didático, a RNN tem 194 parâmetros')
    (ROOT / 'caderno.html').write_text(html, encoding='utf-8')


if __name__ == '__main__':
    preencher()
