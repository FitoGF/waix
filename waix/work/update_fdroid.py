with open('/data/data/com.termux/files/home/waix/bin/fdroid.py', 'r') as f:
    code = f.read()

new_methods = '''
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

def do_bajar(pkg_id):
    data = ensure_index()
    packages = data.get('packages', {})
    if pkg_id not in packages:
        print(f"Paquete {pkg_id} no encontrado")
        sys.exit(1)
    pkg_info = packages[pkg_id]
    vinfo = get_latest_version(pkg_info)
    if not vinfo:
        print(f"No hay versiones para {pkg_id}")
        sys.exit(1)
    manifest = vinfo.get('manifest', {})
    file_info = vinfo.get('file', {})
    vname = manifest.get('versionName', 'unknown')
    fname = file_info.get('name', '')
    expected_sha256 = file_info.get('sha256', '')
    if not fname:
        print("No se encontró archivo APK")
        sys.exit(1)
    url = 'https://f-droid.org/repo' + fname
    out_dir = os.path.expanduser('~/storage/downloads/Waix/apps')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{pkg_id}_{vname}.apk")
    sys.stderr.write(f"Descargando {url} ...\n")
    req = urllib.request.Request(url, headers={'User-Agent': 'Waix/1.0'})
    import hashlib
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
        print(f"Error: Hash mismatch! Esperado {expected_sha256}, obtenido {actual_sha256}")
        sys.exit(1)
    print(f"Hash OK\n{out_path}")
    return out_path

def do_instalar(pkg_id):
    path = do_bajar(pkg_id)
    import subprocess
    subprocess.run(['termux-open', '--content-type', 'application/vnd.android.package-archive', path])
'''

if 'def do_bajar' not in code:
    # Insert before main
    parts = code.split('def main():')
    code = parts[0] + new_methods + '\ndef main():' + parts[1]
    # Add subparsers
    code = code.replace("subparsers = parser.add_subparsers(dest='cmd', required=True)", "subparsers = parser.add_subparsers(dest='cmd', required=True)\n    p_bajar = subparsers.add_parser('bajar')\n    p_bajar.add_argument('paquete')\n    p_bajar.add_argument('instalar', nargs='?')\n    p_inst = subparsers.add_parser('instalar')\n    p_inst.add_argument('paquete')")
    code = code.replace("if args.cmd == 'buscar':\n        cmd_buscar(args)", "if args.cmd == 'buscar':\n        cmd_buscar(args)\n    elif args.cmd == 'bajar':\n        do_bajar(args.paquete)\n    elif args.cmd == 'instalar':\n        do_instalar(args.paquete)")

with open('/data/data/com.termux/files/home/waix/bin/fdroid.py', 'w') as f:
    f.write(code)
print("Actualización aplicada")
