"""Verifica o fluxo sem reinstalar pacotes ou treinar modelos."""
import subprocess
import sys
from unittest.mock import Mock

import pytest

import executar


def test_somente_testes_respeita_ambiente_e_diretorio(monkeypatch):
    run = Mock()
    monkeypatch.setattr(executar.subprocess, 'run', run)
    monkeypatch.setenv('OMP_NUM_THREADS', '3')
    executar.main(['--sem-instalar', '--somente-testes'])
    run.assert_called_once()
    args, kwargs = run.call_args
    assert args[0] == [sys.executable, '-m', 'pytest', 'testes', '-q']
    assert kwargs['cwd'] == executar.ROOT
    assert kwargs['check'] is True
    assert kwargs['env']['OMP_NUM_THREADS'] == '3'


def test_falha_nos_testes_impede_notebook(monkeypatch):
    run = Mock(side_effect=subprocess.CalledProcessError(1, 'pytest'))
    monkeypatch.setattr(executar.subprocess, 'run', run)
    with pytest.raises(subprocess.CalledProcessError):
        executar.main(['--sem-instalar'])
    run.assert_called_once()


def test_notebook_precisa_gerar_resultados(monkeypatch, tmp_path):
    run = Mock()
    monkeypatch.setattr(executar.subprocess, 'run', run)
    monkeypatch.setattr(executar, 'ROOT', tmp_path)
    with pytest.raises(RuntimeError, match='nao gerou resultados.json'):
        executar.main(['--sem-instalar'])
    assert run.call_count == 2
    assert run.call_args.args[0][:3] == [sys.executable, '-m', 'nbconvert']
