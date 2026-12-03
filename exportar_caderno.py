"""Exporta o HTML preenchido para PDF usando Chrome ou Edge instalado."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


def exportar(canal='msedge', nome='caderno'):
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=canal, headless=True)
        page = browser.new_page(viewport={'width': 1100, 'height': 1200},
                                timezone_id='America/Sao_Paulo')
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto((ROOT / f'{nome}.html').as_uri())
        page.wait_for_selector('textarea.campo')
        vazios = page.locator('.page .campo').evaluate_all(
            '(campos)=>campos.filter(c=>!c.value.trim()).map(c=>c.dataset.id||c.id)')
        if errors or vazios:
            raise RuntimeError(f'Erros JavaScript: {errors}; campos vazios: {vazios}')
        page.emulate_media(media='print')
        page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
        medidas = page.locator('section.page').evaluate_all(
            '(pages)=>pages.map(p=>({id:p.id,altura:p.getBoundingClientRect().height}))')
        print(medidas)
        if any(m['altura'] > 1122 for m in medidas):
            raise RuntimeError('Uma pagina ultrapassa A4; ajuste o CSS antes de exportar.')
        page.pdf(path=str(ROOT / f'{nome}.pdf'), format='A4',
                 print_background=True, prefer_css_page_size=True)
        browser.close()
    return medidas


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--canal', default='msedge', choices=['msedge', 'chrome'])
    parser.add_argument('--nome', default='caderno', choices=['caderno', 'caderno_complementar'])
    args = parser.parse_args()
    exportar(args.canal, args.nome)
