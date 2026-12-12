#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

EVENTS_FILE = os.path.expanduser('~/.waix/events.jsonl')
DOWNLOAD_DIR = os.path.expanduser('~/storage/downloads/Waix') if os.path.exists(os.path.expanduser('~/storage/downloads')) else os.path.expanduser('~/waix/www/descargas')

def get_mem_available_mb():
    try:
        with open('/proc/meminfo', 'r') as f:
            for line in f:
                if line.startswith('MemAvailable:'):
                    return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 0

def check_ram():
    avail = get_mem_available_mb()
    if avail < 600:
        sh_script = os.path.expanduser('~/waix/bin/ram.sh')
        if os.path.exists(sh_script):
            try:
                subprocess.run(['sh', sh_script, 'liberar'], check=False)
            except Exception:
                pass
    return avail

def log_event(accion, url, detalle):
    try:
        os.makedirs(os.path.dirname(EVENTS_FILE), exist_ok=True)
        ev = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "tipo": "navegador",
            "accion": accion,
            "url": url,
            "detalle": detalle
        }
        with open(EVENTS_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(ev, ensure_ascii=False) + '\n')
    except Exception:
        pass

def init_driver(captura=False):
    prefix = os.environ.get('PREFIX', '/data/data/com.termux/files/usr')
    chromium_bin = os.path.join(prefix, 'bin', 'chromium-browser')
    chromedriver_bin = os.path.join(prefix, 'bin', 'chromedriver')
    
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    
    options = Options()
    options.binary_location = chromium_bin
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-gpu')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--single-process')
    options.add_argument('--window-size=1080,1600')
    
    if not captura:
        options.add_argument('--blink-settings=imagesEnabled=false')
        
    prefs = {
        "download.default_directory": DOWNLOAD_DIR,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    options.add_experimental_option("prefs", prefs)
    
    service = Service(chromedriver_bin)
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def cmd_texto(url):
    driver = None
    try:
        driver = init_driver(captura=False)
        driver.get(url)
        title = driver.title
        body = driver.find_element(By.TAG_NAME, 'body').text
        log_event('texto', url, {'titulo': title, 'len': len(body)})
        print(f"Título: {title}\n")
        print(body[:3000])
    finally:
        if driver:
            driver.quit()

def cmd_captura(url):
    driver = None
    out_dir = os.path.expanduser('~/waix/www')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, 'captura.png')
    try:
        driver = init_driver(captura=True)
        driver.get(url)
        time.sleep(2)
        driver.save_screenshot(out_path)
        log_event('captura', url, {'ruta': out_path})
        print(f"Captura guardada en: {out_path}")
    finally:
        if driver:
            driver.quit()

def cmd_descargar(url):
    driver = None
    try:
        driver = init_driver(captura=False)
        driver.get(url)
        time.sleep(3)
        log_event('descargar', url, {'directorio': DOWNLOAD_DIR})
        print(f"Descarga iniciada en: {DOWNLOAD_DIR}")
    finally:
        if driver:
            driver.quit()


def captcha_handoff(driver, url):
    import time, json, os
    ts = int(time.time())
    png = os.path.expanduser(f"~/waix/work/captcha-{ts}.png")
    try:
        driver.save_screenshot(png)
    except Exception:
        pass
    
    hist_file = os.path.expanduser("~/.waix/history.jsonl")
    try:
        os.makedirs(os.path.dirname(hist_file), exist_ok=True)
        msg = {
            "t": time.time(),
            "role": "assistant",
            "text": f"🧩 Apareció un captcha en {url}. Toca Abrir en Chrome, resuélvelo y escribe listo.",
            "src": "navegador",
            "captcha": {"url": url, "png": png}
        }
        with open(hist_file, "a", encoding="utf-8") as hf:
            hf.write(json.dumps(msg, ensure_ascii=False) + "\n")
    except Exception:
        pass
        
    pending_file = os.path.expanduser("~/waix/work/captcha.pending")
    try:
        os.makedirs(os.path.dirname(pending_file), exist_ok=True)
        with open(pending_file, "w", encoding="utf-8") as pf:
            json.dump({"url": url, "png": png, "ts": ts}, pf)
    except Exception:
        pass
    try:
        import sys, os
        sys.path.insert(0, os.path.expanduser("~/waix/bin"))
        from notify import notificar
        notificar("🧩 Necesito tu ayuda con un captcha", "ayuda", url)
    except Exception:
        pass
        
    log_event("captcha", url, {"png": png})
    
    start_wait = time.time()
    while time.time() - start_wait < 600:
        if not os.path.exists(pending_file):
            return True
        time.sleep(3)
        
    if os.path.exists(pending_file):
        try:
            os.remove(pending_file)
        except Exception:
            pass
    return False

def cmd_buscar(consulta):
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
            body_txt = driver.find_element(By.TAG_NAME, 'body').text
            print("Título:", driver.title)
            print(body_txt[:300])
            if any(k in (driver.title + " " + body_txt).lower() for k in ["captcha", "anomaly", "blocked", "challenge", "bots use"]):
                if captcha_handoff(driver, url):
                    driver.get(url)
                else:
                    print("CAPTCHA sin resolver")
                    return
            lite_url = f"https://lite.duckduckgo.com/lite/?q={urllib.parse.quote(consulta)}"
            driver.get(lite_url)
            for a in driver.find_elements(By.CSS_SELECTOR, 'a.result-link')[:5]:
                results.append((a.text.strip(), a.get_attribute('href')))

        log_event('buscar', url, {'consulta': consulta, 'resultados': len(results)})
        for idx, (t, l) in enumerate(results, 1):
            print(f"{idx}. {t}\n   {l}")
    finally:
        if driver:
            driver.quit()

def cmd_acciones(url, archivo_json):
    driver = None
    try:
        with open(archivo_json, 'r', encoding='utf-8') as f:
            acciones = json.load(f)
            
        driver = init_driver(captura=False)
        driver.get(url)
        
        src = driver.page_source.lower()
        if any(c in src for c in ['captcha', 'recaptcha', 'hcaptcha', 'challenge', 'bots use']):
            log_event('acciones', url, {'error': 'captcha_detectado'})
            if captcha_handoff(driver, url):
                driver.get(url)
            else:
                print("CAPTCHA sin resolver")
                return
            
        for paso in acciones:
            if 'esperar' in paso:
                time.sleep(paso['esperar'])
            elif 'click' in paso:
                sel = paso['click']
                el = driver.find_element(By.CSS_SELECTOR, sel)
                el.click()
                log_event('acciones', url, {'click': sel})
            elif 'escribir' in paso:
                sel, txt = paso['escribir']
                el = driver.find_element(By.CSS_SELECTOR, sel)
                el.send_keys(txt)
                safe_txt = '[OCULTO]' if any(k in sel.lower() for k in ['pass', 'pwd', 'clave', 'token', 'cvv', 'pin']) else txt
                log_event('acciones', url, {'escribir': sel, 'texto': safe_txt})
                
            src = driver.page_source.lower()
            if any(c in src for c in ['captcha', 'recaptcha', 'hcaptcha', 'challenge', 'bots use']):
                log_event('acciones', url, {'error': 'captcha_detectado_intermedio'})
                if captcha_handoff(driver, url):
                    driver.get(url)
                else:
                    print("CAPTCHA sin resolver")
                    return
        print("Acciones ejecutadas con éxito")
    finally:
        if driver:
            driver.quit()

def main():
    parser = argparse.ArgumentParser(description="Navegador headless de Waix")
    sub = parser.add_subparsers(dest="cmd", required=True)
    
    p_txt = sub.add_parser("texto")
    p_txt.add_argument("url")
    
    p_cap = sub.add_parser("captura")
    p_cap.add_argument("url")
    
    p_dl = sub.add_parser("descargar")
    p_dl.add_argument("url")
    
    p_bus = sub.add_parser("buscar")
    p_bus.add_argument("consulta")
    
    p_act = sub.add_parser("acciones")
    p_act.add_argument("url")
    p_act.add_argument("archivo")
    
    args = parser.parse_args()
    
    ram_antes = check_ram()
    try:
        if args.cmd == "texto":
            cmd_texto(args.url)
        elif args.cmd == "captura":
            cmd_captura(args.url)
        elif args.cmd == "descargar":
            cmd_descargar(args.url)
        elif args.cmd == "buscar":
            cmd_buscar(args.consulta)
        elif args.cmd == "acciones":
            cmd_acciones(args.url, args.archivo)
    finally:
        ram_despues = get_mem_available_mb()
        print(f"\n[RAM] Antes: {ram_antes} MB | Después: {ram_despues} MB | Dif: {ram_despues - ram_antes} MB")

if __name__ == '__main__':
    main()
