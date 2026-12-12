package com.waix.body;

import android.content.*;

// 16/11/2026: botones de la notificación de audio (Player)
public class PlayerReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context ctx, Intent in) {
        if (Player.app == null) Player.app = ctx.getApplicationContext();
        Player.accion(in.getAction());
    }
}
