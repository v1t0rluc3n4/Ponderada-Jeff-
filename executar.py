"""Instala dependencias, valida e executa o notebook sem alterar hiperparametros."""
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
os.chdir(root)
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

def run(*args):
    subprocess.run([sys.executable, *args], check=True)

run("-m", "pip", "install", "-r", "requirements.txt")
run("-m", "pytest", "testes", "-q")
run("-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
    "--ExecutePreprocessor.timeout=3600", "ponderada.ipynb")
assert (root / "resultados.json").is_file(), "Notebook nao gerou resultados.json"
print("Testes aprovados e notebook executado. Confira resultados.json e preencha o caderno.")
