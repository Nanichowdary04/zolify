package com.nani.zolify;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

// Landing page injected into the music APK. rebrand.py fills in the {{...}} values.
// Texts come from the Supabase app_config table (cached), falling back to the built-in ones.
public class Splash extends Activity {
    static final String SB_URL = "{{SB_URL}}", SB_KEY = "{{SB_KEY}}";
    static final String[][] DEFAULTS = {
        {"name", "{{NAME}}"}, {"tagline", "{{TAGLINE}}"}, {"developer", "{{DEV}}"}, {"quote", ""}, {"accent", "#FF4D2E"}};

    private TextView name, tagline, dev, quote;
    private SharedPreferences prefs;

    private TextView text(float size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setTextSize(size); t.setTextColor(color); t.setGravity(Gravity.CENTER);
        t.setLetterSpacing(0.15f);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }

    private String get(String key) {
        for (String[] d : DEFAULTS) if (d[0].equals(key)) return prefs.getString(key, d[1]);
        return "";
    }

    private void apply() {
        name.setText(get("name"));
        tagline.setText(get("tagline"));
        dev.setText("\n\nDeveloped by " + get("developer"));
        String q = get("quote");
        quote.setText(q.isEmpty() ? "" : "\n“" + q + "”");
        try { tagline.setTextColor(Color.parseColor(get("accent"))); } catch (IllegalArgumentException ignored) { }
    }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        prefs = getSharedPreferences("zolify_config", MODE_PRIVATE);
        int px = (int) (160 * getResources().getDisplayMetrics().density);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setBackgroundColor(Color.parseColor("#0E0E10"));
        int pad = (int) (32 * getResources().getDisplayMetrics().density);
        root.setPadding(pad, 0, pad, 0);
        ImageView logo = new ImageView(this);
        logo.setImageResource(getResources().getIdentifier("brand_fg", "drawable", getPackageName()));
        root.addView(logo, new LinearLayout.LayoutParams(px, px));
        root.addView(name = text(42f, Color.WHITE, true));
        root.addView(tagline = text(13f, Color.parseColor("#FF4D2E"), false));
        root.addView(quote = text(14f, Color.parseColor("#D8D8E0"), false));
        root.addView(dev = text(15f, Color.parseColor("#B0B0B8"), false));
        quote.setLetterSpacing(0f);
        apply();
        setContentView(root);
        if (!SB_URL.isEmpty()) new Thread(this::refresh).start();
        new Handler(Looper.getMainLooper()).postDelayed(() -> {
            startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
                .setClassName(getPackageName(), "com.google.android.apps.youtube.music.activities.MusicActivity"));
            finishAndRemoveTask(); // no leftover card in recents
        }, 1800);
    }

    // Fetch the latest config; any failure keeps the cached values (offline, timeout, bad data).
    private void refresh() {
        HttpURLConnection c = null;
        try {
            c = (HttpURLConnection) new URL(SB_URL + "/rest/v1/app_config?select=key,value").openConnection();
            c.setConnectTimeout(3000); c.setReadTimeout(3000);
            c.setRequestProperty("apikey", SB_KEY);
            if (c.getResponseCode() != 200) return;
            InputStream in = c.getInputStream();
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n);
            JSONArray rows = new JSONArray(out.toString("UTF-8"));
            SharedPreferences.Editor e = prefs.edit();
            for (int i = 0; i < rows.length(); i++) {
                JSONObject r = rows.getJSONObject(i);
                e.putString(r.getString("key"), r.optString("value", ""));
            }
            e.apply();
            runOnUiThread(() -> { if (!isFinishing()) apply(); });
        } catch (Exception ignored) {
        } finally {
            if (c != null) c.disconnect();
        }
    }
}
