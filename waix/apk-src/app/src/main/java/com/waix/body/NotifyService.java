package com.waix.body;

import android.app.*;
import android.content.*;
import android.os.*;
import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;
import androidx.core.app.Person;
import androidx.core.app.RemoteInput;
import org.json.*;
import java.io.*;
import java.net.*;

public class NotifyService extends Service {
    static final String CH_MSG = "waix", CH_FG = "waix_bg";
    static final int ID_FG = 1, ID_MSG = 2, ID_MENTOR = 3, ID_PERMISO = 4;
    private volatile boolean running = true;
    private double since = 0;

    static Person waix() { return new Person.Builder().setName("Waix").build(); }

    @Override public void onCreate() {
        super.onCreate();
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CH_MSG, "Waix", NotificationManager.IMPORTANCE_HIGH));
        NotificationChannel bg = new NotificationChannel(CH_FG, "Waix en segundo plano", NotificationManager.IMPORTANCE_MIN);
        bg.setShowBadge(false);
        nm.createNotificationChannel(bg);
        SharedPreferences sp = getSharedPreferences("waix", MODE_PRIVATE);
        since = Double.longBitsToDouble(sp.getLong("since", Double.doubleToLongBits(System.currentTimeMillis() / 1000.0)));
        Notification fg = new NotificationCompat.Builder(this, CH_FG)
            .setSmallIcon(R.mipmap.ic_launcher).setContentTitle("Waix está atento")
            .setContentIntent(openApp(this)).setOngoing(true)
            .setPriority(NotificationCompat.PRIORITY_MIN).build();
        if (Build.VERSION.SDK_INT >= 34) startForeground(ID_FG, fg, android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC);
        else startForeground(ID_FG, fg);
        new Thread(this::loop).start();
    }

    static PendingIntent openApp(Context c) {
        Intent i = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        return PendingIntent.getActivity(c, 0, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    private void loop() {
        while (running) {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL("http://127.0.0.1:8787/api/notify?since=" + since).openConnection();
                c.setConnectTimeout(5000); c.setReadTimeout(10000);
                StringBuilder sb = new StringBuilder();
                try (BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream(), "UTF-8"))) {
                    String l; while ((l = r.readLine()) != null) sb.append(l);
                } finally { c.disconnect(); }
                JSONArray items = new JSONObject(sb.toString()).optJSONArray("items");
                if (items != null) for (int k = 0; k < items.length(); k++) {
                    JSONObject it = items.getJSONObject(k);
                    since = Math.max(since, it.optDouble("t", since));
                    String tipo = it.optString("tipo", "alerta");
                    if ("respuesta".equals(tipo) && MainActivity.visible) continue;
                    String txt = it.optString("texto", ""), url = it.optString("url", "");
                    if ("permiso".equals(tipo)) {  // 07/12 FitoGF: cartel que lleva al ajuste del permiso
                        showPermiso(this, txt, it.optString("accion", ""), it.optString("paquete", "com.termux"));
                        continue;
                    }
                    if ("mentor".equals(tipo)) {  // 15/11: aviso de grok-bot / cursor-waix-1 con 🔊 Escuchar
                        int k2 = txt.indexOf(": ");
                        String de = k2 > 0 && k2 < 40 ? txt.substring(0, k2) : "Mentor";
                        showMentor(this, de, k2 > 0 && k2 < 40 ? txt.substring(k2 + 2) : txt, url);
                    } else show(this, txt);
                }
                getSharedPreferences("waix", MODE_PRIVATE).edit().putLong("since", Double.doubleToLongBits(since)).apply();
            } catch (Exception ignored) { }
            try { Thread.sleep(MainActivity.visible ? 30000 : 15000); } catch (InterruptedException e) { return; }
        }
    }

    static void show(Context c, String text) {
        RemoteInput ri = new RemoteInput.Builder(ReplyReceiver.KEY).setLabel("Responder a Waix").build();
        PendingIntent pi = PendingIntent.getBroadcast(c, 1, new Intent(c, ReplyReceiver.class),
            PendingIntent.FLAG_MUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        NotificationCompat.Action reply = new NotificationCompat.Action.Builder(0, "Responder", pi)
            .addRemoteInput(ri).setAllowGeneratedReplies(true).build();
        NotificationCompat.MessagingStyle st = new NotificationCompat.MessagingStyle(new Person.Builder().setName("Yo").build());
        st.addMessage(text, System.currentTimeMillis(), waix());
        NotificationCompat.Builder nb = new NotificationCompat.Builder(c, CH_MSG)
            .setSmallIcon(R.mipmap.ic_launcher).setStyle(st)
            .setContentIntent(openApp(c)).setAutoCancel(true)
            .setCategory(NotificationCompat.CATEGORY_MESSAGE)
            .setPriority(NotificationCompat.PRIORITY_HIGH);
        if (text != null && !text.startsWith("Tú: ") && !text.trim().isEmpty()) {  // 15/11 (pedido de FitoGF 14:56): 🔊 Escuchar también en el chat de Waix
            Intent li = new Intent(c, ListenReceiver.class).putExtra("texto", text).putExtra("titulo", "Mensaje de Waix");
            PendingIntent lp = PendingIntent.getBroadcast(c, 9, li,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
            nb.addAction(new NotificationCompat.Action.Builder(0, "🔊 Escuchar", lp).build());
        }
        nb.addAction(reply);
        try { NotificationManagerCompat.from(c).notify(ID_MSG, nb.build()); } catch (SecurityException ignored) { }
    }

    static void showPermiso(Context c, String text, String accion, String paquete) {
        Intent i;
        try {
            i = new Intent(accion == null || accion.isEmpty() ? android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS : accion);
            if (!android.provider.Settings.ACTION_SETTINGS.equals(i.getAction())) i.setData(android.net.Uri.parse("package:" + paquete));
            if (i.resolveActivity(c.getPackageManager()) == null)
                i = new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:" + paquete));
        } catch (Exception e) {
            i = new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:" + paquete));
        }
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        PendingIntent pi = PendingIntent.getActivity(c, 40 + (accion == null ? 0 : accion.hashCode() & 0xff), i,
            PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        NotificationCompat.Builder b = new NotificationCompat.Builder(c, CH_MSG)
            .setSmallIcon(R.mipmap.ic_launcher).setContentTitle("Permiso necesario")
            .setContentText(text).setStyle(new NotificationCompat.BigTextStyle().bigText(text + "\nToque «Ir a activarlo».") )
            .setContentIntent(pi).setAutoCancel(true)
            .setCategory(NotificationCompat.CATEGORY_REMINDER)
            .setPriority(NotificationCompat.PRIORITY_MAX)
            .addAction(new NotificationCompat.Action.Builder(0, "Ir a activarlo", pi).build());
        try { NotificationManagerCompat.from(c).notify(ID_PERMISO, b.build()); } catch (SecurityException ignored) { }
    }

    static void showMentor(Context c, String de, String text, String url) { showMentor(c, de, text, url, de); }

    static void showMentor(Context c, String de, String text, String url, String replyTo) {
        NotificationCompat.MessagingStyle st = new NotificationCompat.MessagingStyle(new Person.Builder().setName("FitoGF").build());
        st.setConversationTitle("Consejo de mentores");
        st.addMessage(text, System.currentTimeMillis(), new Person.Builder().setName(de).build());
        NotificationCompat.Builder b = new NotificationCompat.Builder(c, CH_MSG)
            .setSmallIcon(R.mipmap.ic_launcher).setStyle(st)
            .setContentIntent(openApp(c)).setAutoCancel(true)
            .setCategory(NotificationCompat.CATEGORY_MESSAGE)
            .setPriority(NotificationCompat.PRIORITY_HIGH);
        if (url != null && url.contains("/api/escuchar")) {
            Intent li = new Intent(c, ListenReceiver.class).putExtra("url", url).putExtra("titulo", "Mensaje de " + de);
            PendingIntent lp = PendingIntent.getBroadcast(c, url.hashCode(), li,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
            b.addAction(new NotificationCompat.Action.Builder(0, "🔊 Escuchar", lp).build());
        }
        if (replyTo != null) {  // 15/11: botón Responder dentro de la notificación
            RemoteInput ri = new RemoteInput.Builder(MentorReplyReceiver.KEY).setLabel("Responder a " + replyTo).build();
            Intent ri2 = new Intent(c, MentorReplyReceiver.class).putExtra("de", replyTo);
            PendingIntent rp = PendingIntent.getBroadcast(c, 7, ri2,
                PendingIntent.FLAG_MUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
            b.addAction(new NotificationCompat.Action.Builder(0, "Responder", rp)
                .addRemoteInput(ri).setAllowGeneratedReplies(false).build());
        }
        try { NotificationManagerCompat.from(c).notify(ID_MENTOR, b.build()); } catch (SecurityException ignored) { }
    }

    @Override public int onStartCommand(Intent i, int f, int id) { return START_STICKY; }
    @Override public void onDestroy() { running = false; super.onDestroy(); }
    @Override public IBinder onBind(Intent i) { return null; }
}
