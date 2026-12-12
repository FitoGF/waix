package com.waix.body;

import android.Manifest;
import android.media.projection.MediaProjectionManager;
import android.content.Intent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.IntentFilter;
import android.os.Build;
import android.content.ComponentName;
import android.os.Parcelable;
import java.util.ArrayList;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.CountDownLatch;
import android.util.Base64;
import android.content.ContentResolver;
import android.content.ClipboardManager;
import android.content.ClipData;
import android.net.Uri;
import android.os.Bundle;
import android.os.Looper;
import android.webkit.PermissionRequest;
import android.webkit.JavascriptInterface;
import android.widget.Toast;
import androidx.core.content.FileProvider;
import java.io.*;
import java.net.*;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.appcompat.app.AppCompatActivity;

public class MainActivity extends AppCompatActivity {
    static volatile boolean visible = false;
    private WebView webView;
    private ValueCallback<Uri[]> fileCb;
    private static final int PICK = 42;
    /** 25/11 FitoGF: 📎 abre directo las fotos recientes; mantener presionado = otros archivos. */
    private volatile boolean forzarArchivos = false;
    private volatile boolean pidioFotos = false;
    private volatile String pendingShareJson = null;
    private volatile boolean pageReady = false;
    private static final int REQ_SCREEN = 77;
    private BroadcastReceiver screenStateRx;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);
        requestPermissions(android.os.Build.VERSION.SDK_INT >= 33 ? new String[]{Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO, "android.permission.POST_NOTIFICATIONS"} : new String[]{Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO}, 1);
        try { startForegroundService(new Intent(this, NotifyService.class)); } catch (Exception ignored) { }

        webView = findViewById(R.id.webview);
        if (webView instanceof WaixWebView) {
            ((WaixWebView) webView).setPegadoListener((uri, mime) -> {
                // 18/11 FitoGF fix: leer URI ANTES de devolver (WaixWebView suelta el permiso al salir)
                final Uri u = uri; final String m = mime;
                final String[] box = new String[1];
                final CountDownLatch done = new CountDownLatch(1);
                Thread th = new Thread(() -> {
                    try { box[0] = leerContenidoUri(u, m); }
                    catch (Exception e) { box[0] = jsonErr("error: " + e.getMessage()); }
                    finally { done.countDown(); }
                });
                th.start();
                try { done.await(12, TimeUnit.SECONDS); } catch (InterruptedException e) { box[0] = jsonErr("interrupted"); }
                final String json = box[0] != null ? box[0] : jsonErr("timeout leyendo pegado");
                if (webView != null) {
                    String b64 = Base64.encodeToString(json.getBytes(java.nio.charset.StandardCharsets.UTF_8), Base64.NO_WRAP);
                    // ya estamos en hilo de input; postear al UI del WebView
                    webView.post(() -> webView.evaluateJavascript(
                            "(function(){try{var j=JSON.parse(atob('"+b64+"'));if(window.waixRecibirPegadoNative)window.waixRecibirPegadoNative(j); else alert('pegado sin handler');}catch(e){alert('pegado: '+e);}})()",
                            null));
                }
                boolean ok = json.indexOf("\"ok\":true") >= 0;
                if (!ok) {
                    runOnUiThread(() -> Toast.makeText(MainActivity.this, "No pude pegar: " + json, Toast.LENGTH_LONG).show());
                }
                return ok;
            });
        }
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setLoadWithOverviewMode(true);
        settings.setUseWideViewPort(true);
        settings.setAllowFileAccess(false);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);

        webView.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView view, String url) {
                pageReady = true;
                flushShare();
            }
        });
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (fileCb != null) fileCb.onReceiveValue(null);
                fileCb = cb;
                boolean multi = p != null && p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE;
                boolean soloArch = forzarArchivos;
                forzarArchivos = false;
                if (p != null && p.getAcceptTypes() != null) for (String t : p.getAcceptTypes())
                    if (t != null && (t.startsWith("audio") || t.startsWith("application") || t.startsWith("text"))) soloArch = true;
                if (!soloArch && Build.VERSION.SDK_INT >= 33) {
                    Intent pick = new Intent(android.provider.MediaStore.ACTION_PICK_IMAGES);
                    if (multi) pick.putExtra(android.provider.MediaStore.EXTRA_PICK_IMAGES_MAX,
                            Math.min(20, android.provider.MediaStore.getPickImagesMaxLimit()));
                    try { startActivityForResult(pick, PICK); return true; } catch (Exception e) { }
                }
                Intent get = new Intent(Intent.ACTION_GET_CONTENT);
                get.addCategory(Intent.CATEGORY_OPENABLE);
                get.setType("*/*");
                get.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, multi);
                Intent chooser = Intent.createChooser(get, "Adjuntar");
                chooser.putExtra(Intent.EXTRA_INITIAL_INTENTS, new Intent[]{
                        new Intent(android.provider.MediaStore.Audio.Media.RECORD_SOUND_ACTION),
                        new Intent(android.provider.MediaStore.ACTION_VIDEO_CAPTURE)});
                try { startActivityForResult(chooser, PICK); } catch (Exception e) { fileCb = null; return false; }
                return true;
            }
            @Override
            public void onPermissionRequest(PermissionRequest r) { r.grant(r.getResources()); }
        });
        webView.addJavascriptInterface(new Native(), "WaixNative");
        webView.setDownloadListener((url, ua, cd, mime, len) -> {
            String lu = url == null ? "" : url.toLowerCase();
            if (lu.contains(".apk") || "application/vnd.android.package-archive".equals(mime)) instalar(url);
            else run(url, (mime == null || mime.isEmpty()) ? "application/octet-stream" : mime, false);
        });
        screenStateRx = new BroadcastReceiver() {
            @Override public void onReceive(Context c, Intent i) {
                boolean on = i != null && i.getBooleanExtra("on", false);
                if (webView != null) webView.post(() -> webView.evaluateJavascript(
                    "(function(){try{if(window.waixScreenShareNativeState)window.waixScreenShareNativeState("+ (on?"true":"false") +");}catch(e){}})()",
                    null));
            }
        };
        IntentFilter f = new IntentFilter("com.waix.body.SCREEN_STATE");
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(screenStateRx, f, Context.RECEIVER_NOT_EXPORTED);
        else registerReceiver(screenStateRx, f);
        webView.loadUrl("http://127.0.0.1:8787");
        handleShareIntent(getIntent());
    }

    @Override
    protected void onDestroy() {
        try { if (screenStateRx != null) unregisterReceiver(screenStateRx); } catch (Exception ignored) { }
        super.onDestroy();
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        handleShareIntent(intent);
    }

    /** 18/11 FitoGF: recibir ACTION_SEND / SEND_MULTIPLE (aliases ShareConsejo / ShareWaix). */
    private Uri extraStreamUri(Intent in) {
        if (in == null) return null;
        Uri u = null;
        try {
            if (android.os.Build.VERSION.SDK_INT >= 33) {
                u = in.getParcelableExtra(Intent.EXTRA_STREAM, Uri.class);
            } else {
                u = in.getParcelableExtra(Intent.EXTRA_STREAM);
            }
        } catch (Exception ignored) { }
        if (u == null) {
            try {
                android.content.ClipData cd = in.getClipData();
                if (cd != null && cd.getItemCount() > 0) u = cd.getItemAt(0).getUri();
            } catch (Exception ignored) { }
        }
        return u;
    }

    private ArrayList<Uri> extraStreamList(Intent in) {
        ArrayList<Uri> list = null;
        try {
            if (android.os.Build.VERSION.SDK_INT >= 33) {
                list = in.getParcelableArrayListExtra(Intent.EXTRA_STREAM, Uri.class);
            } else {
                list = in.getParcelableArrayListExtra(Intent.EXTRA_STREAM);
            }
        } catch (Exception ignored) { }
        if (list == null || list.isEmpty()) {
            try {
                android.content.ClipData cd = in.getClipData();
                if (cd != null && cd.getItemCount() > 0) {
                    list = new ArrayList<>();
                    for (int i = 0; i < cd.getItemCount(); i++) {
                        Uri u = cd.getItemAt(i).getUri();
                        if (u != null) list.add(u);
                    }
                }
            } catch (Exception ignored) { }
        }
        return list;
    }

    private void handleShareIntent(Intent intent) {
        if (intent == null) return;
        String action = intent.getAction();
        if (!Intent.ACTION_SEND.equals(action) && !Intent.ACTION_SEND_MULTIPLE.equals(action)) return;
        String dest = "waix";
        try {
            ComponentName cn = intent.getComponent();
            if (cn != null && cn.getClassName() != null && cn.getClassName().contains("ShareConsejo")) dest = "consejo";
        } catch (Exception ignored) { }
        final String destino = dest;
        final Intent in = new Intent(intent);
        try { if (intent.getClipData() != null) in.setClipData(intent.getClipData()); } catch (Exception ignored) { }
        try { in.setFlags(intent.getFlags()); } catch (Exception ignored) { }
        // Consumir para no re-procesar al rotar / re-crear
        try { intent.setAction(null); intent.removeExtra(Intent.EXTRA_STREAM); intent.removeExtra(Intent.EXTRA_TEXT); } catch (Exception ignored) { }
        new Thread(() -> {
            try {
                JSONObject root = new JSONObject();
                root.put("destino", destino);
                String texto = in.getStringExtra(Intent.EXTRA_TEXT);
                if (texto != null && !texto.isEmpty()) root.put("texto", texto);
                String type = in.getType();
                JSONArray archivos = new JSONArray();
                if (Intent.ACTION_SEND.equals(action)) {
                    Uri u = extraStreamUri(in);
                    if (u != null) {
                        try {
                            try { getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (Exception ignored) { }
                            archivos.put(new JSONObject(leerContenidoUri(u, type)));
                        } catch (Exception e) {
                            archivos.put(new JSONObject(jsonErr("stream: " + e.getMessage())));
                        }
                    }
                } else {
                    ArrayList<Uri> list = extraStreamList(in);
                    if (list != null) {
                        for (Uri u : list) {
                            if (u == null) continue;
                            try {
                                try { getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION); } catch (Exception ignored) { }
                                archivos.put(new JSONObject(leerContenidoUri(u, type)));
                            } catch (Exception e) {
                                archivos.put(new JSONObject(jsonErr("stream: " + e.getMessage())));
                            }
                        }
                    }
                }
                root.put("archivos", archivos);
                if (archivos.length() == 0 && (texto == null || texto.isEmpty())) {
                    runOnUiThread(() -> Toast.makeText(MainActivity.this, "Compartir: no recibí la imagen (URI vacía)", Toast.LENGTH_LONG).show());
                    return;
                }
                synchronized (MainActivity.this) { pendingShareJson = root.toString(); }
                runOnUiThread(this::flushShare);
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "Compartir: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }).start();
    }

    private int shareFlushTries = 0;
    private void flushShare() {
        if (pendingShareJson == null || webView == null) return;
        if (!pageReady) {
            webView.postDelayed(this::flushShare, 200);
            return;
        }
        shareFlushTries++;
        // No embeber el JSON (puede ser MB): JS lo pide por WaixNative.takePendingShare()
        webView.evaluateJavascript(
            "(function(){try{if(!window.waixRecibirCompartido||!window.WaixNative||!WaixNative.takePendingShare)return 'wait';"
          + "var s=WaixNative.takePendingShare(); if(!s)return 'empty';"
          + "var j=JSON.parse(s); window.waixRecibirCompartido(j); return 'ok';}catch(e){return 'err:'+e;}})()",
            value -> {
                String v = value == null ? "" : value.replace("\"", "");
                if (v.startsWith("wait") && shareFlushTries < 40) {
                    webView.postDelayed(this::flushShare, 200);
                } else {
                    shareFlushTries = 0;
                    if (v.startsWith("err")) {
                        Toast.makeText(MainActivity.this, "Compartir falló: " + v, Toast.LENGTH_LONG).show();
                    } else if (v.startsWith("empty") && pendingShareJson != null && shareFlushTries < 5) {
                        // takePendingShare vació? no debería si wait; reintento suave
                        webView.postDelayed(this::flushShare, 300);
                    } else if (v.startsWith("empty")) {
                        Toast.makeText(MainActivity.this, "Compartir: no había datos", Toast.LENGTH_SHORT).show();
                    }
                }
            });
    }



    @Override
    @SuppressWarnings("deprecation")
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == REQ_SCREEN) {
            if (res == RESULT_OK && data != null) {
                Intent svc = new Intent(this, ScreenShareService.class);
                svc.setAction(ScreenShareService.ACTION_START);
                svc.putExtra(ScreenShareService.EXTRA_RESULT_CODE, res);
                svc.putExtra(ScreenShareService.EXTRA_DATA, data);
                try { startForegroundService(svc); }
                catch (Exception e) { Toast.makeText(this, "No pude iniciar captura: "+e.getMessage(), Toast.LENGTH_LONG).show(); }
            } else {
                Toast.makeText(this, "Captura de pantalla cancelada", Toast.LENGTH_SHORT).show();
                if (webView != null) webView.post(() -> webView.evaluateJavascript(
                    "(function(){try{if(window.waixScreenShareNativeState)window.waixScreenShareNativeState(false);}catch(e){}})()", null));
            }
            return;
        }
        super.onActivityResult(req, res, data);
        if (req != PICK || fileCb == null) return;
        Uri[] out = null;
        if (res == RESULT_OK && data != null) {
            if (data.getClipData() != null) {
                int n = data.getClipData().getItemCount();
                out = new Uri[n];
                for (int i = 0; i < n; i++) out[i] = data.getClipData().getItemAt(i).getUri();
            } else if (data.getData() != null) out = new Uri[]{data.getData()};
        }
        fileCb.onReceiveValue(out);
        fileCb = null;
    }

    @Override protected void onResume() { super.onResume(); visible = true; }
    @Override protected void onPause() { visible = false; super.onPause(); }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }

    private Uri fetch(String url) throws Exception {
        if (url.startsWith("/")) url = "http://127.0.0.1:8787" + url;
        String name = Uri.parse(url).getLastPathSegment();
        if (name == null || name.isEmpty()) name = "file.bin";
        File dir = new File(getCacheDir(), "share"); dir.mkdirs();
        File f = new File(dir, name);
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(10000); c.setReadTimeout(60000);
        try (InputStream in = c.getInputStream(); OutputStream out = new FileOutputStream(f)) {
            byte[] b = new byte[16384]; int n; while ((n = in.read(b)) > 0) out.write(b, 0, n);
        } finally { c.disconnect(); }
        return FileProvider.getUriForFile(this, "com.waix.body.fileprovider", f);
    }
    private void run(String url, String mime, boolean send) {
        new Thread(() -> {
            try {
                Uri u = fetch(url);
                String m = (mime == null || mime.isEmpty()) ? "audio/mpeg" : mime;
                Intent i;
                if (send) { i = new Intent(Intent.ACTION_SEND); i.setType(m); i.putExtra(Intent.EXTRA_STREAM, u); }
                else { i = new Intent(Intent.ACTION_VIEW); i.setDataAndType(u, m); }
                i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                Intent ch = Intent.createChooser(i, send ? "Compartir" : "Abrir con");
                ch.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                runOnUiThread(() -> startActivity(ch));
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(this, "Error: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }).start();
    }

    /** 25/11 FitoGF: instalar APKs (Piano, proyectos) desde la app. url = /ruta del servidor local, http(s)://, file:// o ruta absoluta. */
    private Uri apkUri(String url) throws Exception {
        String p = url;
        if (p.startsWith("file://")) p = Uri.parse(p).getPath();
        if (p != null && (p.startsWith("/sdcard") || p.startsWith("/storage") || p.startsWith("/data"))) {
            File src = new File(p);
            File dir = new File(getCacheDir(), "share"); dir.mkdirs();
            File f = new File(dir, src.getName().toLowerCase().endsWith(".apk") ? src.getName() : src.getName() + ".apk");
            try (InputStream in = new FileInputStream(src); OutputStream out = new FileOutputStream(f)) {
                byte[] b = new byte[16384]; int n; while ((n = in.read(b)) > 0) out.write(b, 0, n);
            }
            return FileProvider.getUriForFile(this, "com.waix.body.fileprovider", f);
        }
        return fetch(url);
    }
    private void instalar(String url) {
        new Thread(() -> {
            try {
                if (Build.VERSION.SDK_INT >= 26 && !getPackageManager().canRequestPackageInstalls()) {
                    runOnUiThread(() -> {
                        Toast.makeText(MainActivity.this, "Active «Permitir de esta fuente» para Waix y toque Instalar de nuevo", Toast.LENGTH_LONG).show();
                        try { startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getPackageName())).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Exception e) {}
                    });
                    return;
                }
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "Bajando instalador…", Toast.LENGTH_SHORT).show());
                Uri u = apkUri(url);
                Intent i = new Intent(Intent.ACTION_VIEW);
                i.setDataAndType(u, "application/vnd.android.package-archive");
                i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                runOnUiThread(() -> { try { startActivity(i); } catch (Exception e) { Toast.makeText(MainActivity.this, "Error: " + e.getMessage(), Toast.LENGTH_LONG).show(); } });
            } catch (Exception e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "Error: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
        }).start();
    }
    public class Native {
        @JavascriptInterface public void share(String url, String mime) { run(url, mime, true); }
        @JavascriptInterface public void open(String url, String mime) { run(url, mime, false); }
        @JavascriptInterface public String version() { return "1.20"; }
        /** 05/12 FitoGF: indicador de bajada/subida en la barra. */
        @JavascriptInterface public String trafico() { return android.net.TrafficStats.getTotalRxBytes()+","+android.net.TrafficStats.getTotalTxBytes()+","+android.os.SystemClock.elapsedRealtime(); }
        @JavascriptInterface public void instalarApk(String url) { instalar(url); }
        @JavascriptInterface public void adjuntarArchivos() { forzarArchivos = true; }
        /** 25/11 FitoGF: hoja de 📎 con fotos recientes (miniaturas) + botones de antes. */
        @JavascriptInterface public String fotosRecientes(int n) {
            try {
                boolean ok = MainActivity.this.checkSelfPermission("android.permission.READ_MEDIA_IMAGES") == android.content.pm.PackageManager.PERMISSION_GRANTED
                    || (Build.VERSION.SDK_INT >= 34 && MainActivity.this.checkSelfPermission("android.permission.READ_MEDIA_VISUAL_USER_SELECTED") == android.content.pm.PackageManager.PERMISSION_GRANTED);
                if (!ok) {
                    if (!pidioFotos) { pidioFotos = true;
                        runOnUiThread(() -> requestPermissions(Build.VERSION.SDK_INT >= 34
                            ? new String[]{"android.permission.READ_MEDIA_IMAGES", "android.permission.READ_MEDIA_VISUAL_USER_SELECTED"}
                            : new String[]{"android.permission.READ_MEDIA_IMAGES"}, 77)); }
                    return "PERMISO";
                }
                int lim = Math.max(1, Math.min(n, 60));
                JSONArray a = new JSONArray();
                Uri base = android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI;
                try (android.database.Cursor c = MainActivity.this.getContentResolver().query(base,
                        new String[]{"_id", "mime_type", "_display_name"}, null, null, "date_added DESC")) {
                    while (c != null && c.moveToNext() && a.length() < lim) {
                        long id = c.getLong(0);
                        Uri u = android.content.ContentUris.withAppendedId(base, id);
                        try {
                            android.graphics.Bitmap b = MainActivity.this.getContentResolver().loadThumbnail(u, new android.util.Size(240, 240), null);
                            ByteArrayOutputStream bo = new ByteArrayOutputStream();
                            b.compress(android.graphics.Bitmap.CompressFormat.JPEG, 70, bo);
                            JSONObject o = new JSONObject();
                            o.put("id", String.valueOf(id)); o.put("mime", c.getString(1)); o.put("nombre", c.getString(2));
                            o.put("thumb", "data:image/jpeg;base64," + Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP));
                            a.put(o);
                        } catch (Exception e) { }
                    }
                }
                return a.toString();
            } catch (Exception e) { return "ERROR:" + e.getMessage(); }
        }
        @JavascriptInterface public String leerFoto(String id) {
            try {
                Uri u = android.content.ContentUris.withAppendedId(android.provider.MediaStore.Images.Media.EXTERNAL_CONTENT_URI, Long.parseLong(id));
                try (InputStream in = MainActivity.this.getContentResolver().openInputStream(u)) {
                    ByteArrayOutputStream bo = new ByteArrayOutputStream(); byte[] buf = new byte[65536]; int k; long tot = 0;
                    while ((k = in.read(buf)) > 0) { bo.write(buf, 0, k); tot += k; if (tot > 25L * 1024 * 1024) return "ERROR:muy grande"; }
                    return Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP);
                }
            } catch (Exception e) { return "ERROR:" + e.getMessage(); }
        }
        /** Entrega el JSON del share sin meterlo en evaluateJavascript (imágenes grandes). */
        @JavascriptInterface public String takePendingShare() {
            synchronized (MainActivity.this) {
                String j = pendingShareJson;
                pendingShareJson = null;
                shareFlushTries = 0;
                return j != null ? j : "";
            }
        }
        // 1.7 (16/11/2026, pedido de FitoGF): abrir pantallas de Ajustes sin depuracion y leer el estado de desarrollo
        @JavascriptInterface public boolean puedeCompartirPantalla() { return true; }
        @JavascriptInterface public String compartirPantalla() {
            runOnUiThread(() -> {
                try {
                    MediaProjectionManager mpm = (MediaProjectionManager) getSystemService(MEDIA_PROJECTION_SERVICE);
                    if (mpm == null) { Toast.makeText(MainActivity.this, "Sin MediaProjection", Toast.LENGTH_SHORT).show(); return; }
                    startActivityForResult(mpm.createScreenCaptureIntent(), REQ_SCREEN);
                } catch (Exception e) {
                    Toast.makeText(MainActivity.this, "Pantalla: "+e.getMessage(), Toast.LENGTH_LONG).show();
                }
            });
            return "ok";
        }
        @JavascriptInterface public String detenerPantalla() {
            try {
                Intent svc = new Intent(MainActivity.this, ScreenShareService.class);
                svc.setAction(ScreenShareService.ACTION_STOP);
                startService(svc);
            } catch (Exception ignored) { }
            return "ok";
        }
        @JavascriptInterface public boolean abrir(String cual) {
            Intent i;
            switch (cual == null ? "" : cual) {
                case "dev": i = new Intent(android.provider.Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS); break;
                case "info": i = new Intent(android.provider.Settings.ACTION_DEVICE_INFO_SETTINGS); break;
                case "wifi": i = new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS); break;
                case "bateria": i = new Intent(Intent.ACTION_POWER_USAGE_SUMMARY); break;
                case "ajustes": i = new Intent(android.provider.Settings.ACTION_SETTINGS); break;
                case "app_waix": i = new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:com.waix.body")); break;
                case "hotspot":
                    i = new Intent("android.settings.WIFI_TETHER_SETTINGS");
                    break;
                default: return false;
            }
            i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            final Intent fi = i;
            runOnUiThread(() -> {
                try { startActivity(fi); }
                catch (Exception e) {
                    try { startActivity(new Intent(android.provider.Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Exception ignored) { }
                }
            });
            return true;
        }
        @JavascriptInterface public String devEstado() {
            android.content.ContentResolver cr = getContentResolver();
            int dev = -1, adb = -1, wifi = -1;
            try { dev = android.provider.Settings.Global.getInt(cr, android.provider.Settings.Global.DEVELOPMENT_SETTINGS_ENABLED, 0); } catch (Exception ignored) { }
            try { adb = android.provider.Settings.Global.getInt(cr, android.provider.Settings.Global.ADB_ENABLED, 0); } catch (Exception ignored) { }
            try { wifi = android.provider.Settings.Global.getInt(cr, "adb_wifi_enabled", 0); } catch (Exception ignored) { }
            return "{\"dev\":" + dev + ",\"adb\":" + adb + ",\"wifi\":" + wifi + "}";
        }

        // 17/11 (OK FitoGF): encender depuración inalámbrica sin otro wifi (punto de acceso)
        @JavascriptInterface public String encenderSinWifi() {
            android.content.ContentResolver cr = getContentResolver();
            try {
                if (android.provider.Settings.Global.getInt(cr, "adb_wifi_enabled", 0) == 1) return "ya";
            } catch (Exception ignored) { }
            boolean wrote = false;
            for (int i = 0; i < 24; i++) {
                try {
                    android.provider.Settings.Global.putInt(cr, "adb_wifi_enabled", 1);
                    wrote = true;
                    break;
                } catch (SecurityException e) {
                    return "permiso";
                } catch (Exception ignored) { }
                try { Thread.sleep(300); } catch (InterruptedException ignored) { }
            }
            if (!wrote) return "no";
            // 17/11 14:31: no devolver ok al instante — Android a veces la apaga; verificar a los ~4 s
            try { Thread.sleep(4000); } catch (InterruptedException ignored) { }
            try {
                if (android.provider.Settings.Global.getInt(cr, "adb_wifi_enabled", 0) == 1) return "ok";
            } catch (Exception ignored) { }
            return "apagado";
        }

        // 17/11 (OK FitoGF 14:31) + 18/11: portapapeles nativo → base64 (imagen u otro archivo)
        @JavascriptInterface public String pegarPortapapeles() {
            if (Looper.myLooper() == Looper.getMainLooper()) {
                try { return leerPortapapeles(); }
                catch (Exception e) { return jsonErr("error: " + e.getMessage()); }
            }
            final String[] out = new String[1];
            final CountDownLatch done = new CountDownLatch(1);
            runOnUiThread(() -> {
                try { out[0] = leerPortapapeles(); }
                catch (Exception e) { out[0] = jsonErr("error: " + e.getMessage()); }
                finally { done.countDown(); }
            });
            try { done.await(5, TimeUnit.SECONDS); } catch (InterruptedException e) { return jsonErr("interrupted"); }
            return out[0] != null ? out[0] : jsonErr("timeout");
        }
    }

    private static String jsonErr(String msg) {
        if (msg == null) msg = "";
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < msg.length(); i++) {
            char ch = msg.charAt(i);
            if (ch == '\\' || ch == '"') sb.append('\\');
            sb.append(ch);
        }
        return "{\"ok\":false,\"error\":\"" + sb.toString() + "\"}";
    }

    private String leerPortapapeles() {
        ClipboardManager cm = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
        if (cm == null || !cm.hasPrimaryClip()) return jsonErr("portapapeles vacío");
        ClipData clip = cm.getPrimaryClip();
        if (clip == null || clip.getItemCount() < 1) return jsonErr("portapapeles vacío");
        ClipData.Item item = clip.getItemAt(0);
        Uri uri = item.getUri();
        String mime = null;
        if (uri == null) {
            Intent intent = item.getIntent();
            if (intent != null) {
                uri = intent.getParcelableExtra(Intent.EXTRA_STREAM);
                if (uri == null && intent.getData() != null) uri = intent.getData();
                if (intent.getType() != null) mime = intent.getType();
            }
        }
        if (uri == null) {
            CharSequence html = null;
            try { html = item.getHtmlText(); } catch (Exception ignored) { }
            if (html != null) {
                String s = html.toString();
                int i = s.indexOf("data:image/");
                if (i >= 0) {
                    int c = s.indexOf(",", i);
                    int end = s.indexOf("\"", c);
                    if (end < 0) end = s.indexOf("'", c);
                    if (end < 0) end = s.length();
                    if (c > 0) {
                        String meta = s.substring(i, c);
                        String b64 = s.substring(c + 1, end);
                        mime = meta.substring(5);
                        String ext = extDeMime(mime);
                        return "{\"ok\":true,\"nombre\":\"pegado_" + System.currentTimeMillis() + "." + ext + "\",\"mime\":\"" + mime + "\",\"datos\":\"data:" + mime + ";base64," + b64 + "\"}";
                    }
                }
            }
            // texto plano del portapapeles
            CharSequence txt = item.getText();
            if (txt != null && txt.length() > 0) {
                String b64 = Base64.encodeToString(txt.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8), Base64.NO_WRAP);
                return "{\"ok\":true,\"nombre\":\"pegado_" + System.currentTimeMillis() + ".txt\",\"mime\":\"text/plain\",\"datos\":\"data:text/plain;base64," + b64 + "\",\"texto\":true}";
            }
            return jsonErr("no hay archivo ni imagen en el portapapeles");
        }
        if (mime == null && clip.getDescription() != null) {
            for (int i = 0; i < clip.getDescription().getMimeTypeCount(); i++) {
                String mt = clip.getDescription().getMimeType(i);
                if (mt != null && !mt.equals("text/plain")) { mime = mt; break; }
            }
        }
        return leerContenidoUri(uri, mime);
    }

    /** 18/11: lee URI (commitContent o clipboard) de cualquier MIME ≤12MB → JSON para JS. */
    private String leerContenidoUri(Uri uri, String mimeHint) {
        if (uri == null) return jsonErr("uri vacía");
        try {
            ContentResolver cr = getContentResolver();
            String mime = mimeHint;
            String guessed = cr.getType(uri);
            if (guessed != null && !guessed.isEmpty()) mime = guessed;
            if (mime == null || mime.isEmpty()) mime = "application/octet-stream";
            InputStream in = cr.openInputStream(uri);
            if (in == null) return jsonErr("no pude abrir el contenido pegado");
            ByteArrayOutputStream bos = new ByteArrayOutputStream();
            byte[] buf = new byte[16384]; int n; int total = 0;
            while ((n = in.read(buf)) > 0) {
                total += n;
                if (total > 12 * 1024 * 1024) { in.close(); return jsonErr("archivo > 12 MB"); }
                bos.write(buf, 0, n);
            }
            in.close();
            String b64 = Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP);
            String ext = extDeMime(mime);
            String name = "pegado_" + System.currentTimeMillis() + "." + ext;
            return "{\"ok\":true,\"nombre\":\"" + name + "\",\"mime\":\"" + mime + "\",\"datos\":\"data:" + mime + ";base64," + b64 + "\"}";
        } catch (SecurityException e) {
            return jsonErr("sin permiso para leer ese contenido");
        } catch (Exception e) {
            return jsonErr("error: " + e.getMessage());
        }
    }

    private static String extDeMime(String mime) {
        if (mime == null) return "bin";
        String m = mime.toLowerCase();
        if (m.contains("jpeg")) return "jpg";
        if (m.contains("png")) return "png";
        if (m.contains("webp")) return "webp";
        if (m.contains("gif")) return "gif";
        if (m.contains("mp4")) return "mp4";
        if (m.contains("webm")) return "webm";
        if (m.contains("mpeg") || m.contains("mp3")) return "mp3";
        if (m.contains("wav")) return "wav";
        if (m.contains("pdf")) return "pdf";
        if (m.contains("json")) return "json";
        if (m.contains("text/plain")) return "txt";
        if (m.contains("text/html")) return "html";
        int s = m.lastIndexOf('/');
        if (s >= 0 && s + 1 < m.length()) {
            String t = m.substring(s + 1).split(";")[0].replace("+xml","");
            if (!t.isEmpty() && t.length() <= 8) return t;
        }
        return "bin";
    }
}
