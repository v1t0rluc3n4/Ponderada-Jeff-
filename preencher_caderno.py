"""Preenche o caderno ajustado de 04/12/2026 com resultados do starter."""
import json
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent


def formatar(v):
    if v is None:
        return 'sem amostras'
    return str(v).replace('.', ',')


def obter_resultado(resultados, identificador):
    if not identificador.startswith('nb:'):
        raise ValueError('Campo experimental sem prefixo nb:')
    valor = resultados
    for chave in identificador[3:].split('/'):
        valor = valor[chave]
    return formatar(valor)


def preencher():
    r = json.loads((ROOT / 'resultados.json').read_text(encoding='utf-8'))
    soup = BeautifulSoup((ROOT / 'caderno_base.html').read_text(encoding='utf-8'), 'html.parser')
    curtos = {
        'p1': ['6','a','3','4','6','b','3','4','indistinguíveis','1 de 2',
               'b','3','4','b','sim','a','5','2','a','sim','a','3','4','b','não',
               'a','a','a','b','3'],
        'p2': ['sim','não','sim','não','sim','não','b','b','a','a','a','b',
               '3','1 e 2','3','nunca'],
        'p3': ['1','20,1','1','2,7','1','1','27,8',
               '+1','+1','+1','0','−1','0',
               '+1','+20,1','+1','0','−1','0','22,1',
               '0,723','0,795','b','−18,1','−0,651','a','20,1','0,723','b'],
        'p4': ['0,266','não','0,245','não','letras → M','leitura → alvo'],
        'p5': ['64,13%','46%','99,8%','1 de 6','93,33%','80%','100%','2 de 3',
               '8','64','8','9','89','134,3','não'],
        'p6': ['(3, 3)','(4, 5)','3','4','1','0','−1','−3','−3','−3',
               'entre ou iguais','−1','1','0','b'],
    }
    def n(chave):
        return obter_resultado(r, 'nb:'+chave)
    textos = {
        'p1': [f'Sem posição, o modelo acertou {n("sem_posicao/acc")}, igual à maioria '
               f'({n("dados/regra_maioria_acc")}), com concordância {n("sem_posicao/concordancia_com_maioria")}. '
               f'Ele aprendeu a usar a frequência das letras, não a localizar o alvo. Com escala 0,1, '
               f'o acerto subiu para {n("escala/0.1")}, mas ficou abaixo da escala 1 '
               f'({n("escala/1.0")}); a informação de posição ajuda, sem garantir que a regra foi aprendida.'],
        'p2': ['Treinar com o M só antes do corte e testar com ele em posições não vistas, comparando '
               'com posições vistas e com o acaso. Também é importante separar as sequências que já '
               'apareceram no treino: uma sequência nova não significa uma posição nova.',
               f'O teste completo teve acurácia {n("completo/acc")}, mas '
               f'{formatar(round(100*r["dados"]["fracao_teste_no_treino"],2))}% do teste já estava no treino. '
               f'No treino restrito, o acerto foi {n("posicoes_nao_vistas/acc_vistas")} nas posições vistas '
               f'e {n("posicoes_nao_vistas/acc_nao_vistas")} nas novas, perto do acaso '
               f'({n("dados/acaso")}). Portanto, o modelo não demonstrou generalização da regra para novas posições.'],
        'p3': ['A posição 3, que contém o alvo, domina a soma ponderada. Mesmo com a maioria das '
               'letras ainda sendo b, a saída passa a indicar a quando o alvo muda. Neste exemplo '
               'de notas fixas, a resposta segue o alvo, não a maioria.'],
        'p4': ['A troca testa se mudar um símbolo altera a resposta; o mapa, sozinho, mostra apenas '
               'como os pesos se distribuem. A leitura olha para o alvo nas duas seeds, mas a maior '
               'atenção na camada 2 aparece na cabeça 2 da seed 0 e na cabeça 1 da seed 1.',
               f'Na camada 1 (segunda camada), o M dá ao alvo pesos '
               f'{n("atencao_no_alvo/camada1_cabeca0")} e {n("atencao_no_alvo/camada1_cabeca1")}, '
               f'acima do uniforme {n("atencao_no_alvo/uniforme")}. O completo acerta o novo alvo '
               f'em {n("troca/completo/segue_troca")} das trocas e muda com o controle em '
               f'{n("troca/completo/muda_controle")}: isso sustenta dependência do alvo nas intervenções '
               'testadas, sem provar sozinho um circuito interno único.'],
        'p5': ['Não. Há execuções de RNN com 99,8% e 100%, então ela consegue resolver esses testes. '
               'Os resultados variam com a seed, e as condições e capacidades dos modelos são diferentes.',
               'Comparar os mesmos dados, controlar representação e orçamento de treino, considerar '
               'o número de parâmetros e repetir com várias seeds. Também testar sequências inéditas, '
               'novas posições e comprimentos, sem escolher só os melhores resultados.',
               f'Com 16 posições, os três modelos acertaram {n("rnn/transformer/acc")}; têm '
               f'{n("rnn/transformer/params")}, {n("rnn/rnn/params")} e {n("rnn/lstm/params")} parâmetros '
               '(Transformer, RNN e LSTM). Treinados do zero com 40 posições, obtiveram '
               f'{n("longo/transformer/acc")}, {n("longo/rnn/acc")} e {n("longo/lstm/acc")}; '
               'a RNN ficou perto do acaso em todas as distâncias. Uma execução por condição e capacidades '
               'diferentes não permitem concluir superioridade universal nem extrapolação de 16 para 40.'],
        'p6': ['A projeção afim deixa b no ponto médio entre a e M: também nas notas, b é a média '
               'dos outros dois. Isso impõe uma ordem e uma distância a símbolos que são categorias, '
               'sem essa relação numérica no abM. Embeddings livres não impõem essa restrição inicial.'],
    }
    for page in soup.select('section.page'):
        pid = page['id']
        campos = [e for e in page.select('span.ans') if not e.get('data-id')]
        if len(campos) != len(curtos[pid]):
            raise ValueError(f'Campos teóricos inesperados em {pid}')
        for e, valor in zip(campos, curtos[pid]):
            e['data-resposta'] = valor
        linhas = page.select('.linhas')
        if len(linhas) != len(textos[pid]):
            raise ValueError(f'Perguntas abertas inesperadas em {pid}')
        for e, valor in zip(linhas, textos[pid]):
            e['data-resposta'] = valor
    # Preserva todos os identificadores do arquivo ajustado, inclusive o prefixo nb:.
    for e in soup.select('span.ans[data-id]'):
        e['data-resposta'] = obter_resultado(r, e['data-id'])
    # Nome e matrícula sem modificar os enunciados e quadros do novo formulário.
    nota = soup.new_tag('p', attrs={'class':'nota'})
    nota.string = 'Vitor Lopes Lucena · Matrícula A2025.1A.0278 · Caderno ajustado de 04/12/2026.'
    soup.select_one('.aviso').insert_after(nota)
    soup.title.string = 'Transformer no abM - caderno ajustado - Vitor Lopes Lucena'
    estilo = soup.new_tag('style')
    estilo.string = ('@media print{.cab{flex-wrap:wrap;gap:1mm}.cab>div:first-child{width:100%}'
                     '.cab .grupo{margin-left:auto;font-size:11px}'
                     'body[data-registro] .page{gap:1.2mm}.seu{padding:2mm 4mm}'
                     'textarea.campo{font-size:11.5px;line-height:1.3}}')
    soup.head.append(estilo)
    # Preenchimento inicial sem eventos de digitação ou tempos inventados.
    html = str(soup)
    html = html.replace('s=>s.replaceWith(campo(s.getAttribute("data-id")))',
                        's=>{const c=campo(s.getAttribute("data-id"));c.value=s.dataset.resposta||"";s.replaceWith(c);}')
    html = html.replace('l.append(h("textarea",{class:"campo",rows:"3","aria-label":INDIVIDUAL?"sua resposta":"resposta do grupo"}));',
                        'const t=h("textarea",{class:"campo",rows:"3","aria-label":"resposta"});t.value=l.dataset.resposta||"";l.append(t);')
    html = html.replace('if(cabs[0])cabs[0].replaceWith(grupo);',
                        'grupo.value="Vitor Lopes Lucena";if(cabs[0])cabs[0].replaceWith(grupo);')
    html = html.replace('${hora(Math.min(...ts.map(r=>r.i)))}', '${ts.length?hora(Math.min(...ts.map(r=>r.i))):"sem edição manual"}')
    html = html.replace('${hora(Math.max(...ts.map(r=>r.f)))}', '${ts.length?hora(Math.max(...ts.map(r=>r.f))):"sem edição manual"}')
    (ROOT/'caderno.html').write_text(html,encoding='utf-8')


if __name__ == '__main__':
    preencher()
