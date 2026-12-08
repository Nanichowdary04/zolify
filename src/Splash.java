package com.nani.wavora;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

// Landing page injected into the music APK. rebrand.py fills in the {{...}} values.
public class Splash extends Activity {
    private TextView text(String s, float size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s); t.setTextSize(size); t.setTextColor(color); t.setGravity(Gravity.CENTER);
        t.setLetterSpacing(0.15f);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        int px = (int) (160 * getResources().getDisplayMetrics().density);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setBackgroundColor(Color.parseColor("#0E0E10"));
        ImageView logo = new ImageView(this);
        logo.setImageResource(getResources().getIdentifier("brand_fg", "drawable", getPackageName()));
        root.addView(logo, new LinearLayout.LayoutParams(px, px));
        root.addView(text("{{NAME}}", 42f, Color.WHITE, true));
        root.addView(text("{{TAGLINE}}", 13f, Color.parseColor("#FF4D2E"), false));
        root.addView(text("\n\nDeveloped by {{DEV}}", 15f, Color.parseColor("#B0B0B8"), false));
        setContentView(root);
        new Handler(Looper.getMainLooper()).postDelayed(() -> {
            startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
                .setClassName(getPackageName(), "com.google.android.apps.youtube.music.activities.MusicActivity"));
            finishAndRemoveTask(); // no leftover card in recents
        }, 1800);
    }
}
