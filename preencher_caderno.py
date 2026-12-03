"""Preenche uma cópia do caderno com respostas e resultados rastreáveis."""
import json
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent


def fmt(v, casas=4):
    return f'{v:.{casas}f}'.rstrip('0').rstrip('.').replace('.', ',')


def preencher():
    r = json.loads((ROOT / 'resultados_caderno.json').read_text(encoding='utf-8'))
    seeds = r['seeds']
    assert [s['seed'] for s in seeds] == [0, 1, 2]
    s0 = seeds[0]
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
    nb = {
        'nb-gap': r['protocolo']['variante']['gap'], 'nb-L': r['dados']['comprimento'],
        'nb-sempos': fmt(sum(s['sem_posicao']['acc'] for s in seeds)/3),
        'nb-maioria': fmt(r['dados']['maioria']),
        'nb-no-treino': fmt(r['dados']['fracao_no_treino']),
        'nb-acc-teste': fmt(s0['completo']['acc']),
        'nb-acc-semrep': fmt(s0['completo']['acc_sem_repeticao']),
        'nb-M-visto': fmt(s0['posicoes_restritas']['teste_vistas']),
        'nb-M-novo': fmt(s0['posicoes_restritas']['teste_nao_vistas']),
        'nb-leit-1': fmt(s0['completo']['atencao'][1]['leitura_para_alvo'][0]),
        'nb-leit-2': fmt(s0['completo']['atencao'][1]['leitura_para_alvo'][1]),
        'nb-uniforme': fmt(s0['completo']['uniforme']),
        'nb-troca-alvo': fmt(s0['completo']['troca_alvo_muda']),
        'nb-troca-outra': fmt(s0['completo']['troca_controle_muda']),
        'nb-par-rnn': s0['rnn']['params'], 'nb-par-tf': s0['completo']['params'],
        'nb-d-perto': fmt(s0['rnn_longo']['metade_perto']),
        'nb-d-longe': fmt(s0['rnn_longo']['metade_longe']),
    }
    for i, s in enumerate(seeds):
        for prefix, modelo, campo in [
            ('nb-esc', 'escala_01', 'acc'), ('nb-rnn', 'rnn', 'acc_sem_repeticao'),
            ('nb-tf', 'completo', 'acc_sem_repeticao'), ('nb-d-rnn', 'rnn_longo', 'acc'),
            ('nb-d-tf', 'transformer_longo', 'acc'), ('nb-escalar', 'escalar', 'acc')]:
            nb[f'{prefix}-{i}'] = fmt(s[modelo][campo])
    sem = fmt(sum(s['sem_posicao']['acc'] for s in seeds)/3)
    escalas = ', '.join(fmt(s['escala_01']['acc']) for s in seeds)
    tf = ', '.join(fmt(s['completo']['acc_sem_repeticao']) for s in seeds)
    rn = ', '.join(fmt(s['rnn']['acc_sem_repeticao']) for s in seeds)
    att = s0['completo']['atencao']
    textos = {
        'p1': [f'Sem posição, a média foi {sem}, contra {fmt(r["dados"]["maioria"])} da maioria: '
               f'o modelo usa frequências, sem localizar o alvo. Com escala 0,1: {escalas}; '
               'a posição está disponível, mas o resultado também depende da otimização.'],
        'p2': ['Treinar com M apenas antes do corte e testar com M em posições novas, sem sequências '
               'repetidas do treino. Comparar com posições vistas e com o acaso; um teste finito não prova a regra para todo comprimento.',
               f'Seed 0: teste total {fmt(s0["completo"]["acc"])}, inédito {fmt(s0["completo"]["acc_sem_repeticao"])}. '
               f'No treino restrito: vistas {fmt(s0["posicoes_restritas"]["teste_vistas"])}, '
               f'novas {fmt(s0["posicoes_restritas"]["teste_nao_vistas"])}. '
               'Excluir repetições mede generalização para sequências; mudar posições testa outra extrapolação.'],
        'p3': ['Com as notas fixas deste exemplo, a posição 3 domina a soma ponderada. A resposta '
               'acompanha a letra do alvo (duas antes do M), e não a maioria das letras.'],
        'p4': ['A troca testa a dependência causal da saída em relação ao símbolo alterado; o mapa só '
               'mostra pesos. Nas duas seeds, leitura → alvo supera 0,4 na camada 2, mas a maior '
               'atenção está na cabeça 2 da seed 0 e na cabeça 1 da seed 1.',
               f'Na seed 0, camada 2, leitura → alvo tem pesos {fmt(att[1]["leitura_para_alvo"][0])} '
               f'e {fmt(att[1]["leitura_para_alvo"][1])}, contra {fmt(s0["completo"]["uniforme"])} uniforme. '
               f'Trocar o alvo muda {fmt(s0["completo"]["troca_alvo_muda"]*100,2)}% das saídas; '
               f'o controle muda {fmt(s0["completo"]["troca_controle_muda"]*100,2)}%, '
               'e esses testes sustentam dependência do alvo sem provar um circuito interno único.'],
        'p5': ['Há seeds de RNN com 99,8% e 100%; portanto ela pode resolver esses testes. '
               'A estabilidade varia e os modelos têm capacidades e treinos diferentes.',
               'Comparar mesmos dados inéditos, várias seeds, orçamento de treino e capacidades '
               'comparáveis. Separar arquitetura, representação e otimizador, e incluir posições e comprimentos novos.',
               f'No teste inédito, RNN: {rn}; Transformer: {tf}. Esses valores descrevem '
               f'esta adaptação com {s0["rnn"]["params"]} e {s0["completo"]["params"]} parâmetros; '
               'três seeds e capacidades diferentes não sustentam superioridade universal.'],
        'p6': ['A projeção afim impõe ordem e espaçamento: b fica no ponto médio entre a e M, e toda '
               'consulta linear preserva essa média nas notas. Os símbolos são categorias sem '
               'distância numérica natural; embeddings livres não impõem essa restrição inicial.'],
    }
    soup = BeautifulSoup((ROOT / 'caderno_base.html').read_text(encoding='utf-8'), 'html.parser')
    soup.title.string = 'Transformer no abM - versão assistida e preenchida'
    ajuste = soup.new_tag('style')
    ajuste.string = '@media print{.page{gap:1.7mm}.cab .grupo{font-size:11px}}'
    soup.head.append(ajuste)
    for page in soup.select('section.page'):
        pid = page['id']
        campos = [e for e in page.select('span.ans') if not e.get('data-id')]
        assert len(campos) == len(curtos[pid]), pid
        for i, (e, valor) in enumerate(zip(campos, curtos[pid])):
            e['data-id'] = f'{pid}-curto-{i+1}'
            e['data-resposta'] = valor
        linhas = page.select('.linhas')
        assert len(linhas) == len(textos[pid]), pid
        for i, (e, valor) in enumerate(zip(linhas, textos[pid])):
            e['data-id'] = f'{pid}-texto-{i+1}'
            e['data-resposta'] = valor
    for chave, valor in nb.items():
        e = soup.select_one(f'span[data-id="{chave}"]')
        assert e is not None, chave
        e['data-resposta'] = str(valor)
    assert all(e.get('data-resposta') for e in soup.select('span.ans'))
    aviso = soup.select_one('.aviso')
    aviso.clear()
    aviso.append('Versão preenchida com assistência de IA, para revisão do aluno. Os quadros usam '
                 'resultados_caderno.json, produzido pela adaptação complementar documentada em '
                 'caderno_experimentos.ipynb; não pelo starter original. Valores são frações de 0 a 1. '
                 'As edições posteriores ficam registradas; respostas pré-carregadas não simulam digitação.')
    declaracao = soup.select_one('#p6 .nome:last-child p')
    declaracao.clear()
    declaracao.append('Declaração de procedência. Este caderno foi preenchido com assistência de IA '
                       'e requer revisão do aluno. Os resultados vêm de execuções reais da adaptação '
                       'complementar; esta versão não declara preenchimento independente de IA.')
    nota = soup.new_tag('p', attrs={'class': 'nota'})
    nota.string = ('Protocolo complementar: gap 5, 16 símbolos mais leitura (41 posições no experimento '
                   'longo), seeds 0/1/2, posições N(0,1) fixas e 30 épocas. O controle troca o vizinho '
                   'do alvo; perto/longe são duas metades por distância. Os exemplos didáticos das '
                   'páginas mantêm seus próprios gaps e comprimentos.')
    aviso.insert_after(nota)
    html = str(soup)
    html = html.replace('s=>s.replaceWith(campo(s.getAttribute("data-id")))',
                        's=>{const c=campo(s.getAttribute("data-id"));c.value=s.dataset.resposta||"";s.replaceWith(c);}')
    html = html.replace('l.append(h("textarea",{class:"campo",rows:"3","aria-label":INDIVIDUAL?"sua resposta":"resposta do grupo"}));',
                        'const t=h("textarea",{class:"campo",rows:"3","data-id":l.dataset.id,"aria-label":"resposta assistida"});t.value=l.dataset.resposta||"";l.append(t);')
    html = html.replace('if(cabs[0])cabs[0].replaceWith(grupo);',
                        'grupo.value="Vitor Lopes Lucena";if(cabs[0])cabs[0].replaceWith(grupo);')
    html = html.replace('${hora(Math.min(...ts.map(r=>r.i)))}', '${ts.length?hora(Math.min(...ts.map(r=>r.i))):"sem edição manual"}')
    html = html.replace('${hora(Math.max(...ts.map(r=>r.f)))}', '${ts.length?hora(Math.max(...ts.map(r=>r.f))):"sem edição manual"}')
    html = html.replace('"Registro de preenchimento"', '"Registro de revisão"')
    html = html.replace('`Caderno aberto pela primeira vez',
                        '`Respostas iniciais pré-carregadas com assistência de IA; contagens abaixo registram apenas edições posteriores. Caderno aberto pela primeira vez')
    (ROOT / 'caderno.html').write_text(html, encoding='utf-8')
    return nb


if __name__ == '__main__':
    preencher()
