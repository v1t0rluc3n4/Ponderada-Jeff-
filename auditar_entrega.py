"""Confere os arquivos entregues contra o ZIP recebido e as saídas originais."""
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path
import zipfile

import nbformat
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent


def auditar(zip_path, caderno_zip=None):
    evidencias = ROOT / 'evidencias'
    evidencias.mkdir(exist_ok=True)
    relatorio = {'referencia': Path(zip_path).name, 'arquivos': {}, 'pendencias': [
        'O ZIP recebido ja estava implementado; nao comprova o estado do starter anterior a ele.',
    ]}
    with zipfile.ZipFile(zip_path) as z:
        for nome in ['abm.py','modelo.py','analise.py','testes/conftest.py',
                     'testes/test_modelo.py','testes/test_analise.py']:
            original = z.read('ponderada-abm/'+nome)
            entregue = (ROOT / nome).read_bytes()
            # Git no Windows pode converter LF em CRLF sem alterar código.
            igual = original.replace(b'\r\n',b'\n') == entregue.replace(b'\r\n',b'\n')
            assert igual, f'Arquivo diferente do ZIP: {nome}'
            relatorio['arquivos'][nome] = {'conteudo_identico_ao_zip': igual,
                                         'sha256_entregue': hashlib.sha256(entregue).hexdigest(),
                                         'bytes_identicos': original == entregue}
        testes = sum(sum(isinstance(n, ast.FunctionDef) and n.name.startswith('test_')
                         for n in ast.walk(ast.parse(z.read('ponderada-abm/'+nome).decode())))
                     for nome in ['testes/test_modelo.py','testes/test_analise.py'])
        relatorio['testes_fornecidos_no_zip'] = testes
        if testes != 21:
            relatorio['pendencias'].append(f'O criterio cita 21 testes; o ZIP recebido fornece {testes}. Nao se inventou teste fornecido.')
        original = json.loads(z.read('ponderada-abm/ponderada.ipynb'))
    nb = nbformat.read(ROOT/'ponderada.ipynb', as_version=4)
    nbformat.validate(nb)
    assert [c.source for c in nb.cells] == [''.join(c['source']) for c in original['cells']]
    code = [c for c in nb.cells if c.cell_type == 'code']
    assert [c.execution_count for c in code] == list(range(1, len(code)+1))
    assert not any(o.output_type == 'error' for c in code for o in c.outputs)
    assert any('image/png' in o.get('data',{}) for c in code for o in c.outputs)
    r = json.loads((ROOT/'resultados.json').read_text(encoding='utf-8'))
    assert r['variante'] == {'matricula':'202510278','gap':5,'k':2,'semente':509672}
    assert set(r) == {'matricula','variante','hiperparametros','dados','completo','sem_posicao',
                      'escala','posicoes_nao_vistas','atencao_no_alvo','troca','rnn','longo','ambiente'}
    final = ''.join(o.get('text','') for o in code[-1].outputs)
    def achatar(d, prefix=''):
        for k,v in d.items():
            if isinstance(v,dict):
                yield from achatar(v,prefix+k+'.')
            else:
                yield prefix+k,v
    valores = 0
    for k,v in achatar(r):
        if isinstance(v,float):
            assert math.isfinite(v), k
        if k.startswith(('dados','completo','sem_posicao','escala','posicoes','atencao','troca','rnn','longo')):
            assert f'{k:45s} {v}' in final, k
            valores += 1
            if v is not None and not any(token in k for token in ['params','comprimento','corte','perda_final']):
                assert 0 <= v <= 1, k
    soup = BeautifulSoup((ROOT/'caderno.html').read_text(encoding='utf-8'),'html.parser')
    campos = soup.select('span.ans[data-id^="nb:"]')
    assert campos
    for e in campos:
        v = r
        for key in e['data-id'][3:].split('/'):
            v = v[key]
        esperado = 'sem amostras' if v is None else str(v).replace('.',',')
        assert e['data-resposta'] == esperado, e['data-id']
    referencia = json.loads((evidencias/'caderno-referencia.json').read_text(encoding='utf-8'))
    ids = [e['data-id'] for e in campos]
    assert ids == referencia['campos_experimentais']
    if caderno_zip:
        with zipfile.ZipFile(caderno_zip) as z:
            raw = z.read('caderno-ajustado.html')
        assert hashlib.sha256(raw).hexdigest() == referencia['sha256_html_recebido']
        original_html = BeautifulSoup(raw.decode('utf-8'), 'html.parser')
        assert ids == [e['data-id'] for e in original_html.select('span.ans[data-id]')]
        assert [e.get_text(' ',strip=True) for e in soup.select('h1,h2,.nb th')] == [
            e.get_text(' ',strip=True) for e in original_html.select('h1,h2,.nb th')]
        relatorio['caderno_conferido_com_novo_zip'] = True
    relatorio.update({'notebook_codigo_identico_ao_zip': True,
                       'celulas_executadas_em_ordem': len(code),
                       'valores_json_conferidos_com_notebook': valores,
                       'campos_caderno_conferidos_com_json': len(campos),
                       'versao_caderno': referencia['versao'],
                       'identificadores_originais_preservados': True,
                       'mapa_atencao_salvo': True})
    (evidencias/'auditoria.json').write_text(json.dumps(relatorio,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(relatorio,indent=2,ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zip', required=True, help='Caminho do ZIP recebido, para comparacao independente')
    parser.add_argument('--caderno-zip', help='ZIP de 04/12 com caderno-ajustado.html')
    args = parser.parse_args()
    auditar(args.zip, args.caderno_zip)
