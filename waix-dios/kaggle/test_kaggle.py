import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


CARPETA = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("kaggle_waix", CARPETA / "correr_prueba_kaggle.py")
kaggle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kaggle)


class PruebasKaggle(unittest.TestCase):
    def test_perfiles_en_limites(self):
        gib = 1024**3
        self.assertEqual(kaggle.elegir_perfil({"ram_total_bytes": 12 * gib, "gpu_vram_bytes": [8 * gib]})[0], "pc-gpu")
        self.assertEqual(kaggle.elegir_perfil({"ram_total_bytes": 12 * gib - 1, "gpu_vram_bytes": [8 * gib]})[0], "nube")
        self.assertEqual(kaggle.elegir_perfil({"ram_total_bytes": 12 * gib, "gpu_vram_bytes": [8 * gib - 1]})[0], "nube")
        self.assertEqual(kaggle.elegir_perfil({"ram_total_bytes": 12 * gib, "gpu_vram_bytes": []})[0], "nube")

    def test_rechaza_hash_y_rutas_invalidas(self):
        with tempfile.TemporaryDirectory() as temporal:
            origen = Path(temporal) / "origen"
            shutil.copytree(CARPETA.parent / "core", origen / "core", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(CARPETA.parent / "profiles", origen / "profiles")
            manifiesto = json.loads((CARPETA.parent / "manifest.json").read_text())
            (origen / "manifest.json").write_text(json.dumps(manifiesto))
            (origen / "core" / "identidad.txt").write_text("alterado")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                kaggle.preparar(origen, Path(temporal) / "destino", "local")
            manifiesto["core"][0]["ruta"] = "../fuera"
            (origen / "manifest.json").write_text(json.dumps(manifiesto))
            with self.assertRaisesRegex(ValueError, "Ruta"):
                kaggle.preparar(origen, Path(temporal) / "destino", "local")

    def test_aislamiento_heredado(self):
        codigo = (
            "import subprocess,sys; "
            "p=subprocess.run([sys.executable,'-c','import socket; socket.socket()'],capture_output=True); "
            "sys.exit(0 if p.returncode and b'PermissionError' in p.stderr else 1)"
        )
        proceso = subprocess.run([sys.executable, "-c", codigo], preexec_fn=kaggle.aislar_red, timeout=10)
        self.assertEqual(proceso.returncode, 0)

    def test_local_sin_red_y_reporte(self):
        with tempfile.TemporaryDirectory() as temporal:
            anterior = os.getcwd()
            try:
                os.chdir(temporal)
                with mock.patch.object(kaggle, "descargar", side_effect=AssertionError("red")), \
                     mock.patch.object(kaggle, "revision_upstream", side_effect=AssertionError("red")):
                    self.assertEqual(kaggle.main(["--modo-local"]), 0)
                reporte = json.loads(Path("reporte_kaggle.json").read_text())
            finally:
                os.chdir(anterior)
        self.assertEqual(reporte["prueba"]["aprobadas"], 10)
        self.assertEqual(reporte["prueba"]["total"], 10)
        self.assertEqual(reporte["origen"], "checkout_local")
        self.assertNotIn(str(Path.home()), json.dumps(reporte))


if __name__ == "__main__":
    unittest.main()
