package com.waix.body;

import android.content.*;
import android.os.Bundle;
import androidx.core.app.RemoteInput;
import org.json.JSONObject;
import java.io.*;
import java.net.*;

public class ReplyReceiver extends BroadcastReceiver {
    static final String KEY = "waix_reply";
    @Override public void onReceive(Context ctx, Intent intent) {
        Bundle b = RemoteInput.getResultsFromIntent(intent);
        if (b == null) return;
        CharSequence cs = b.getCharSequence(KEY);
        if (cs == null) return;
        final String text = cs.toString();
        final PendingResult pr = goAsync();
        NotifyService.show(ctx, "Tú: " + text + "\n(Waix está pensando…)");
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL("http://127.0.0.1:8787/api/chat").openConnection();
                c.setRequestMethod("POST"); c.setDoOutput(true);
                c.setConnectTimeout(5000); c.setReadTimeout(9000);
                c.setRequestProperty("Content-Type", "application/json");
                try (OutputStream o = c.getOutputStream()) { o.write(new JSONObject().put("text", text).toString().getBytes("UTF-8")); }
                c.getResponseCode();
                c.disconnect();
            } catch (Exception ignored) {
                // la respuesta llegará luego por /api/notify
            } finally { pr.finish(); }
        }).start();
    }
}
