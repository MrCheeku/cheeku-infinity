package app.cheeku.infinity;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int BG = 0xFF07111F;
    private static final int PANEL = 0xFF101E32;
    private static final int PANEL_ALT = 0xFF14243B;
    private static final int BLUE = 0xFF60A5FA;
    private static final int TEXT = 0xFFF3F7FC;
    private static final int MUTED = 0xFFA8B7CA;
    private static final int BORDER = 0xFF263B56;

    private final List<JSONObject> projects = new ArrayList<>();
    private LinearLayout projectList;
    private TextView resultCount;
    private String activeFilter = "all";
    private String searchQuery = "";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        loadCatalogue();
        setContentView(createScreen());
        renderProjects();
    }

    private void loadCatalogue() {
        projects.clear();
        try (InputStream input = getAssets().open("catalog.json");
             BufferedReader reader = new BufferedReader(
                     new InputStreamReader(input, StandardCharsets.UTF_8))) {
            StringBuilder json = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                json.append(line);
            }
            JSONObject catalogue = new JSONObject(json.toString());
            if (!"first-party".equals(catalogue.optString("ownership"))) {
                throw new IllegalStateException("Catalogue is not marked first-party.");
            }
            JSONArray items = catalogue.getJSONArray("projects");
            for (int i = 0; i < items.length(); i++) {
                projects.add(items.getJSONObject(i));
            }
        } catch (Exception error) {
            Toast.makeText(this, "Could not load the first-party workspace catalogue.",
                    Toast.LENGTH_LONG).show();
        }
    }

    private View createScreen() {
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setBackgroundColor(BG);

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(22), dp(28), dp(22), dp(30));
        scroll.addView(content);
        page.addView(scroll, new LinearLayout.LayoutParams(-1, -1));

        content.addView(text("∞  CHEEKU INFINITY", 13, BLUE, true));

        TextView title = text("Your first-party universe.", 29, TEXT, true);
        LinearLayout.LayoutParams titleParams = params(-1, -2);
        titleParams.topMargin = dp(12);
        content.addView(title, titleParams);

        TextView subtitle = text(
                "Explore original project workspaces developed inside CHEEKU INFINITY.",
                14, MUTED, false);
        LinearLayout.LayoutParams subtitleParams = params(-1, -2);
        subtitleParams.topMargin = dp(8);
        content.addView(subtitle, subtitleParams);

        LinearLayout stats = new LinearLayout(this);
        stats.setOrientation(LinearLayout.HORIZONTAL);
        stats.setGravity(Gravity.CENTER_VERTICAL);
        stats.addView(text(projects.size() + " FIRST-PARTY WORKSPACES", 11, BLUE, true));
        stats.addView(text("   •   OFFLINE CATALOGUE", 11, MUTED, true));
        LinearLayout.LayoutParams statsParams = params(-1, -2);
        statsParams.topMargin = dp(18);
        content.addView(stats, statsParams);

        EditText search = new EditText(this);
        search.setSingleLine(true);
        search.setTextSize(15);
        search.setTextColor(TEXT);
        search.setHintTextColor(MUTED);
        search.setHint("Search workspaces, domains or IDs");
        search.setPadding(dp(16), 0, dp(16), 0);
        search.setBackground(rounded(PANEL_ALT, BORDER, 14));
        LinearLayout.LayoutParams searchParams = params(-1, dp(52));
        searchParams.topMargin = dp(24);
        content.addView(search, searchParams);

        HorizontalScrollView filterScroll = new HorizontalScrollView(this);
        filterScroll.setHorizontalScrollBarEnabled(false);
        LinearLayout filters = new LinearLayout(this);
        filters.setOrientation(LinearLayout.HORIZONTAL);
        filters.setPadding(0, dp(16), 0, dp(10));
        filters.addView(filterButton("All", "all"));
        filters.addView(filterButton("Skills", "skill"));
        filters.addView(filterButton("Tools", "tool"));
        filters.addView(filterButton("Apps", "application"));
        filterScroll.addView(filters);
        content.addView(filterScroll);

        resultCount = text("Showing " + projects.size() + " workspaces", 12, MUTED, true);
        LinearLayout.LayoutParams countParams = params(-1, -2);
        countParams.topMargin = dp(4);
        content.addView(resultCount, countParams);

        projectList = new LinearLayout(this);
        projectList.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams listParams = params(-1, -2);
        listParams.topMargin = dp(14);
        content.addView(projectList, listParams);

        TextView footer = text(
                "Built by Mr.Cheeku  •  Catalogue works offline\n" +
                "Workspace source is maintained inside the CHEEKU INFINITY repository.",
                11, MUTED, false);
        footer.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams footerParams = params(-1, -2);
        footerParams.topMargin = dp(28);
        content.addView(footer, footerParams);

        search.addTextChangedListener(new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int start, int count, int after) { }
            @Override public void onTextChanged(CharSequence s, int start, int before, int count) {
                searchQuery = s == null ? "" : s.toString().trim().toLowerCase(Locale.ROOT);
                renderProjects();
            }
            @Override public void afterTextChanged(Editable s) { }
        });
        return page;
    }

    private Button filterButton(String label, String filter) {
        Button button = new Button(this);
        button.setText(label);
        button.setAllCaps(false);
        button.setTextSize(13);
        button.setTextColor(activeFilter.equals(filter) ? BG : TEXT);
        button.setBackground(rounded(activeFilter.equals(filter) ? BLUE : PANEL, BORDER, 40));
        LinearLayout.LayoutParams buttonParams = params(-2, dp(40));
        buttonParams.rightMargin = dp(8);
        button.setLayoutParams(buttonParams);
        button.setOnClickListener(v -> {
            activeFilter = filter;
            ViewGroup parent = (ViewGroup) button.getParent();
            if (parent != null) {
                for (int i = 0; i < parent.getChildCount(); i++) {
                    View child = parent.getChildAt(i);
                    if (child instanceof Button) {
                        Button item = (Button) child;
                        boolean selected = item == button;
                        item.setTextColor(selected ? BG : TEXT);
                        item.setBackground(rounded(selected ? BLUE : PANEL, BORDER, 40));
                    }
                }
            }
            renderProjects();
        });
        return button;
    }

    private void renderProjects() {
        if (projectList == null || resultCount == null) return;
        projectList.removeAllViews();
        int shown = 0;
        for (JSONObject project : projects) {
            String kind = project.optString("kind", "");
            if (!"all".equals(activeFilter) && !activeFilter.equals(kind)) continue;

            String id = project.optString("id", "");
            String name = project.optString("name", "");
            String domain = project.optString("domain", "");
            String path = project.optString("path", "");
            String description = project.optString("description", "");
            String searchable = (id + " " + name + " " + domain + " " + path + " " +
                    description + " " + kind).toLowerCase(Locale.ROOT);
            if (!searchable.contains(searchQuery)) continue;

            projectList.addView(projectCard(project));
            shown++;
        }
        resultCount.setText("Showing " + shown + " of " + projects.size() + " workspaces");
        if (shown == 0) {
            TextView empty = text("No workspaces match that search. Try another term.",
                    14, MUTED, false);
            empty.setPadding(dp(4), dp(22), dp(4), dp(22));
            projectList.addView(empty);
        }
    }

    private View projectCard(JSONObject project) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(17), dp(16), dp(17), dp(16));
        card.setBackground(rounded(PANEL, BORDER, 18));
        card.setClickable(true);
        card.setFocusable(true);

        LinearLayout heading = new LinearLayout(this);
        heading.setOrientation(LinearLayout.HORIZONTAL);
        heading.setGravity(Gravity.CENTER_VERTICAL);

        TextView name = text(project.optString("name", "Untitled"), 17, TEXT, true);
        heading.addView(name, new LinearLayout.LayoutParams(0, -2, 1));

        String kind = project.optString("kind", "workspace");
        TextView type = text(kind.toUpperCase(Locale.ROOT), 9, BLUE, true);
        type.setPadding(dp(9), dp(5), dp(9), dp(5));
        type.setBackground(rounded(PANEL_ALT, BORDER, 30));
        heading.addView(type);
        card.addView(heading);

        TextView domain = text(project.optString("domain", ""), 12, BLUE, true);
        LinearLayout.LayoutParams domainParams = params(-1, -2);
        domainParams.topMargin = dp(9);
        card.addView(domain, domainParams);

        TextView description = text(project.optString("description", ""), 13, MUTED, false);
        LinearLayout.LayoutParams descriptionParams = params(-1, -2);
        descriptionParams.topMargin = dp(7);
        card.addView(description, descriptionParams);

        String metadata = project.optString("id", "") + "  •  " +
                project.optString("path", "") + "  •  " +
                project.optString("status", "workspace");
        TextView details = text(metadata, 10, MUTED, false);
        LinearLayout.LayoutParams metadataParams = params(-1, -2);
        metadataParams.topMargin = dp(11);
        card.addView(details, metadataParams);

        LinearLayout.LayoutParams cardParams = params(-1, -2);
        cardParams.bottomMargin = dp(12);
        card.setLayoutParams(cardParams);
        card.setOnClickListener(v -> showProjectDetails(project));
        return card;
    }

    private void showProjectDetails(JSONObject project) {
        String id = project.optString("id", "");
        String path = project.optString("path", "");
        String detailsText =
                project.optString("domain", "") + "\n\n" +
                project.optString("description", "") + "\n\n" +
                "Workspace ID: " + id + "\n" +
                "Repository path: " + path + "\n" +
                "Status: " + project.optString("status", "workspace") + "\n\n" +
                "Use the Python CLI from the repository root:\n" +
                "cheeku-infinity open " + id;

        TextView details = text(detailsText, 14, TEXT, false);
        details.setPadding(dp(22), dp(14), dp(22), dp(14));
        details.setBackgroundColor(BG);

        new AlertDialog.Builder(this)
                .setTitle(project.optString("name", "Workspace details"))
                .setView(details)
                .setItems(new String[]{"Open source on GitHub", "Copy workspace ID", "Copy local path"},
                        (dialog, which) -> {
                            if (which == 0) {
                                openWorkspaceSource(path);
                            } else if (which == 1) {
                                copyText("Workspace ID", id);
                            } else if (which == 2) {
                                copyText("Workspace path", path);
                            }
                        })
                .setNegativeButton("Close", null)
                .show();
    }

    private void openWorkspaceSource(String path) {
        if (path == null || !path.matches("projects/[A-Za-z0-9._/-]+")) {
            Toast.makeText(this, "Workspace path is invalid.", Toast.LENGTH_SHORT).show();
            return;
        }
        for (String segment : path.split("/")) {
            if (segment.equals(".") || segment.equals("..")) {
                Toast.makeText(this, "Workspace path is invalid.", Toast.LENGTH_SHORT).show();
                return;
            }
        }
        Uri sourceUri = Uri.parse("https://github.com/MrCheeku/cheeku-infinity/tree/main/" + path);
        Intent browserIntent = new Intent(Intent.ACTION_VIEW, sourceUri);
        try {
            startActivity(browserIntent);
        } catch (android.content.ActivityNotFoundException error) {
            Toast.makeText(this, "No browser is available to open the workspace.", Toast.LENGTH_LONG).show();
        }
    }

    private void copyText(String label, String value) {
        ClipboardManager clipboard =
                (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        if (clipboard != null) {
            clipboard.setPrimaryClip(ClipData.newPlainText(label, value));
            Toast.makeText(this, label + " copied.", Toast.LENGTH_SHORT).show();
        }
    }

    private TextView text(String value, int sp, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sp);
        view.setTextColor(color);
        view.setGravity(Gravity.CENTER_VERTICAL);
        if (bold) view.setTypeface(android.graphics.Typeface.DEFAULT, android.graphics.Typeface.BOLD);
        return view;
    }

    private android.graphics.drawable.GradientDrawable rounded(int fill, int stroke, int radiusDp) {
        android.graphics.drawable.GradientDrawable drawable =
                new android.graphics.drawable.GradientDrawable();
        drawable.setColor(fill);
        drawable.setCornerRadius(dp(radiusDp));
        drawable.setStroke(dp(1), stroke);
        return drawable;
    }

    private LinearLayout.LayoutParams params(int width, int height) {
        return new LinearLayout.LayoutParams(width, height);
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
