package com.waix.body;

import android.app.*;
import android.content.*;
import android.graphics.drawable.Icon;
import android.media.*;
import android.media.session.*;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.widget.Toast;
import androidx.core.content.FileProvider;
import java.io.*;
import java.net.*;

// 16/11/2026 (pedido de FitoGF): los mismos controles del panel en la notificación:
// pausa/seguir, volver/adelantar 10 s, barra para ir a un punto, guardar, compartir; deslizar la notificación detiene.
public class Player {
    static final String CH = "waix_audio";
    static final int NID = 4711, NID_SHARE = 4712;
    static final Handler H = new Handler(Looper.getMainLooper());
    static MediaPlayer mp; static MediaSession ms; static File file;
    static String mime = "audio/mpeg", titulo = "Audio de Waix";
    static Context app;

    static void play(Context c, String url, String t) {
        app = c.getApplicationContext();
        new Thread(() -> {
            try {
                File dir = new File(app.getCacheDir(), "share"); dir.mkdirs();
                limpiar(dir);
                File f = new File(dir, "audio_" + System.currentTimeMillis() + ".mp3");
                HttpURLConnection con = (HttpURLConnection) new URL(url).openConnection();
                con.setConnectTimeout(10000); con.setReadTimeout(120000);
                String m;
                try (InputStream in = con.getInputStream(); OutputStream out = new FileOutputStream(f)) {
                    m = con.getContentType();
                    byte[] b = new byte[16384]; int n; while ((n = in.read(b)) > 0) out.write(b, 0, n);
                } finally { con.disconnect(); }
                final String mm = (m == null || !m.startsWith("audio")) ? "audio/mpeg" : m.split(";")[0].trim();
                final String tt = (t == null || t.isEmpty()) ? "Audio de Waix" : t;
                H.post(() -> start(f, mm, tt));
            } catch (Exception ignored) { }
        }).start();
    }

    static void limpiar(File dir) {
        File[] fs = dir.listFiles((d, n) -> n.startsWith("audio_"));
        if (fs == null || fs.length <= 5) return;
        java.util.Arrays.sort(fs, (a, b) -> Long.compare(b.lastModified(), a.lastModified()));
        for (int i = 5; i < fs.length; i++) fs[i].delete();
    }

    static void start(File f, String m, String t) {
        liberarPlayer();
        file = f; mime = m; titulo = t;
        try {
            MediaPlayer p = new MediaPlayer(); mp = p;
            p.setAudioAttributes(new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build());
            p.setDataSource(f.getAbsolutePath());
            p.setOnPreparedListener(x -> { x.start(); actualizar(); });
            p.setOnSeekCompleteListener(x -> actualizar());
            p.setOnCompletionListener(x -> { try { x.seekTo(0); } catch (Exception ignored) { } actualizar(); });
            p.setOnErrorListener((x, w, e) -> { detener(); return true; });
            p.prepareAsync();
        } catch (Exception e) { detener(); }
    }

    static MediaSession sesion() {
        if (ms == null) {
            ms = new MediaSession(app, "WaixAudio");
            ms.setCallback(new MediaSession.Callback() {
                @Override public void onPlay() { reanudar(); }
                @Override public void onPause() { pausar(); }
                @Override public void onSeekTo(long pos) { mover((int) pos, false); }
                @Override public void onStop() { detener(); }
                @Override public void onRewind() { mover(-10000, true); }
                @Override public void onFastForward() { mover(10000, true); }
                @Override public void onCustomAction(String a, Bundle e) { accion(a); }
            }, H);
        }
        return ms;
    }

    static void accion(String a) {
        if (a == null) return;
        switch (a) {
            case "back": mover(-10000, true); break;
            case "fwd": mover(10000, true); break;
            case "toggle": if (mp != null && mp.isPlaying()) pausar(); else reanudar(); break;
            case "save": guardar(); break;
            case "share": compartir(); break;
            case "stop": detener(); break;
        }
    }

    static void reanudar() { try { if (mp != null) { mp.start(); actualizar(); } } catch (Exception ignored) { } }
    static void pausar() { try { if (mp != null && mp.isPlaying()) { mp.pause(); actualizar(); } } catch (Exception ignored) { } }

    static void mover(int v, boolean rel) {
        try {
            if (mp == null) return;
            int d = mp.getDuration();
            int pos = rel ? mp.getCurrentPosition() + v : v;
            if (pos < 0) pos = 0;
            if (d > 0 && pos > d - 200) pos = Math.max(0, d - 200);
            mp.seekTo(pos);
        } catch (Exception ignored) { }
    }

    static void liberarPlayer() {
        if (mp != null) { try { mp.release(); } catch (Exception ignored) { } mp = null; }
    }

    static void detener() {
        liberarPlayer();
        if (ms != null) { try { ms.setActive(false); ms.release(); } catch (Exception ignored) { } ms = null; }
        if (app != null) app.getSystemService(NotificationManager.class).cancel(NID);
    }

    static PendingIntent pi(String a) {
        return PendingIntent.getBroadcast(app, a.hashCode(), new Intent(app, PlayerReceiver.class).setAction(a),
            PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    static Notification.Action act(int icon, String txt, String a) {
        return new Notification.Action.Builder(Icon.createWithResource(app, icon), txt, pi(a)).build();
    }

    static PlaybackState.CustomAction ca(String a, String txt, int icon) {
        return new PlaybackState.CustomAction.Builder(a, txt, icon).build();
    }

    static void actualizar() {
        if (mp == null || app == null) return;
        boolean on; long pos, dur;
        try { on = mp.isPlaying(); pos = mp.getCurrentPosition(); dur = mp.getDuration(); } catch (Exception e) { return; }
        MediaSession s = sesion();
        s.setMetadata(new MediaMetadata.Builder()
            .putString(MediaMetadata.METADATA_KEY_TITLE, titulo)
            .putString(MediaMetadata.METADATA_KEY_ARTIST, "Waix")
            .putLong(MediaMetadata.METADATA_KEY_DURATION, dur).build());
        s.setPlaybackState(new PlaybackState.Builder()
            .setActions(PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_PLAY_PAUSE
                | PlaybackState.ACTION_SEEK_TO | PlaybackState.ACTION_STOP | PlaybackState.ACTION_REWIND | PlaybackState.ACTION_FAST_FORWARD)
            .addCustomAction(ca("back", "Volver 10 s", android.R.drawable.ic_media_rew))
            .addCustomAction(ca("fwd", "Adelantar 10 s", android.R.drawable.ic_media_ff))
            .addCustomAction(ca("save", "Guardar", android.R.drawable.ic_menu_save))
            .addCustomAction(ca("share", "Compartir", android.R.drawable.ic_menu_share))
            .setState(on ? PlaybackState.STATE_PLAYING : PlaybackState.STATE_PAUSED, pos, on ? 1f : 0f, SystemClock.elapsedRealtime())
            .build());
        s.setActive(true);
        NotificationManager nm = app.getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CH, "Audio de Waix", NotificationManager.IMPORTANCE_LOW));
        Notification.Builder b = new Notification.Builder(app, CH)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle(titulo).setContentText("Waix")
            .setContentIntent(NotifyService.openApp(app))
            .setDeleteIntent(pi("stop"))
            .setOngoing(on).setShowWhen(false)
            .setVisibility(Notification.VISIBILITY_PUBLIC)
            .addAction(act(android.R.drawable.ic_media_rew, "-10 s", "back"))
            .addAction(act(on ? android.R.drawable.ic_media_pause : android.R.drawable.ic_media_play, on ? "Pausa" : "Seguir", "toggle"))
            .addAction(act(android.R.drawable.ic_media_ff, "+10 s", "fwd"))
            .addAction(act(android.R.drawable.ic_menu_save, "Guardar", "save"))
            .addAction(act(android.R.drawable.ic_menu_share, "Compartir", "share"))
            .setStyle(new Notification.MediaStyle().setMediaSession(s.getSessionToken()).setShowActionsInCompactView(0, 1, 2));
        try { nm.notify(NID, b.build()); } catch (SecurityException ignored) { }
    }

    static void aviso(String t) { H.post(() -> Toast.makeText(app, t, Toast.LENGTH_LONG).show()); }

    static void guardar() {
        final File f = file; final String m = mime;
        if (f == null || !f.exists()) return;
        new Thread(() -> {
            try {
                String nombre = "waix_" + new java.text.SimpleDateFormat("yyyyMMdd_HHmmss", java.util.Locale.US).format(new java.util.Date()) + ".mp3";
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.DISPLAY_NAME, nombre);
                v.put(MediaStore.MediaColumns.MIME_TYPE, m);
                v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/Waix");
                ContentResolver cr = app.getContentResolver();
                Uri u = cr.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                try (OutputStream o = cr.openOutputStream(u); InputStream i = new FileInputStream(f)) {
                    byte[] b = new byte[16384]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n);
                }
                aviso("Audio guardado en Descargas/Waix");
            } catch (Exception e) { aviso("No se pudo guardar el audio"); }
        }).start();
    }

    static void compartir() {
        final File f = file;
        if (f == null || !f.exists()) return;
        try {
            Uri u = FileProvider.getUriForFile(app, "com.waix.body.fileprovider", f);
            Intent s = new Intent(Intent.ACTION_SEND).setType(mime).putExtra(Intent.EXTRA_STREAM, u)
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            s.setClipData(ClipData.newRawUri("audio", u));
            Intent ch = Intent.createChooser(s, "Compartir audio")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_GRANT_READ_URI_PERMISSION);
            if (MainActivity.visible) { app.startActivity(ch); return; }
            // Con la app cerrada, Android no deja abrir el menú directo: se muestra un aviso para tocar.
            PendingIntent p = PendingIntent.getActivity(app, 5, ch, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
            Notification n = new Notification.Builder(app, NotifyService.CH_MSG)
                .setSmallIcon(R.mipmap.ic_launcher)
                .setContentTitle("Compartir audio")
                .setContentText("Toque aquí para elegir dónde enviarlo")
                .setContentIntent(p).setAutoCancel(true).build();
            app.getSystemService(NotificationManager.class).notify(NID_SHARE, n);
        } catch (Exception e) { aviso("No se pudo compartir el audio"); }
    }
}
