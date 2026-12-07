"""Roda um teste de jornada (.js) no app real, num navegador sem tela, e imprime o que ele devolve.

Uso: APP_RAIZ=<pasta do app> python rodar_no_navegador.py <teste.js> [pagina]
O teste é uma expressão JS (pode ser async) que faz o caminho da pessoa e devolve "FALHOU: <o que ela vê>"
enquanto o defeito existe, ou "PASSOU" depois do conserto. Serve a pasta acima de APP_RAIZ numa porta livre,
abre <pasta do app>/index.html, espera o JS do app e avalia o teste. Exit 0 se o teste rodou e devolveu texto;
erro na página ou teste sem resposta vira exit 1.
"""
import functools
import http.server
import os
import sys
import threading

from playwright.sync_api import sync_playwright


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    prova = os.path.join(aqui, sys.argv[1]) if len(sys.argv) > 1 else sys.exit("uso: rodar_no_navegador.py <teste.js> [pagina]")
    raiz = os.environ.get("APP_RAIZ") or sys.exit("APP_RAIZ não definido (pasta do app)")
    # o app pede os arquivos pelo nome da pasta (/web/js/...): serve a pasta de cima e abre <pasta>/index.html
    raiz = os.path.abspath(raiz)
    pagina = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(raiz) + "/index.html"
    raiz = os.path.dirname(raiz)
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    serv = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=raiz))
    threading.Thread(target=serv.serve_forever, daemon=True).start()
    with open(prova, encoding="utf-8") as fh:
        codigo = fh.read()
    with sync_playwright() as pw:
        try:
            nav = pw.chromium.launch()
        except Exception:   # versão do pacote e do navegador baixado diferentes: usa o que já está em disco
            import glob
            base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "ms-playwright")
            achados = sorted(glob.glob(os.path.join(base, "chromium_headless_shell-*", "*", "chrome-headless-shell.exe"))
                             + glob.glob(os.path.join(base, "chromium-*", "*", "chrome.exe")))
            if not achados:
                raise
            nav = pw.chromium.launch(executable_path=achados[-1])
        pg = nav.new_page()
        pg.goto(f"http://127.0.0.1:{serv.server_address[1]}/{pagina}", wait_until="load")
        pg.wait_for_timeout(500)
        try:
            saida = pg.evaluate(codigo)
        except Exception as e:  # erro do teste ou do app: não rodou, nunca vale como falha provada
            nav.close()
            serv.shutdown()
            sys.exit(f"o teste quebrou na página: {str(e)[:300]}")
        nav.close()
    serv.shutdown()
    if not saida:
        sys.exit("a prova não devolveu nada")
    print(saida)


if __name__ == "__main__":
    main()
