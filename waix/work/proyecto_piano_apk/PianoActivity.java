package com.waix.piano;

import android.app.Activity;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.os.Bundle;
import android.view.MotionEvent;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;

public class PianoActivity extends Activity {

    private AudioTrack audioTrack;
    private static final int SAMPLE_RATE = 44100;
    private static final int CHANNEL_CONFIG = AudioFormat.CHANNEL_OUT_MONO;
    private static final int AUDIO_FORMAT = AudioFormat.ENCODING_PCM_16BIT;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.HORIZONTAL);

        // Notas blancas C4 a C5 (MIDI 60 a 72)
        int[] midiNotes = {60, 62, 64, 65, 67, 69, 71, 72};
        String[] noteNames = {"C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"};

        for (int i = 0; i < midiNotes.length; i++) {
            final int midi = midiNotes[i];
            Button button = new Button(this);
            button.setText(noteNames[i]);
            button.setOnClickListener(new View.OnClickListener() {
                @Override
                public void onClick(View v) {
                    playTone(midi);
                }
            });
            layout.addView(button);
        }

        setContentView(layout);
    }

    private void playTone(int midi) {
        // Calcular frecuencia: 440 * 2^((midi - 69) / 12)
        double frequency = 440.0 * Math.pow(2.0, (midi - 69) / 12.0);
        
        // Generar onda seno de 1 segundo
        int duration = 1000; // ms
        int sampleCount = SAMPLE_RATE * duration / 1000;
        short[] samples = new short[sampleCount];
        
        for (int i = 0; i < sampleCount; i++) {
            double t = i / (double) SAMPLE_RATE;
            double value = Math.sin(2 * Math.PI * frequency * t);
            samples[i] = (short) (value * Short.MAX_VALUE * 0.5); // 50% volumen
        }

        // Configurar AudioTrack
        int bufferSize = AudioTrack.getMinBufferSize(SAMPLE_RATE, CHANNEL_CONFIG, AUDIO_FORMAT);
        audioTrack = new AudioTrack(AudioManager.STREAM_MUSIC, SAMPLE_RATE, CHANNEL_CONFIG, AUDIO_FORMAT, bufferSize, AudioTrack.MODE_STATIC);
        audioTrack.write(samples, 0, samples.length);
        audioTrack.play();
        
        // Detener y liberar después de 1 segundo
        new Thread(() -> {
            try {
                Thread.sleep(duration);
                if (audioTrack != null) {
                    audioTrack.stop();
                    audioTrack.release();
                    audioTrack = null;
                }
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }).start();
    }

    @Override
    public boolean onTouchEvent(MotionEvent event) {
        return super.onTouchEvent(event);
    }
}
