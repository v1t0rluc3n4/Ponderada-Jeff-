"""Experimentos complementares reproduzíveis para os campos do caderno HTML."""
import json
from pathlib import Path
import platform
import time

import numpy as np
import torch

import abm
from analise import regra_da_maioria, posicao_de_controle
from modelo_caderno import TransformerLeitura, RNNLeitura


MATRICULA = 'A2025.1A.0278'
ROOT = Path(__file__).resolve().parent


def mascara_ineditas(treino, teste):
    vistas = {tuple(x) for x in treino}
    return np.array([tuple(x) not in vistas for x in teste], dtype=bool)


def metrica(pred, y, selecao=None):
    if selecao is not None:
        pred, y = pred[selecao], y[selecao]
    return round(abm.acuracia(pred, y), 6) if len(y) else None


@torch.no_grad()
def diagnostico(modelo, X, p, gap, k):
    modelo.eval()
    x = torch.as_tensor(X, dtype=torch.long)
    linhas = torch.arange(len(x))
    alvo = torch.as_tensor(p - gap)
    _, mapas = modelo(x, devolver_atencao=True)
    letras = x < k
    atencao = []
    for mapa in mapas:
        letras_m = (mapa[:, :, :-1, :].gather(
            3, torch.as_tensor(p)[:, None, None, None].expand(-1, 2, x.shape[1], 1)
        ).squeeze(-1) * letras[:, None]).sum(-1) / letras.sum(-1)[:, None]
        atencao.append({
            'letras_para_m': letras_m.mean(0).tolist(),
            'm_para_alvo': mapa[linhas, :, torch.as_tensor(p), alvo].mean(0).tolist(),
            'leitura_para_m': mapa[linhas, :, -1, torch.as_tensor(p)].mean(0).tolist(),
            'leitura_para_alvo': mapa[linhas, :, -1, alvo].mean(0).tolist(),
        })
    original = abm.prever(modelo, X)
    a, c = X.copy(), X.copy()
    ids = np.arange(len(X))
    novo = (a[ids, p-gap] + 1) % k
    a[ids, p-gap] = novo
    controle = posicao_de_controle(p, gap)
    c[ids, controle] = (c[ids, controle] + 1) % k
    pred_alvo = abm.prever(modelo, a)
    return {
        'atencao': atencao, 'uniforme': 1 / (X.shape[1] + 1),
        'troca_alvo_muda': metrica(pred_alvo != original, np.ones(len(X))),
        'troca_alvo_segue': metrica(pred_alvo, novo),
        'troca_controle_muda': metrica(abm.prever(modelo, c) != original, np.ones(len(X))),
    }


def executar(destino=None):
    inicio = time.time()
    torch.set_num_threads(2)
    d = abm.conjuntos(MATRICULA)
    v = d['variante']
    k, gap = v['k'], v['gap']
    X, y, _ = d['treino']
    Xt, yt, pt = d['teste']
    ineditas = mascara_ineditas(X, Xt)
    resultado = {
        'protocolo': {
            'origem': 'Adaptacao complementar ao HTML; starter correspondente nao fornecido',
            'matricula': MATRICULA, 'variante': v, 'seeds': [0, 1, 2],
            'dados': 'Mesmos conjuntos abm.conjuntos da versao original',
            'posicao': 'Vetores fixos N(0,1), sorteados apos a camada de entrada',
            'leitura': 'Token k+1 acrescentado ao fim; escalar usa ids+1',
            'hiperparametros': {'d_modelo': 32, 'cabecas': 2, 'camadas': 2,
                               'd_ff': 64, 'rnn_oculto': 96, 'epocas': 30,
                               'lr': 0.003, 'lote': 128},
            'controle': 'Vizinho anterior do alvo; posterior quando alvo=0',
            'distancia': 'Ate o token final de leitura; duas metades por ordenacao estavel',
        },
        'dados': {'comprimento': 16, 'comprimento_com_leitura': 17,
                  'teste': len(yt), 'teste_sem_repeticao': int(ineditas.sum()),
                  'fracao_no_treino': float(1-ineditas.mean()),
                  'maioria': metrica(regra_da_maioria(Xt, k), yt)},
        'seeds': [],
    }
    for seed in (0, 1, 2):
        r = {'seed': seed}
        tarefas = [('completo', 1.0, False), ('sem_posicao', 0.0, False),
                   ('escala_01', 0.1, False), ('escalar', 1.0, True),
                   ('rnn', None, False), ('transformer_longo', 1.0, False),
                   ('rnn_longo', None, False)]
        if seed == 0:
            tarefas.append(('posicoes_restritas', 1.0, False))
        for nome, escala, escalar in tarefas:
            print(f'Seed {seed}: {nome}', flush=True)
            torch.manual_seed(seed)
            modelo = RNNLeitura(k) if escala is None else TransformerLeitura(k, escala, escalar)
            longo = nome.endswith('_longo')
            treino = d['treino_longo'] if longo else d['treino_vistas'] if nome == 'posicoes_restritas' else d['treino']
            teste = d['teste_longo'] if longo else d['teste']
            historico = abm.treinar(modelo, treino[0], treino[1], epocas=30,
                                    lr=0.003, tamanho_lote=128, semente=seed)
            pred = abm.prever(modelo, teste[0])
            item = {'acc': metrica(pred, teste[1]), 'params': abm.contar_parametros(modelo),
                    'perda_final': historico[-1]}
            if not longo:
                item['acc_sem_repeticao'] = metrica(pred, teste[1], ineditas)
            if nome == 'completo':
                item.update(diagnostico(modelo, Xt, pt, gap, k))
            if nome == 'sem_posicao':
                item['concordancia_maioria'] = metrica(pred, regra_da_maioria(Xt, k))
            if nome == 'posicoes_restritas':
                for chave in ('teste_vistas', 'teste_nao_vistas'):
                    xx, yy, _ = d[chave]
                    item[chave] = metrica(abm.prever(modelo, xx), yy)
            if nome == 'rnn_longo':
                distancia = 40 - (teste[2] - gap)
                ordem = np.argsort(distancia, kind='stable')
                perto, longe = np.array_split(ordem, 2)
                item['metade_perto'] = metrica(pred, teste[1], perto)
                item['metade_longe'] = metrica(pred, teste[1], longe)
                item['n_por_metade'] = [len(perto), len(longe)]
            r[nome] = item
            print(f'  acuracia={item["acc"]:.4f}', flush=True)
        resultado['seeds'].append(r)
    resultado['ambiente'] = {'python': platform.python_version(), 'torch': torch.__version__,
                             'threads': 2, 'minutos': round((time.time()-inicio)/60, 2)}
    destino = Path(destino) if destino else ROOT / 'resultados_caderno.json'
    destino.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding='utf-8')
    return resultado


if __name__ == '__main__':
    executar()
