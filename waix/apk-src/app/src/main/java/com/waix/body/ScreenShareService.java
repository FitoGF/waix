package com.waix.body;

import android.app.*;
import android.content.*;
import android.content.pm.ServiceInfo;
import android.graphics.*;
import android.hardware.display.DisplayManager;
import android.hardware.display.VirtualDisplay;
import android.media.Image;
import android.media.ImageReader;
import android.media.projection.*;
import android.os.*;
import android.util.DisplayMetrics;
import android.view.WindowManager;
import androidx.core.app.NotificationCompat;
import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.ByteBuffer;

/** 22/11 FitoGF: captura nativa MediaProjection → /api/live/screen (fix FGS type). */
public class ScreenShareService extends Service {
    public static final String ACTION_START = "com.waix.body.SCREEN_START";
    public static final String ACTION_STOP = "com.waix.body.SCREEN_STOP";
    public static final String EXTRA_RESULT_CODE = "code";
    public static final String EXTRA_DATA = "data";
    static final String CH = "waix_screen";
    static final int ID = 41;
    static volatile boolean running = false;

    private MediaProjection projection;
    private VirtualDisplay virtualDisplay;
    private ImageReader imageReader;
    private HandlerThread thread;
    private Handler handler;
    private int width, height, density;
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            if (!running) return;
            captureOnce();
            if (handler != null) handler.postDelayed(this, 2500);
        }
    };

    @Override public void onCreate() {
        super.onCreate();
        NotificationManager nm = getSystemService(NotificationManager.class);
        if (nm != null && nm.getNotificationChannel(CH) == null) {
            NotificationChannel c = new NotificationChannel(CH, "Waix pantalla", NotificationManager.IMPORTANCE_LOW);
            c.setShowBadge(false);
            nm.createNotificationChannel(c);
        }
    }

    private Notification buildNotif() {
        return new NotificationCompat.Builder(this, CH)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle("Waix comparte la pantalla")
            .setContentText("Los mentores pueden ver lo que usted ve")
            .setOngoing(true)
            .setContentIntent(NotifyService.openApp(this))
            .build();
    }

    private void promoteForeground() {
        Notification n = buildNotif();
        // API 29+: tipar FGS; en 34+ es obligatorio para MediaProjection
        if (Build.VERSION.SDK_INT >= 29) {
            startForeground(ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
        } else {
            startForeground(ID, n);
        }
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        // Siempre promover FGS primero (evita SecurityException al getMediaProjection)
        try { promoteForeground(); } catch (Exception e) {
            try { startForeground(ID, buildNotif()); } catch (Exception ignored) {}
        }
        if (intent == null) { stopSelf(); return START_NOT_STICKY; }
        String act = intent.getAction();
        if (ACTION_STOP.equals(act)) { stopShare(); stopSelf(); return START_NOT_STICKY; }
        if (!ACTION_START.equals(act)) return START_NOT_STICKY;
        int code = intent.getIntExtra(EXTRA_RESULT_CODE, 0);
        Intent data;
        if (Build.VERSION.SDK_INT >= 33) {
            data = intent.getParcelableExtra(EXTRA_DATA, Intent.class);
        } else {
            data = intent.getParcelableExtra(EXTRA_DATA);
        }
        if (data == null) { stopShare(); stopSelf(); return START_NOT_STICKY; }
        try {
            startShare(code, data);
        } catch (Exception e) {
            notifyJs(false);
            try {
                android.widget.Toast.makeText(getApplicationContext(),
                    "Pantalla: " + (e.getMessage() != null ? e.getMessage() : e),
                    android.widget.Toast.LENGTH_LONG).show();
            } catch (Exception ignored) {}
            stopShare();
            stopSelf();
        }
        return START_STICKY;
    }

    private void startShare(int resultCode, Intent data) {
        stopShareInternal(false);
        MediaProjectionManager mpm = (MediaProjectionManager) getSystemService(MEDIA_PROJECTION_SERVICE);
        if (mpm == null) throw new IllegalStateException("sin MediaProjectionManager");
        // Reafirmar FGS tipado justo antes de crear la proyección
        promoteForeground();
        projection = mpm.getMediaProjection(resultCode, data);
        if (projection == null) throw new IllegalStateException("proyección nula");
        Handler main = new Handler(Looper.getMainLooper());
        projection.registerCallback(new MediaProjection.Callback() {
            @Override public void onStop() {
                running = false;
                stopShare();
                stopSelf();
            }
        }, main);

        WindowManager wm = (WindowManager) getSystemService(WINDOW_SERVICE);
        DisplayMetrics dm = new DisplayMetrics();
        wm.getDefaultDisplay().getRealMetrics(dm);
        density = dm.densityDpi;
        float scale = Math.min(1f, 720f / Math.max(dm.widthPixels, dm.heightPixels));
        width = Math.max(2, ((int)(dm.widthPixels * scale)) & ~1);
        height = Math.max(2, ((int)(dm.heightPixels * scale)) & ~1);

        imageReader = ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 2);
        virtualDisplay = projection.createVirtualDisplay(
            "waix-screen", width, height, density,
            DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,
            imageReader.getSurface(), null, null);

        thread = new HandlerThread("waix-screen");
        thread.start();
        handler = new Handler(thread.getLooper());
        running = true;
        handler.post(tick);
        notifyJs(true);
    }

    private void captureOnce() {
        if (imageReader == null) return;
        Image img = null;
        try {
            img = imageReader.acquireLatestImage();
            if (img == null) return;
            Image.Plane[] planes = img.getPlanes();
            if (planes == null || planes.length == 0) return;
            ByteBuffer buf = planes[0].getBuffer();
            int pixelStride = planes[0].getPixelStride();
            int rowStride = planes[0].getRowStride();
            int rowPadding = rowStride - pixelStride * width;
            Bitmap bmp = Bitmap.createBitmap(width + rowPadding / pixelStride, height, Bitmap.Config.ARGB_8888);
            bmp.copyPixelsFromBuffer(buf);
            Bitmap cropped = Bitmap.createBitmap(bmp, 0, 0, width, height);
            if (cropped != bmp) bmp.recycle();
            ByteArrayOutputStream bos = new ByteArrayOutputStream();
            cropped.compress(Bitmap.CompressFormat.JPEG, 70, bos);
            cropped.recycle();
            postFrame(bos.toByteArray());
        } catch (Exception ignored) {
        } finally {
            if (img != null) try { img.close(); } catch (Exception ignored) {}
        }
    }

    private void postFrame(byte[] jpeg) {
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL("http://127.0.0.1:8787/api/live/screen").openConnection();
            c.setConnectTimeout(2500);
            c.setReadTimeout(4000);
            c.setDoOutput(true);
            c.setRequestMethod("POST");
            c.setRequestProperty("Content-Type", "image/jpeg");
            c.setFixedLengthStreamingMode(jpeg.length);
            try (OutputStream os = c.getOutputStream()) { os.write(jpeg); }
            c.getResponseCode();
        } catch (Exception ignored) {
        } finally {
            if (c != null) c.disconnect();
        }
    }

    private void notifyJs(boolean on) {
        try {
            Intent i = new Intent("com.waix.body.SCREEN_STATE");
            i.setPackage(getPackageName());
            i.putExtra("on", on);
            sendBroadcast(i);
        } catch (Exception ignored) {}
    }

    private void stopShare() { stopShareInternal(true); }

    private void stopShareInternal(boolean notify) {
        running = false;
        try { if (handler != null) handler.removeCallbacksAndMessages(null); } catch (Exception ignored) {}
        handler = null;
        try { if (thread != null) thread.quitSafely(); } catch (Exception ignored) {}
        thread = null;
        try { if (virtualDisplay != null) virtualDisplay.release(); } catch (Exception ignored) {}
        virtualDisplay = null;
        try { if (imageReader != null) imageReader.close(); } catch (Exception ignored) {}
        imageReader = null;
        try { if (projection != null) projection.stop(); } catch (Exception ignored) {}
        projection = null;
        if (notify) notifyJs(false);
        try { stopForeground(true); } catch (Exception ignored) {}
    }

    @Override public void onDestroy() {
        stopShare();
        super.onDestroy();
    }

    @Override public IBinder onBind(Intent intent) { return null; }
}
