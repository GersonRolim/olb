# Motor da OLB v1.1.0 · Copyright (c) 2026 Gerson Rolim e Sueli Rolim. Licença Apache 2.0 (SPDX: Apache-2.0). Caso sintético. Captura as telas do livro (Capítulo 25, seções 25.4 e 25.6).
import os, sys, threading, time, importlib.util
from playwright.sync_api import sync_playwright
os.environ['OLB_RELOGIO_FIXO'] = '1'
AQUI = os.path.dirname(os.path.abspath(__file__)); SAIDA = os.path.join(AQUI, 'telas')
s = importlib.util.spec_from_file_location('api', os.path.join(AQUI, 'api.py')); api = importlib.util.module_from_spec(s); s.loader.exec_module(api)
app = api.criar_app()
t = threading.Thread(target=lambda: app.run(host='127.0.0.1', port=5055, use_reloader=False), daemon=True); t.start(); time.sleep(1.2)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1100, 'height': 900}, device_scale_factor=2)
    pg.goto('http://127.0.0.1:5055/'); pg.wait_for_selector('.trilha')
    pg.screenshot(path=f'{SAIDA}/tela1_busca.png', full_page=True)
    pg.click('[data-aba=citador]'); pg.click('#bCitar'); pg.wait_for_selector('#saidaCitador .cartao')
    pg.screenshot(path=f'{SAIDA}/tela2_citador.png', full_page=True)
    pg.click('[data-aba=prec]'); pg.wait_for_selector('#saidaPrec .cartao')
    pg.screenshot(path=f'{SAIDA}/tela3_precedentes.png', full_page=True)
    pg.click('[data-aba=fila]'); pg.wait_for_selector('#saidaFila .cartao')
    pg.screenshot(path=f'{SAIDA}/tela4_fila_antes.png', full_page=True)
    pg.locator('#saidaFila input[id^=j_]').first.fill('Prazo do regulamento diverge da lei vigente; confirmo o conflito para revisão da norma.')
    pg.locator('#saidaFila button:has-text("Aprovar")').first.click(); time.sleep(0.8)
    pg.wait_for_selector('#saidaFila table')
    pg.screenshot(path=f'{SAIDA}/tela5_fila_depois.png', full_page=True)
    pg.click('[data-aba=painel]'); pg.wait_for_selector('#saidaPainel table'); time.sleep(0.5)
    pg.screenshot(path=f'{SAIDA}/tela6_painel.png', full_page=True)
    b.close()
print(sorted(os.listdir(SAIDA)))
