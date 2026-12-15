package id.mrkx.aicontrol;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.text.InputType;
import android.view.View;
import android.view.WindowInsets;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.net.HttpURLConnection;
import java.net.URI;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private static final String DEFAULT_SERVER = "https://ai.mrkarirai.web.id/";
    private static final String PREFS = "server_settings";
    private static final int BACKGROUND = Color.rgb(15, 23, 36);
    private static final int FOREGROUND = Color.rgb(229, 239, 250);
    private static final int ACCENT = Color.rgb(118, 233, 198);
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private EditText server;
    private Button refresh;
    private TextView status;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setBackgroundColor(BACKGROUND);
        int padding = dp(22);
        page.setPadding(padding, padding, padding, padding);
        page.setOnApplyWindowInsetsListener((view, insets) -> {
            if (android.os.Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets bars = insets.getInsets(WindowInsets.Type.systemBars()
                        | WindowInsets.Type.displayCutout());
                view.setPadding(padding + bars.left, padding + bars.top,
                        padding + bars.right, padding + bars.bottom);
            }
            return insets;
        });

        TextView title = label("MRKX AI Control", 29, ACCENT);
        title.setTypeface(null, Typeface.BOLD);
        if (android.os.Build.VERSION.SDK_INT >= 28) {
            title.setAccessibilityHeading(true);
        }
        page.addView(title);
        page.addView(label("Status website dan akses dashboard privat", 17, FOREGROUND));

        TextView serverLabel = label("Alamat dashboard HTTPS", 15, FOREGROUND);
        page.addView(serverLabel);
        server = new EditText(this);
        server.setId(View.generateViewId());
        serverLabel.setLabelFor(server.getId());
        server.setTextColor(FOREGROUND);
        server.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        server.setSingleLine(true);
        server.setFreezesText(true);
        server.setText(getSharedPreferences(PREFS, MODE_PRIVATE).getString("url", DEFAULT_SERVER));
        page.addView(server);

        Button dashboard = new Button(this);
        dashboard.setText("Masuk ke dashboard di browser");
        dashboard.setOnClickListener(view -> useServer(true));
        page.addView(dashboard);

        refresh = new Button(this);
        refresh.setText("Periksa koneksi");
        refresh.setOnClickListener(view -> useServer(false));
        page.addView(refresh);
        status = label("Tekan Periksa koneksi untuk mengambil status terbaru.", 16, FOREGROUND);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        page.addView(status);

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.addView(page);
        setContentView(scroll);
    }

    private void useServer(boolean openBrowser) {
        URI address;
        try {
            address = URI.create(server.getText().toString().trim());
            if (!"https".equalsIgnoreCase(address.getScheme()) || address.getHost() == null
                    || address.getUserInfo() != null || address.getRawQuery() != null
                    || address.getRawFragment() != null) {
                throw new IllegalArgumentException();
            }
        } catch (IllegalArgumentException error) {
            server.setError("Masukkan alamat HTTPS tanpa kredensial, query, atau fragmen.");
            return;
        }
        getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString("url", address.toString()).apply();
        if (openBrowser) {
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(address.toString())));
            } catch (android.content.ActivityNotFoundException error) {
                status.setText("Browser HTTPS tidak tersedia di perangkat.");
            }
            return;
        }

        refresh.setEnabled(false);
        status.setText("Memeriksa koneksi…");
        worker.execute(() -> {
            String result = "Dashboard privat · " + probe(address, true)
                    + "\n\nMRKARIR AI · " + probe(URI.create("https://mrkarirai.web.id/"), false)
                    + "\n\nPeluangKu · " + probe(URI.create("https://peluangku.web.id/"), false)
                    + "\n\nSorot AI · " + probe(URI.create("https://sorot-ai.oksi61073.workers.dev/"), false);
            runOnUiThread(() -> {
                if (!isDestroyed()) {
                    status.setText(result);
                    refresh.setEnabled(true);
                }
            });
        });
    }

    private String probe(URI address, boolean privateDashboard) {
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection) address.toURL().openConnection();
            connection.setConnectTimeout(4500);
            connection.setReadTimeout(4500);
            connection.setInstanceFollowRedirects(false);
            connection.setRequestMethod("GET");
            int code = connection.getResponseCode();
            if (code >= 200 && code < 300) {
                return privateDashboard ? "Merespons HTTP " + code : "Tersedia (HTTP " + code + ")";
            }
            if (privateDashboard && (code == 401 || code == 403 || code >= 300 && code < 400)) {
                return "Perlu diperiksa di browser (HTTP " + code + ")";
            }
            return "HTTP " + code;
        } catch (java.io.IOException error) {
            return "Belum dapat dihubungi";
        } finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }

    private TextView label(String value, int size, int color) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        view.setPadding(0, dp(10), 0, dp(10));
        return view;
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    @Override
    protected void onDestroy() {
        worker.shutdownNow();
        super.onDestroy();
    }
}
