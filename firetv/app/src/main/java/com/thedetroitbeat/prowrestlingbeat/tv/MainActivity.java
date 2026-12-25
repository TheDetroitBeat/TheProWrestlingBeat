package com.thedetroitbeat.prowrestlingbeat.tv;

import android.app.Activity;
import android.app.AlertDialog;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.ui.PlayerView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;

public class MainActivity extends Activity {
    private static final String PREFS = "pwbtv";
    private static final String SOURCES = "sources";
    private final ArrayList<StreamSource> sources = new ArrayList<>();
    private LinearLayout root;
    private ExoPlayer player;
    private PlayerView playerView;
    private boolean showingPlayer = false;

    private static class StreamSource {
        String name;
        String url;
        StreamSource(String name, String url) { this.name = name; this.url = url; }
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        loadSources();
        showHome();
    }

    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private GradientDrawable shape(int color, int stroke) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(10));
        if (stroke != 0) d.setStroke(dp(1), stroke);
        return d;
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER_VERTICAL);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private TextView action(String label, Runnable click) {
        TextView b = text(label, 18, Color.WHITE, true);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(22), dp(14), dp(22), dp(14));
        b.setBackground(shape(0xFF242424, 0xFF555555));
        b.setFocusable(true);
        b.setClickable(true);
        b.setOnFocusChangeListener((v, focused) ->
                v.setBackground(shape(focused ? 0xFFD71920 : 0xFF242424,
                        focused ? 0xFFFFFFFF : 0xFF555555)));
        b.setOnClickListener(v -> click.run());
        return b;
    }

    private void baseScreen() {
        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF090909);
        root.setPadding(dp(42), dp(28), dp(42), dp(28));
        setContentView(root);
    }

    private void showHome() {
        showingPlayer = false;
        releasePlayer();
        baseScreen();

        TextView brand = text("THE PRO WRESTLING BEAT", 30, Color.WHITE, true);
        root.addView(brand, new LinearLayout.LayoutParams(-1, dp(48)));
        TextView sub = text("YOUR WRESTLING. YOUR SCREEN.", 13, 0xFFBDBDBD, true);
        root.addView(sub, new LinearLayout.LayoutParams(-1, dp(28)));

        TextView section = text("MY VIDEO SOURCES", 17, 0xFFD71920, true);
        LinearLayout.LayoutParams sectionParams = new LinearLayout.LayoutParams(-1, dp(44));
        sectionParams.topMargin = dp(20);
        root.addView(section, sectionParams);

        TextView note = text("Add direct HLS, DASH or MP4 stream links. Your list stays on this Fire TV.", 14, 0xFFAAAAAA, false);
        root.addView(note, new LinearLayout.LayoutParams(-1, dp(32)));

        ScrollView scroll = new ScrollView(this);
        LinearLayout list = new LinearLayout(this);
        list.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(list);
        LinearLayout.LayoutParams scrollParams = new LinearLayout.LayoutParams(-1, 0, 1f);
        scrollParams.topMargin = dp(8);
        root.addView(scroll, scrollParams);

        if (sources.isEmpty()) {
            TextView empty = text("No sources added yet. Add a stream link to get started.", 18, 0xFFDDDDDD, false);
            empty.setPadding(dp(18), dp(20), dp(18), dp(20));
            empty.setBackground(shape(0xFF171717, 0xFF333333));
            list.addView(empty, new LinearLayout.LayoutParams(-1, dp(82)));
        } else {
            for (int i = 0; i < sources.size(); i++) {
                final StreamSource source = sources.get(i);
                LinearLayout row = new LinearLayout(this);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dp(16), dp(8), dp(12), dp(8));
                row.setBackground(shape(0xFF171717, 0xFF333333));
                LinearLayout.LayoutParams rowParams = new LinearLayout.LayoutParams(-1, dp(72));
                rowParams.bottomMargin = dp(9);
                list.addView(row, rowParams);

                LinearLayout labels = new LinearLayout(this);
                labels.setOrientation(LinearLayout.VERTICAL);
                TextView name = text(source.name, 18, Color.WHITE, true);
                TextView url = text(source.url, 11, 0xFFAAAAAA, false);
                url.setSingleLine(true);
                url.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
                labels.addView(name);
                labels.addView(url);
                row.addView(labels, new LinearLayout.LayoutParams(0, -1, 1f));

                TextView play = action("PLAY", () -> playSource(source));
                row.addView(play, new LinearLayout.LayoutParams(dp(112), dp(48)));
                TextView remove = action("×", () -> confirmRemove(source));
                LinearLayout.LayoutParams removeParams = new LinearLayout.LayoutParams(dp(54), dp(48));
                removeParams.leftMargin = dp(8);
                row.addView(remove, removeParams);
            }
        }

        LinearLayout actions = new LinearLayout(this);
        actions.setGravity(Gravity.CENTER_VERTICAL);
        actions.setOrientation(LinearLayout.HORIZONTAL);
        LinearLayout.LayoutParams actionsParams = new LinearLayout.LayoutParams(-1, dp(68));
        actionsParams.topMargin = dp(14);
        root.addView(actions, actionsParams);
        actions.addView(action("+  ADD VIDEO SOURCE", this::showAddDialog),
                new LinearLayout.LayoutParams(dp(270), dp(54)));
        TextView help = text("  Supports direct .m3u8, .mpd and .mp4 links", 13, 0xFF888888, false);
        actions.addView(help);
        if (!sources.isEmpty()) {
            root.post(() -> {
                if (list.getChildCount() > 0) {
                    View first = list.getChildAt(0);
                    if (first instanceof LinearLayout && ((LinearLayout) first).getChildCount() > 1)
                        ((LinearLayout) first).getChildAt(1).requestFocus();
                }
            });
        } else {
            root.post(() -> actions.getChildAt(0).requestFocus());
        }
    }

    private void showAddDialog() {
        LinearLayout fields = new LinearLayout(this);
        fields.setPadding(dp(20), dp(8), dp(20), dp(4));
        fields.setOrientation(LinearLayout.VERTICAL);
        EditText name = new EditText(this);
        name.setSingleLine(true);
        name.setHint("Source name (e.g. Live channel)");
        name.setTextColor(Color.WHITE);
        name.setHintTextColor(0xFF999999);
        name.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        EditText url = new EditText(this);
        url.setSingleLine(true);
        url.setHint("https://... stream URL");
        url.setTextColor(Color.WHITE);
        url.setHintTextColor(0xFF999999);
        url.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        fields.addView(name);
        fields.addView(url);
        new AlertDialog.Builder(this)
                .setTitle("Add video source")
                .setMessage("Use a direct video stream URL (HLS, DASH or MP4).")
                .setView(fields)
                .setNegativeButton("Cancel", null)
                .setPositiveButton("Save", (dialog, which) -> {
                    String n = name.getText().toString().trim();
                    String u = url.getText().toString().trim();
                    if (n.isEmpty()) n = "My stream";
                    Uri parsed = Uri.parse(u);
                    if (!(u.startsWith("https://") || u.startsWith("http://")) || parsed.getHost() == null) {
                        Toast.makeText(this, "Enter a valid http or https stream URL.", Toast.LENGTH_LONG).show();
                        return;
                    }
                    sources.add(new StreamSource(n, u));
                    saveSources();
                    showHome();
                }).show();
    }

    private void confirmRemove(StreamSource source) {
        new AlertDialog.Builder(this)
                .setTitle("Remove source?")
                .setMessage(source.name)
                .setNegativeButton("Cancel", null)
                .setPositiveButton("Remove", (d, w) -> {
                    sources.remove(source);
                    saveSources();
                    showHome();
                }).show();
    }

    private void playSource(StreamSource source) {
        showingPlayer = true;
        baseScreen();
        root.setPadding(0, 0, 0, 0);
        playerView = new PlayerView(this);
        playerView.setUseController(true);
        playerView.setShowBuffering(PlayerView.SHOW_BUFFERING_WHEN_PLAYING);
        root.addView(playerView, new LinearLayout.LayoutParams(-1, -1));

        player = new ExoPlayer.Builder(this).build();
        playerView.setPlayer(player);
        player.addListener(new Player.Listener() {
            @Override public void onPlayerError(PlaybackException error) {
                Toast.makeText(MainActivity.this, "This stream could not be played. Check the link or format.", Toast.LENGTH_LONG).show();
            }
        });
        player.setMediaItem(MediaItem.fromUri(source.url));
        player.prepare();
        player.play();
        playerView.requestFocus();
    }

    private void releasePlayer() {
        if (player != null) {
            player.release();
            player = null;
        }
        if (playerView != null) {
            playerView.setPlayer(null);
            playerView = null;
        }
    }

    private void saveSources() {
        JSONArray array = new JSONArray();
        try {
            for (StreamSource source : sources) {
                JSONObject item = new JSONObject();
                item.put("name", source.name);
                item.put("url", source.url);
                array.put(item);
            }
            getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString(SOURCES, array.toString()).apply();
        } catch (Exception ignored) { }
    }

    private void loadSources() {
        String saved = getSharedPreferences(PREFS, MODE_PRIVATE).getString(SOURCES, "[]");
        try {
            JSONArray array = new JSONArray(saved);
            for (int i = 0; i < array.length(); i++) {
                JSONObject item = array.getJSONObject(i);
                sources.add(new StreamSource(item.optString("name", "Stream"), item.optString("url", "")));
            }
        } catch (Exception ignored) { }
    }

    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if (event.getAction() == KeyEvent.ACTION_UP && event.getKeyCode() == KeyEvent.KEYCODE_BACK && showingPlayer) {
            showHome();
            return true;
        }
        return super.dispatchKeyEvent(event);
    }

    @Override protected void onDestroy() {
        releasePlayer();
        super.onDestroy();
    }
}
