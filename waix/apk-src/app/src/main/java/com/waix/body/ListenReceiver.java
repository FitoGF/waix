package com.waix.body;

import android.content.*;
import android.media.AudioAttributes;
import android.media.MediaPlayer;

// 15/11/2026 (pedido de FitoGF): escuchar un mensaje desde la notificación, sin abrir la app
public class ListenReceiver extends BroadcastReceiver {
    static MediaPlayer mp;
    @Override public void onReceive(Context ctx, Intent in) {
        String url = in.getStringExtra("url");
        String texto = in.getStringExtra("texto");
        final String titulo = in.getStringExtra("titulo");
        final Context app = ctx.getApplicationContext();
        if ((url == null || url.isEmpty()) && texto != null && !texto.isEmpty()) {  // 15/11: mensaje del chat de Waix → /api/speak
            final PendingResult pr = goAsync();
            new Thread(() -> {
                try {
                    java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL("http://127.0.0.1:8787/api/speak").openConnection();
                    c.setRequestMethod("POST"); c.setDoOutput(true);
                    c.setConnectTimeout(5000); c.setReadTimeout(60000);
                    c.setRequestProperty("Content-Type", "application/json");
                    try (java.io.OutputStream o = c.getOutputStream()) { o.write(new org.json.JSONObject().put("text", texto).toString().getBytes("UTF-8")); }
                    StringBuilder sb = new StringBuilder();
                    try (java.io.BufferedReader r = new java.io.BufferedReader(new java.io.InputStreamReader(c.getInputStream(), "UTF-8"))) {
                        String l; while ((l = r.readLine()) != null) sb.append(l);
                    } finally { c.disconnect(); }
                    String u = new org.json.JSONObject(sb.toString()).optString("url", "");
                    if (!u.isEmpty()) Player.play(app, u.startsWith("http") ? u : "http://127.0.0.1:8787" + u, titulo);
                } catch (Exception ignored) { } finally { pr.finish(); }
            }).start();
            return;
        }
        if (url == null || url.isEmpty()) return;
        Player.play(app, url, titulo);  // 16/11: con controles en la notificación
    }

    static void play(String url) {
        try {
            if (mp != null) { try { mp.release(); } catch (Exception ignored) { } mp = null; }
            final MediaPlayer p = new MediaPlayer();
            mp = p;
            p.setAudioAttributes(new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build());
            p.setDataSource(url);
            p.setOnPreparedListener(MediaPlayer::start);
            p.setOnCompletionListener(x -> { x.release(); if (mp == x) mp = null; });
            p.setOnErrorListener((x, w, e) -> { x.release(); if (mp == x) mp = null; return true; });
            p.prepareAsync();
        } catch (Exception ignored) { }
    }
}
