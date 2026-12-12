# Pendiente para la próxima APK de Waix (instalar Piano desde la app) — GROK 25/11
No se tocó MainActivity (había otro build en curso). La web ya llama a WaixNative.instalarApk(url) si existe.

1) AndroidManifest.xml (con los otros uses-permission):
   <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />

2) MainActivity.java, dentro de class Native (junto a share/open):
   @JavascriptInterface public void instalarApk(String url) {
       new Thread(() -> {
           try {
               if (Build.VERSION.SDK_INT >= 26 && !getPackageManager().canRequestPackageInstalls()) {
                   runOnUiThread(() -> {
                       Toast.makeText(MainActivity.this, "Active «Permitir de esta fuente» para Waix y toque Instalar de nuevo", Toast.LENGTH_LONG).show();
                       startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getPackageName())).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
                   });
                   return;
               }
               Uri u = fetch(url);   // ya existe: baja a cache/share y devuelve content:// del FileProvider
               Intent i = new Intent(Intent.ACTION_VIEW);
               i.setDataAndType(u, "application/vnd.android.package-archive");
               i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
               runOnUiThread(() -> startActivity(i));
           } catch (Exception e) {
               runOnUiThread(() -> Toast.makeText(MainActivity.this, "Error: " + e.getMessage(), Toast.LENGTH_LONG).show());
           }
       }).start();
   }

3) En onCreate, después de addJavascriptInterface:
   webView.setDownloadListener((url, ua, cd, mime, len) -> {
       if (url.toLowerCase().contains(".apk") || "application/vnd.android.package-archive".equals(mime)) new Native().instalarApk(url);
       else new Native().open(url, (mime == null || mime.isEmpty()) ? "application/octet-stream" : mime);
   });

Causa de «Piano no se descarga/instala»: (a) WaixPiano.apk estaba SIN FIRMAR (ya firmado y verificado, 25/11 10:20);
(b) el WebView no tenía DownloadListener (el <a download> no hacía nada); (c) el servidor lo entregaba como octet-stream (ya es application/vnd.android.package-archive).
