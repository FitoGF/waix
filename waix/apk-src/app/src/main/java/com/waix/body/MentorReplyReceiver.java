package com.waix.body;

import android.content.*;
import android.os.Bundle;
import androidx.core.app.RemoteInput;
import androidx.core.app.NotificationManagerCompat;
import org.json.JSONObject;
import java.io.*;
import java.net.*;

// 15/11 (pedido de FitoGF 14:35): responder al Consejo de mentores desde la notificación
public class MentorReplyReceiver extends BroadcastReceiver {
    static final String KEY = "waix_mentor_reply";
    @Override public void onReceive(Context ctx, Intent intent) {
        Bundle b = RemoteInput.getResultsFromIntent(intent);
        if (b == null) return;
        CharSequence cs = b.getCharSequence(KEY);
        if (cs == null) return;
        final String text = cs.toString().trim();
        if (text.isEmpty()) return;
        String de = intent.getStringExtra("de");
        String _de = de == null ? "" : de.trim();
        if ("GROK".equalsIgnoreCase(_de) || "grok".equalsIgnoreCase(_de)) _de = "grok-bot";
        if ("CURSOR".equalsIgnoreCase(_de) || "COMPOSER".equalsIgnoreCase(_de) || "cursor".equalsIgnoreCase(_de) || "composer".equalsIgnoreCase(_de)) _de = "cursor-waix-1";
        final String para = ("manus".equalsIgnoreCase(_de) || "cursor-waix-1".equals(_de)) ? "manus" : ("grok-bot".equals(_de) ? "grok-bot" : "ambos");
        final PendingResult pr = goAsync();
        new Thread(() -> {
            boolean ok = false;
            try {
                HttpURLConnection c = (HttpURLConnection) new URL("http://127.0.0.1:8787/api/consejo").openConnection();
                c.setRequestMethod("POST"); c.setDoOutput(true);
                c.setConnectTimeout(5000); c.setReadTimeout(9000);
                c.setRequestProperty("Content-Type", "application/json");
                try (OutputStream o = c.getOutputStream()) {
                    o.write(new JSONObject().put("texto", text).put("para", para).toString().getBytes("UTF-8"));
                }
                ok = c.getResponseCode() < 300;
                c.disconnect();
            } catch (Exception ignored) { }
            NotifyService.showMentor(ctx, ok ? "Enviado" : "No se envió", (ok ? "Tú (para " + para + "): " : "Reintente desde la app: ") + text, null, null);
            pr.finish();
        }).start();
    }
}
