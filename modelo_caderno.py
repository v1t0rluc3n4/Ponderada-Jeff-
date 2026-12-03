"""Arquitetura complementar: leitura final e posições aleatórias fixas.

Adaptação explícita ao HTML; não é uma reconstrução do starter ausente.
"""
import torch
from torch import nn

from modelo import BlocoEncoder


def com_leitura(x, k):
    """Acrescenta o token k+1, distinto dos símbolos 0..k-1 e do M=k."""
    x = torch.as_tensor(x, dtype=torch.long)
    return torch.cat((x, torch.full((len(x), 1), k + 1, dtype=x.dtype,
                                  device=x.device)), dim=1)


class TransformerLeitura(nn.Module):
    def __init__(self, k, escala=1.0, escalar=False, comprimento_max=41):
        super().__init__()
        self.k = k
        self.escala = escala
        self.escalar = escalar
        self.entrada = nn.Linear(1, 32) if escalar else nn.Embedding(k + 2, 32)
        self.register_buffer('posicoes', torch.randn(comprimento_max, 32))
        self.blocos = nn.ModuleList([BlocoEncoder(32, 2, 64) for _ in range(2)])
        self.norm = nn.LayerNorm(32)
        self.saida = nn.Linear(32, k)

    def forward(self, x, devolver_atencao=False):
        x = com_leitura(x, self.k)
        if x.shape[1] > len(self.posicoes):
            raise ValueError('Sequencia excede o comprimento maximo com leitura')
        entrada = (x.float() + 1).unsqueeze(-1) if self.escalar else x
        h = self.entrada(entrada) + self.escala * self.posicoes[:x.shape[1]]
        mapas = []
        for bloco in self.blocos:
            h, pesos = bloco(h)
            mapas.append(pesos)
        logits = self.saida(self.norm(h)[:, -1])
        return (logits, mapas) if devolver_atencao else logits


class RNNLeitura(nn.Module):
    def __init__(self, k):
        super().__init__()
        self.k = k
        self.embedding = nn.Embedding(k + 2, 32)
        self.rnn = nn.RNN(32, 96, batch_first=True)
        self.saida = nn.Linear(96, k)

    def forward(self, x):
        h, _ = self.rnn(self.embedding(com_leitura(x, self.k)))
        return self.saida(h[:, -1])
