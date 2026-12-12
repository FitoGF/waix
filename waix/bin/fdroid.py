#!/usr/bin/env python3
import argparse
import json
import os
import sys
import time
import urllib.request
import hashlib
import subprocess

CACHE_DIR = os.path.expanduser('~/waix/cache/fdroid')
CACHE_FILE = os.path.join(CACHE_DIR, 'index-v2.json')
URL = 'https://f-droid.org/repo/index-v2.json'

def ensure_index():
    os.makedirs(CACHE_DIR, exist_ok=True)
    needs_download = False
    if not os.path.exists(CACHE_FILE):
        needs_download = True
    else:
        mtime = os.path.getmtime(CACHE_FILE)
        if time.time() - mtime > 86400:
            needs_download = True
    if needs_download:
        sys.stderr.write('Descargando index-v2.json de F-Droid...\n')
        req = urllib.request.Request(URL, headers={'User-Agent': 'Waix/1.0'})
        with urllib.request.urlopen(req, timeout=120) as resp, open(CACHE_FILE + '.tmp', 'wb') as f:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                f.write(chunk)
        os.replace(CACHE_FILE + '.tmp', CACHE_FILE)
        sys.stderr.write('Descarga completada.\n')
    with open(CACHE_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_localized(field_dict):
    if not isinstance(field_dict, dict):
        return str(field_dict or '')
    if 'es' in field_dict:
        return field_dict['es']
    if 'en-US' in field_dict:
        return field_dict['en-US']
    if field_dict:
        return next(iter(field_dict.values()))
    return ''

def get_latest_version(pkg_info):
    versions = pkg_info.get('versions', {})
    best_v = None
    best_vcode = -1
    for vinfo in versions.values():
        manifest = vinfo.get('manifest', {})
        vcode = manifest.get('versionCode', -1)
        if vcode > best_vcode:
            best_vcode = vcode
            best_v = vinfo
    return best_v

def cmd_buscar(args):
    data = ensure_index()
    packages = data.get('packages', {})
    query = args.texto.lower()
    matches = []
    for pkg_id, pkg_info in packages.items():
        meta = pkg_info.get('metadata', {})
        name = get_localized(meta.get('name', ''))
        summary = get_localized(meta.get('summary', ''))
        search_space = f'{pkg_id} {name} {summary}'.lower()
        if query in search_space:
            best_vname = '?'
            best_vcode = -1
            versions = pkg_info.get('versions', {})
            if isinstance(versions, dict):
                for vinfo in versions.values():
                    manifest = vinfo.get('manifest', {})
                    vcode = manifest.get('versionCode', -1)
                    if vcode > best_vcode:
                        best_vcode = vcode
                        best_vname = manifest.get('versionName', '?')
            matches.append((pkg_id, name, best_vname, summary))
    for pkg_id, name, vname, summary in matches[:args.n]:
        print(f'{pkg_id} | {name} | {vname} | {summary}')

def do_bajar(pkg_id):
    data = ensure_index()
    packages = data.get('packages', {})
    if pkg_id not in packages:
        print(f'Paquete {pkg_id} no encontrado')
        sys.exit(1)
    pkg_info = packages[pkg_id]
    vinfo = get_latest_version(pkg_info)
    if not vinfo:
        print(f'No hay versiones para {pkg_id}')
        sys.exit(1)
    manifest = vinfo.get('manifest', {})
    file_info = vinfo.get('file', {})
    vname = manifest.get('versionName', 'unknown')
    fname = file_info.get('name', '')
    expected_sha256 = file_info.get('sha256', '')
    if not fname:
        print('No se encontró archivo APK')
        sys.exit(1)
    url = 'https://f-droid.org/repo' + fname
    out_dir = os.path.expanduser('~/storage/downloads/Waix/apps')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f'{pkg_id}_{vname}.apk')
    sys.stderr.write(f'Descargando {url} ...\n')
    req = urllib.request.Request(url, headers={'User-Agent': 'Waix/1.0'})
    h = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=120) as resp, open(out_path, 'wb') as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            h.update(chunk)
            f.write(chunk)
    actual_sha256 = h.hexdigest()
    if actual_sha256 != expected_sha256:
        os.remove(out_path)
        print(f'Error: Hash mismatch! Esperado {expected_sha256}, obtenido {actual_sha256}')
        sys.exit(1)
    print(f'Hash OK\n{out_path}')
    return out_path

def do_instalar(pkg_id):
    path = do_bajar(pkg_id)
    subprocess.run(['termux-open', '--content-type', 'application/vnd.android.package-archive', path])

def main():
    parser = argparse.ArgumentParser(description='Herramienta F-Droid de Waix')
    subparsers = parser.add_subparsers(dest='cmd', required=True)
    p_buscar = subparsers.add_parser('buscar')
    p_buscar.add_argument('texto', help='Texto a buscar')
    p_buscar.add_argument('-n', type=int, default=8, help='Límite de resultados')
    p_bajar = subparsers.add_parser('bajar')
    p_bajar.add_argument('paquete')
    p_inst = subparsers.add_parser('instalar')
    p_inst.add_argument('paquete')
    args = parser.parse_args()
    if args.cmd == 'buscar':
        cmd_buscar(args)
    elif args.cmd == 'bajar':
        do_bajar(args.paquete)
    elif args.cmd == 'instalar':
        do_instalar(args.paquete)

if __name__ == '__main__':
    main()
