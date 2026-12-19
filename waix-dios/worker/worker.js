const RAW_BASE = "https://raw.githubusercontent.com/FitoGF/waix/master/waix-dios";
const MANIFEST_URL = `${RAW_BASE}/manifest.json`;
const CLONAR_URL = `${RAW_BASE}/clonar.sh`;
const VERSION = "1.0.0";
const VALID_PROFILES = ["telefono-6gb", "pc-cpu", "pc-gpu", "nube"];

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data, null, 2) + "\n", {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "access-control-allow-origin": "*",
      "cache-control": "public, max-age=60"
    }
  });
}

function selectProfile(url) {
  const perfilParam = (url.searchParams.get("perfil") || "").trim().toLowerCase();
  if (perfilParam) {
    if (!VALID_PROFILES.includes(perfilParam)) {
      return { error: `Perfil no válido: ${perfilParam}. Opciones: ${VALID_PROFILES.join(", ")}` };
    }
    return { perfil: perfilParam, criterio: "perfil_explicito" };
  }

  const os = (url.searchParams.get("os") || "").trim().toLowerCase();
  const ramGb = Number(url.searchParams.get("ram_gb") || "0");
  const gpuGb = Number(url.searchParams.get("gpu_gb") || "0");

  if (os === "nube" || os === "cloud" || os === "server") {
    return { perfil: "nube", criterio: `os=${os}` };
  }
  if (os.includes("android") || os.includes("termux") || (ramGb > 0 && ramGb <= 6)) {
    return { perfil: "telefono-6gb", criterio: `os=${os || "auto"},ram_gb=${ramGb}` };
  }
  if (gpuGb >= 8 && (ramGb === 0 || ramGb >= 12)) {
    return { perfil: "pc-gpu", criterio: `os=${os || "auto"},ram_gb=${ramGb},gpu_gb=${gpuGb}` };
  }
  return { perfil: "pc-cpu", criterio: `os=${os || "auto"},ram_gb=${ramGb},gpu_gb=${gpuGb}` };
}

async function fetchManifest() {
  const res = await fetch(MANIFEST_URL, {
    cf: { cacheTtl: 60, cacheEverything: true }
  });
  if (!res.ok) {
    throw new Error(`No se pudo leer manifest.json (${res.status})`);
  }
  return res.json();
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = url.origin;

    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: {
          "access-control-allow-origin": "*",
          "access-control-allow-methods": "GET, OPTIONS",
          "access-control-allow-headers": "content-type"
        }
      });
    }

    if (request.method !== "GET") {
      return jsonResponse({ ok: false, error: "Solo se admite GET" }, 405);
    }

    // /health: estado y versión del commit desplegado (Opción A, votación 20261219-104332).
    // No depende de GitHub, así responde aunque raw.githubusercontent.com falle.
    if (url.pathname === "/health") {
      if (request.method !== "GET" && request.method !== "HEAD") {
        return new Response(JSON.stringify({ ok: false, error: "Solo se admite GET" }, null, 2) + "\n", {
          status: 405,
          headers: {
            "content-type": "application/json; charset=utf-8",
            "access-control-allow-origin": "*",
            "cache-control": "no-store"
          }
        });
      }
      const commit = typeof env?.GITHUB_COMMIT === "string" ? env.GITHUB_COMMIT.trim() : "";
      const cuerpo = {
        ok: true,
        servicio: "waix-dios",
        version: VERSION,
        commit: commit || null,
        commit_corto: commit ? commit.slice(0, 7) : null,
        rama: "master",
        repositorio: "FitoGF/waix",
        timestamp_utc: new Date().toISOString()
      };
      return new Response(JSON.stringify(cuerpo, null, 2) + "\n", {
        status: 200,
        headers: {
          "content-type": "application/json; charset=utf-8",
          "access-control-allow-origin": "*",
          "cache-control": "no-store"
        }
      });
    }

    try {
      if (url.pathname === "/" || url.pathname === "") {
        const manifest = await fetchManifest();
        return jsonResponse({
          ok: true,
          servicio: "waix-dios",
          version: manifest.version,
          perfiles_disponibles: Object.keys(manifest.perfiles || {}),
          endpoints: {
            estado: `${origin}/`,
            manifiesto: `${origin}/api/manifiesto?ram_gb=6&os=android&gpu_gb=0`,
            clonar: `${origin}/clonar?perfil=pc-cpu`
          },
          ejemplo_clonar: `curl -fsSL "${origin}/clonar?perfil=pc-cpu" | bash`
        });
      }

      if (url.pathname === "/api/manifiesto") {
        const sel = selectProfile(url);
        if (sel.error) {
          return jsonResponse({ ok: false, error: sel.error }, 400);
        }
        const manifest = await fetchManifest();
        const perfilEntry = manifest.perfiles?.[sel.perfil];
        if (!perfilEntry) {
          return jsonResponse({ ok: false, error: `Perfil no encontrado en manifest: ${sel.perfil}` }, 404);
        }
        const archivos = [...(manifest.core || []), perfilEntry];
        return jsonResponse({
          ok: true,
          nombre: manifest.nombre,
          version: manifest.version,
          perfil_seleccionado: sel.perfil,
          criterio: sel.criterio,
          base_raw_url: manifest.base_raw_url,
          rollback: manifest.rollback,
          archivos,
          comando_clonar: `curl -fsSL "${origin}/clonar?perfil=${sel.perfil}" | bash`
        });
      }

      if (url.pathname === "/clonar") {
        const sel = selectProfile(url);
        if (sel.error) {
          return new Response(`# Error: ${sel.error}\nexit 1\n`, {
            status: 400,
            headers: { "content-type": "text/plain; charset=utf-8" }
          });
        }
        const res = await fetch(CLONAR_URL, {
          cf: { cacheTtl: 60, cacheEverything: true }
        });
        if (!res.ok) {
          return new Response(`# Error obteniendo clonar.sh (${res.status})\nexit 1\n`, {
            status: 502,
            headers: { "content-type": "text/plain; charset=utf-8" }
          });
        }
        const script = await res.text();
        const cuerpo = script.replace(/^#!\/usr\/bin\/env bash\n?/, "");
        const header = [
          "#!/usr/bin/env bash",
          `export WAIX_PUERTA_DEFAULT="${origin}"`,
          `export WAIX_PERFIL_DEFAULT="${sel.perfil}"`,
          ""
        ].join("\n");
        return new Response(header + cuerpo, {
          status: 200,
          headers: {
            "content-type": "text/plain; charset=utf-8",
            "access-control-allow-origin": "*",
            "cache-control": "public, max-age=60"
          }
        });
      }

      return jsonResponse({ ok: false, error: "Ruta no encontrada" }, 404);
    } catch (err) {
      return jsonResponse({ ok: false, error: String(err?.message || err) }, 502);
    }
  }
};
