"""Valida e executa o notebook sem alterar os hiperparametros."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sem-instalar', action='store_true',
                        help='Usa as dependencias ja instaladas.')
    parser.add_argument('--somente-testes', action='store_true',
                        help='Valida o codigo sem executar os experimentos.')
    args = parser.parse_args(argv)
    env = os.environ.copy()
    env.setdefault('OMP_NUM_THREADS', '2')
    env.setdefault('MKL_NUM_THREADS', '2')

    def run(*command):
        subprocess.run([sys.executable, *command], cwd=ROOT, env=env, check=True)

    if not args.sem_instalar:
        run('-m', 'pip', 'install', '-r', 'requirements.txt')
    run('-m', 'pytest', 'testes', '-q')
    if args.somente_testes:
        print('Testes aprovados. Experimentos nao executados.')
        return
    run('-m', 'jupyter', 'nbconvert', '--to', 'notebook', '--execute', '--inplace',
        '--ExecutePreprocessor.timeout=3600', 'ponderada.ipynb')
    if not (ROOT / 'resultados.json').is_file():
        raise RuntimeError('Notebook nao gerou resultados.json')
    print('Testes aprovados e notebook executado. Confira resultados.json.')


if __name__ == '__main__':
    main()
