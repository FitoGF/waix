import os

nav_path = os.path.expanduser('~/waix/bin/navegador.py')
with open(nav_path, 'r', encoding='utf-8') as f:
    content = f.read()

old = '''def cmd_buscar(consulta):
    driver = None
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(consulta)}"
    try:
        driver = init_driver(captura=False)
        driver.get(url)
        results = []
        elements = driver.find_elements(By.CSS_SELECTOR, '.result__body')
        for el in elements[:5]:
            try:
                t_el = el.find_element(By.CSS_SELECTOR, '.result__title a')
                title = t_el.text.strip()
                link = t_el.get_attribute('href')
                results.append((title, link))
            except Exception:
                continue
        if not results:
            links = driver.find_elements(By.CSS_SELECTOR, 'a.result__url')
            for l in links[:5]:
                results.append((l.text.strip(), l.get_attribute('href')))
                
        log_event('buscar', url, {'consulta': consulta, 'resultados': len(results)})
        for idx, (t, l) in enumerate(results, 1):
            print(f"{idx}. {t}\n   {l}")
    finally:
        if driver:
            driver.quit()'''

new = '''def cmd_buscar(consulta):
    driver = None
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(consulta)}"
    try:
        driver = init_driver(captura=False)
        driver.get(url)
        results = []
        elements = driver.find_elements(By.CSS_SELECTOR, '.result__body')
        for el in elements[:5]:
            try:
                t_el = el.find_element(By.CSS_SELECTOR, '.result__title a')
                title = t_el.text.strip()
                link = t_el.get_attribute('href')
                results.append((title, link))
            except Exception:
                continue
        if not results:
            links = driver.find_elements(By.CSS_SELECTOR, 'a.result__url')
            for l in links[:5]:
                results.append((l.text.strip(), l.get_attribute('href')))
        
        if not results:
            title = driver.title
            body = driver.find_element(By.TAG_NAME, 'body').text
            snippet = body[:300]
            print(f"Título: {title}")
            print(f"Body (300): {snippet}")
            src = driver.page_source.lower()
            if any(c in src for c in ['captcha', 'recaptcha', 'hcaptcha', 'anomaly']):
                print("CAPTCHA: pedile al usuario")
                log_event('buscar', url, {'consulta': consulta, 'resultados': 0, 'captcha': True})
                return
            print("\nProbando respaldo lite.duckduckgo.com...")
            url2 = f"https://lite.duckduckgo.com/lite/?q={urllib.parse.quote(consulta)}"
            driver.get(url2)
            results = []
            for l in driver.find_elements(By.CSS_SELECTOR, 'a.result-link')[:5]:
                t = l.text.strip()
                h = l.get_attribute('href')
                if t and h:
                    results.append((t, h))
            log_event('buscar', url2, {'consulta': consulta, 'resultados': len(results), 'respaldo': True})
            if not results:
                print("Sin resultados en respaldo.")
                return
            for idx, (t, l) in enumerate(results, 1):
                print(f"{idx}. {t}\n   {l}")
            return

        log_event('buscar', url, {'consulta': consulta, 'resultados': len(results)})
        for idx, (t, l) in enumerate(results, 1):
            print(f"{idx}. {t}\n   {l}")
    finally:
        if driver:
            driver.quit()'''

if old in content:
    content = content.replace(old, new)
    with open(nav_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('navegador.py actualizado')
else:
    print('ERROR: bloque no encontrado')
    print('--- Buscando línea 126 ---')
    lines = content.split('\n')
    for i in range(125, min(155, len(lines))):
        print(f"{i+1}: {lines[i]}")
