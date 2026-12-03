import numpy as np
import pytest
import torch

from experimentos_caderno import mascara_ineditas, diagnostico
from modelo_caderno import com_leitura, TransformerLeitura, RNNLeitura


def test_leitura_distinta_sem_mutar_entrada():
    x = torch.tensor([[0, 1, 2, 0]])
    assert com_leitura(x, 2).tolist() == [[0, 1, 2, 0, 3]]
    assert x.tolist() == [[0, 1, 2, 0]]


@pytest.mark.parametrize('escalar', [False, True])
def test_formas_gradientes_e_posicoes_fixas(escalar):
    torch.manual_seed(0)
    modelo = TransformerLeitura(2, escalar=escalar)
    x = torch.tensor([[0, 1, 2, 0], [1, 2, 0, 1]])
    logits, mapas = modelo(x, devolver_atencao=True)
    assert logits.shape == (2, 2)
    assert len(mapas) == 2
    assert mapas[0].shape == (2, 2, 5, 5)
    assert torch.allclose(mapas[0].sum(-1), torch.ones(2, 2, 5))
    assert 'posicoes' not in dict(modelo.named_parameters())
    logits.square().sum().backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in modelo.parameters())


def test_sem_posicao_invariante_a_permutacao():
    torch.manual_seed(0)
    modelo = TransformerLeitura(2, escala=0).eval()
    x = torch.tensor([[0, 1, 2, 0]])
    assert torch.allclose(modelo(x), modelo(x[:, [2, 0, 3, 1]]), atol=1e-6)


def test_escalar_mapeia_a_b_m_leitura_para_1_2_3_4():
    modelo = TransformerLeitura(2, escalar=True)
    entradas = []
    handle = modelo.entrada.register_forward_pre_hook(lambda _, args: entradas.append(args[0]))
    modelo(torch.tensor([[0, 1, 2]]))
    handle.remove()
    assert entradas[0].flatten().tolist() == [1., 2., 3., 4.]


def test_mascara_exclui_apenas_sequencias_identicas():
    treino = np.array([[0, 2, 1], [1, 0, 2]])
    teste = np.array([[0, 2, 1], [1, 2, 0], [1, 0, 2]])
    assert mascara_ineditas(treino, teste).tolist() == [False, True, False]


def test_diagnostico_atencao_confere_indices_e_preserva_dados():
    torch.manual_seed(0)
    modelo = TransformerLeitura(2)
    x = np.array([[0, 1, 2, 1], [1, 0, 1, 2]])
    p = np.array([2, 3])
    copia = x.copy()
    r = diagnostico(modelo, x, p, 2, 2)
    with torch.no_grad():
        _, mapas = modelo(torch.as_tensor(x), devolver_atencao=True)
    for camada, mapa in enumerate(mapas):
        esperado = torch.stack([mapa[i, :, -1, p[i]-2] for i in range(2)]).mean(0)
        assert np.allclose(r['atencao'][camada]['leitura_para_alvo'], esperado.numpy())
    assert r['uniforme'] == .2
    assert np.array_equal(x, copia)
    for chave in ('troca_alvo_muda', 'troca_alvo_segue', 'troca_controle_muda'):
        assert 0 <= r[chave] <= 1


def test_rnn_recebe_token_final():
    modelo = RNNLeitura(2)
    entradas = []
    handle = modelo.embedding.register_forward_pre_hook(lambda _, args: entradas.append(args[0]))
    assert modelo(torch.tensor([[0, 2, 1]])).shape == (1, 2)
    handle.remove()
    assert entradas[0].tolist() == [[0, 2, 1, 3]]
