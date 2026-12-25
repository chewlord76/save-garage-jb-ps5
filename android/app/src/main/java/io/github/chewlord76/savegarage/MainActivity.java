// Adapted from Billyym1/savegarage-apk. (https://github.com/Billyym1/savegarage-apk.)
package io.github.chewlord76.savegarage;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import android.view.WindowManager;
import android.webkit.ConsoleMessage;
import android.webkit.DownloadListener;
import android.webkit.JavascriptInterface;
import android.webkit.JsPromptResult;
import android.webkit.JsResult;
import android.webkit.URLUtil;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;

public class MainActivity extends Activity {
    private static final String URL_UI = "http://127.0.0.1:7283";
    private static boolean started;
    private WebView web;
    private ValueCallback<Uri[]> picker;
    private android.widget.LinearLayout panel;
    private android.widget.TextView label;
    private android.widget.ProgressBar bar;
    private final android.os.Handler ticker = new android.os.Handler(android.os.Looper.getMainLooper());
    private final java.util.concurrent.ExecutorService worker = java.util.concurrent.Executors.newSingleThreadExecutor();
    private String finished = "";
    private long finishedAt;

    private final Runnable tick = new Runnable() {
        @Override public void run() {
            worker.execute(() -> {
                if (Python.isStarted()) {
                    String s = Python.getInstance().getModule("boot").callAttr("status").toString();
                    ticker.post(() -> showStatus(s.split("\\|", 4)));
                }
                ticker.postDelayed(this, 1000);
            });
        }
    };

    private void showStatus(String[] s) {
        if (s.length < 4 || s[0].equals("idle")) {
            panel.setVisibility(android.view.View.GONE);
            return;
        }
        if (!s[0].equals("running")) {
            String id = s[0] + s[1];
            if (!id.equals(finished)) {
                finished = id;
                finishedAt = System.currentTimeMillis();
            }
            if (System.currentTimeMillis() - finishedAt > 10000) {
                panel.setVisibility(android.view.View.GONE);
                return;
            }
        }
        int percent = Integer.parseInt(s[2]);
        panel.setVisibility(android.view.View.VISIBLE);
        bar.setIndeterminate(percent < 0);
        if (percent >= 0) bar.setProgress(percent);
        label.setText(s[3]);
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.addJavascriptInterface(new Object() {
            @JavascriptInterface public void exportFile(String selection, String name) {
                new Thread(() -> saveToDownloads(
                    URL_UI + "/api/local-file?selectionId=" + enc(selection),
                    name
                )).start();
            }
        }, "SG");
        web.setDownloadListener(new DownloadListener() {
            @Override public void onDownloadStart(String url, String ua, String contentDisp, String mime, long len) {
                if (url != null && url.startsWith("http://127.0.0.1")) {
                    String guess = URLUtil.guessFileName(url, contentDisp, mime);
                    new Thread(() -> saveToDownloads(url, guess)).start();
                } else if (url != null) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url)));
                    } catch (android.content.ActivityNotFoundException ignored) { }
                }
            }
        });
        getWindow().setStatusBarColor(0xFF0B0A0F);
        getWindow().setNavigationBarColor(0xFF0B0A0F);
        web.setBackgroundColor(0xFF0B0A0F);
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                if ("127.0.0.1".equals(r.getUrl().getHost())) return false;
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl()));
                } catch (android.content.ActivityNotFoundException ignored) { }
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (picker != null) picker.onReceiveValue(null);
                picker = cb;
                startActivityForResult(p.createIntent(), 1);
                return true;
            }
            @Override public boolean onJsAlert(WebView v, String url, String message, JsResult result) {
                if (isFinishing() || isDestroyed()) { result.cancel(); return true; }
                new AlertDialog.Builder(MainActivity.this)
                    .setMessage(message == null ? "" : message)
                    .setPositiveButton("OK", (d, w) -> result.confirm())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }
            @Override public boolean onJsConfirm(WebView v, String url, String message, JsResult result) {
                if (isFinishing() || isDestroyed()) { result.cancel(); return true; }
                new AlertDialog.Builder(MainActivity.this)
                    .setMessage(message == null ? "" : message)
                    .setPositiveButton("OK", (d, w) -> result.confirm())
                    .setNegativeButton("Cancel", (d, w) -> result.cancel())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }
            @Override public boolean onJsPrompt(WebView v, String url, String message, String def, JsPromptResult result) {
                if (isFinishing() || isDestroyed()) { result.cancel(); return true; }
                final android.widget.EditText input = new android.widget.EditText(MainActivity.this);
                input.setText(def == null ? "" : def);
                new AlertDialog.Builder(MainActivity.this)
                    .setMessage(message == null ? "" : message)
                    .setView(input)
                    .setPositiveButton("OK", (d, w) -> result.confirm(input.getText().toString()))
                    .setNegativeButton("Cancel", (d, w) -> result.cancel())
                    .setOnCancelListener(d -> result.cancel())
                    .show();
                return true;
            }
            @Override public boolean onConsoleMessage(ConsoleMessage m) {
                if (m != null && m.messageLevel() == ConsoleMessage.MessageLevel.ERROR) {
                    Log.e("SaveGarageJS", m.sourceId() + ":" + m.lineNumber() + " " + m.message());
                }
                return true;
            }
        });
        android.widget.LinearLayout root = new android.widget.LinearLayout(this);
        root.setOrientation(android.widget.LinearLayout.VERTICAL);
        root.addView(web, new android.widget.LinearLayout.LayoutParams(-1, 0, 1f));
        panel = new android.widget.LinearLayout(this);
        panel.setOrientation(android.widget.LinearLayout.VERTICAL);
        panel.setBackgroundColor(0xFF1B1030);
        panel.setPadding(40, 24, 40, 32);
        panel.setVisibility(android.view.View.GONE);
        label = new android.widget.TextView(this);
        label.setTextColor(0xFFFFFFFF);
        label.setTextSize(15);
        bar = new android.widget.ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        bar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xFFF72585));
        bar.setIndeterminateTintList(android.content.res.ColorStateList.valueOf(0xFFF72585));
        panel.addView(label);
        panel.addView(bar, new android.widget.LinearLayout.LayoutParams(-1, -2));
        root.addView(panel, new android.widget.LinearLayout.LayoutParams(-1, -2));
        setContentView(root);
        ticker.post(tick);
        web.loadDataWithBaseURL(null,
            "<body style='margin:0;height:100vh;display:flex;flex-direction:column;"
                + "align-items:center;justify-content:center;font-family:sans-serif;color:#fff;"
                + "background:linear-gradient(#3A0CA3,#F72585,#FF9E00)'><h1>Save Garage</h1><p>Starting up…</p></body>",
            "text/html", "utf-8", null);
        if (!started) {
            started = true;
            runEngine();
        }
        waitForPage();
    }

    private static String enc(String s) {
        try {
            return URLEncoder.encode(s == null ? "" : s, "UTF-8");
        } catch (Exception e) {
            return "";
        }
    }

    private void saveToDownloads(String url, String name) {
        String message;
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
            c.setConnectTimeout(10000);
            c.setReadTimeout(120000);
            if (c.getResponseCode() != 200) throw new IOException("the program answered " + c.getResponseCode());
            String file = (name == null || name.isEmpty() ? "save_export.bin" : name).replaceAll("[^A-Za-z0-9._-]", "_");
            try (InputStream in = c.getInputStream()) {
                if (android.os.Build.VERSION.SDK_INT >= 29) {
                    android.content.ContentValues v = new android.content.ContentValues();
                    v.put("_display_name", file);
                    v.put("mime_type", "application/octet-stream");
                    v.put("relative_path", "Download/SaveGarage");
                    Uri uri = getContentResolver().insert(android.provider.MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
                    try (OutputStream out = getContentResolver().openOutputStream(uri)) {
                        copy(in, out);
                    }
                    message = "Saved to Downloads/SaveGarage/" + file;
                } else {
                    File target = new File(getExternalFilesDir(null), file);
                    try (OutputStream out = new FileOutputStream(target)) {
                        copy(in, out);
                    }
                    message = "Saved to " + target.getPath();
                }
            }
        } catch (Exception e) {
            message = "Export failed: " + e.getMessage();
        }
        String text = message;
        runOnUiThread(() -> android.widget.Toast.makeText(this, text, android.widget.Toast.LENGTH_LONG).show());
    }

    private static void copy(InputStream in, OutputStream out) throws IOException {
        byte[] buf = new byte[65536];
        for (int n; (n = in.read(buf)) > 0; ) out.write(buf, 0, n);
    }

    private void show(String text) {
        web.loadDataWithBaseURL(null, "<pre style='white-space:pre-wrap;padding:24px'>"
            + text.replace("&", "&amp;").replace("<", "&lt;") + "</pre>", "text/html", "utf-8", null);
    }

    private void runEngine() {
        new Thread(() -> {
            try {
                File zip = new File(getCacheDir(), "sg.zip");
                try (InputStream in = getAssets().open("sg.zip"); OutputStream out = new FileOutputStream(zip)) {
                    copy(in, out);
                }
                if (!Python.isStarted()) Python.start(new AndroidPlatform(getApplicationContext()));
                String result = Python.getInstance().getModule("boot")
                    .callAttr("start", zip.getPath(), getFilesDir().getPath()).toString();
                runOnUiThread(() -> show(result));
            } catch (Exception e) {
                runOnUiThread(() -> show(e.toString()));
            }
        }).start();
    }

    private void waitForPage() {
        new Thread(() -> {
            for (int i = 0; i < 180; i++) {
                try {
                    HttpURLConnection c = (HttpURLConnection) new URL(URL_UI).openConnection();
                    c.setConnectTimeout(1000);
                    c.getResponseCode();
                    runOnUiThread(() -> web.loadUrl(URL_UI));
                    return;
                } catch (IOException e) {
                    try { Thread.sleep(1000); } catch (InterruptedException x) { return; }
                }
            }
        }).start();
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        if (request == 1 && picker != null) {
            picker.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result, data));
            picker = null;
        }
    }

    @Override public boolean onKeyDown(int code, android.view.KeyEvent event) {
        if (code != android.view.KeyEvent.KEYCODE_VOLUME_DOWN || !Python.isStarted()) {
            return super.onKeyDown(code, event);
        }
        if (event.getRepeatCount() == 0) new Thread(() -> {
            String text = Python.getInstance().getModule("boot").callAttr("report").toString();
            runOnUiThread(() -> {
                ((android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE))
                    .setPrimaryClip(android.content.ClipData.newPlainText("report", text));
                new android.app.AlertDialog.Builder(this).setTitle("Copied")
                    .setMessage(text).setPositiveButton("Close", null).show();
            });
        }).start();
        return true;
    }

    private long lastBack;

    @Override public void onBackPressed() {
        String js = "(function(){"
            + "var d=Array.from(document.querySelectorAll('dialog[open]')).pop();if(d){d.close();return 1}"
            + "var t=document.querySelector('.toast.pb-toast.show');if(t){var b=Array.from(t.querySelectorAll('button'))"
            + ".find(function(x){return x.textContent.trim()==='Close'});if(b){b.click();return 1}}"
            + "var p=document.querySelector('#passed');if(p&&!p.hidden){p.hidden=true;return 1}"
            + "if(document.body.classList.contains('st-open')){document.dispatchEvent("
            + "new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));return 1}"
            + "if(window.scrollY>200){window.scrollTo({top:0,behavior:'smooth'});return 1}"
            + "return 0})()";
        web.evaluateJavascript(js, result -> {
            if ("1".equals(result)) return;
            if (web.canGoBack()) { web.goBack(); return; }
            long time = System.currentTimeMillis();
            if (time - lastBack < 2000) { moveTaskToBack(true); return; }
            lastBack = time;
            android.widget.Toast.makeText(this, "Press back again to leave", android.widget.Toast.LENGTH_SHORT).show();
        });
    }
}
