"""Protege os identificadores usados pela correção do caderno ajustado."""
import json
from pathlib import Path

from bs4 import BeautifulSoup
import pytest

import preencher_caderno as caderno

ROOT = Path(__file__).resolve().parents[1]


def test_chave_decimal_e_valor_zero():
    dados = {'escala': {'0.1': .674}, 'troca': {'controle': 0.0}}
    assert caderno.obter_resultado(dados, 'nb:escala/0.1') == '0,674'
    assert caderno.obter_resultado(dados, 'nb:troca/controle') == '0,0'


def test_chave_inexistente_nao_inventa_resultado():
    with pytest.raises(KeyError):
        caderno.obter_resultado({}, 'nb:completo/acc')
    with pytest.raises(ValueError):
        caderno.obter_resultado({}, 'completo/acc')


def test_grupo_sem_amostras_nao_vira_zero():
    assert caderno.obter_resultado({'grupo': None}, 'nb:grupo') == 'sem amostras'


def test_formulario_preserva_todos_os_campos_e_preenche_respostas(monkeypatch, tmp_path):
    for name in ('caderno_base.html', 'resultados.json'):
        (tmp_path/name).write_bytes((ROOT/name).read_bytes())
    monkeypatch.setattr(caderno, 'ROOT', tmp_path)
    caderno.preencher()
    base = BeautifulSoup((tmp_path/'caderno_base.html').read_text(encoding='utf-8'), 'html.parser')
    preenchido = BeautifulSoup((tmp_path/'caderno.html').read_text(encoding='utf-8'), 'html.parser')
    fonte = json.loads((tmp_path/'resultados.json').read_text(encoding='utf-8'))
    originais = [e['data-id'] for e in base.select('span.ans[data-id]')]
    finais = preenchido.select('span.ans[data-id]')
    assert len(originais) == 34
    assert [e['data-id'] for e in finais] == originais
    for e in finais:
        esperado = fonte
        for key in e['data-id'].removeprefix('nb:').split('/'):
            esperado = esperado[key]
        assert float(e['data-resposta'].replace(',', '.')) == esperado
    assert len(preenchido.select('span.ans')) == 145
    assert len(preenchido.select('.linhas')) == 10
    assert all(e.get('data-resposta','').strip() for e in preenchido.select('span.ans,.linhas'))
    # Só os campos numéricos recebem IDs: a migração por ordem do formulário é mantida.
    assert all(not e.get('data-id') for e in preenchido.select('.linhas'))
