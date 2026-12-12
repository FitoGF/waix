package com.waix.body;

import android.content.Context;
import android.net.Uri;
import android.os.Bundle;
import android.util.AttributeSet;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.webkit.WebView;

import androidx.core.view.inputmethod.EditorInfoCompat;
import androidx.core.view.inputmethod.InputConnectionCompat;
import androidx.core.view.inputmethod.InputContentInfoCompat;

/**
 * 18/11 FitoGF: declara MIME de pegado para que Gboard no diga
 * «Waix no permite pegar imágenes aquí» y entrega el URI al Activity.
 */
public class WaixWebView extends WebView {
    public interface PegadoListener {
        /** @return true si se aceptó el contenido */
        boolean onCommitContent(Uri uri, String mime);
    }

    private PegadoListener pegadoListener;

    public WaixWebView(Context context) { super(context); }
    public WaixWebView(Context context, AttributeSet attrs) { super(context, attrs); }
    public WaixWebView(Context context, AttributeSet attrs, int defStyleAttr) { super(context, attrs, defStyleAttr); }

    public void setPegadoListener(PegadoListener l) { pegadoListener = l; }

    private static final String[] MIME = new String[]{
            "image/*", "video/*", "audio/*", "application/*", "text/*", "*/*"
    };

    @Override
    public InputConnection onCreateInputConnection(EditorInfo outAttrs) {
        InputConnection ic = super.onCreateInputConnection(outAttrs);
        if (ic == null) return null;
        EditorInfoCompat.setContentMimeTypes(outAttrs, MIME);
        return InputConnectionCompat.createWrapper(ic, outAttrs, new InputConnectionCompat.OnCommitContentListener() {
            @Override
            public boolean onCommitContent(InputContentInfoCompat info, int flags, Bundle opts) {
                if (pegadoListener == null || info == null) return false;
                try {
                    info.requestPermission();
                } catch (Exception ignored) { }
                Uri uri = info.getContentUri();
                String mime = null;
                try {
                    if (info.getDescription() != null && info.getDescription().getMimeTypeCount() > 0)
                        mime = info.getDescription().getMimeType(0);
                } catch (Exception ignored) { }
                try {
                    return pegadoListener.onCommitContent(uri, mime);
                } finally {
                    try { info.releasePermission(); } catch (Exception ignored) { }
                }
            }
        });
    }
}
