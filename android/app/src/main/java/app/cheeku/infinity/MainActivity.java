package app.cheeku.infinity;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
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
        try (InputStream input = getAssets().open("catalog.json");
             BufferedReader reader = new BufferedReader(
                     new InputStreamReader(input, StandardCharsets.UTF_8))) {
            StringBuilder json = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) json.append(line);
            JSONArray items = new JSONObject(json.toString()).getJSONArray("projects");
            for (int i = 0; i < items.length(); i++) projects.add(items.getJSONObject(i));
        } catch (Exception error) {
            Toast.makeText(this, "Could not load the offline project catalogue.", Toast.LENGTH_LONG).show();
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

        TextView brand = text("∞  CHEEKU INFINITY", 13, BLUE, true);
        content.addView(brand);

        TextView title = text("Your open-source universe.", 29, TEXT, true);
        LinearLayout.LayoutParams titleParams = params(-1, -2);
        titleParams.topMargin = dp(12);
        content.addView(title, titleParams);

        TextView subtitle = text(
                "Explore the curated collection of tools, skills and applications — wherever you are.",
                14, MUTED, false);
        LinearLayout.LayoutParams subtitleParams = params(-1, -2);
        subtitleParams.topMargin = dp(8);
        content.addView(subtitle, subtitleParams);

        LinearLayout stats = new LinearLayout(this);
        stats.setOrientation(LinearLayout.HORIZONTAL);
        stats.setGravity(Gravity.CENTER_VERTICAL);
        TextView stat = text("16 PROJECTS", 11, BLUE, true);
        TextView offline = text("OFFLINE CATALOGUE", 11, MUTED, true);
        stats.addView(stat);
        TextView spacer = text("   •   ", 11, MUTED, false);
        stats.addView(spacer);
        stats.addView(offline);
        LinearLayout.LayoutParams statsParams = params(-1, -2);
        statsParams.topMargin = dp(18);
        content.addView(stats, statsParams);

        EditText search = new EditText(this);
        search.setSingleLine(true);
        search.setTextSize(15);
        search.setTextColor(TEXT);
        search.setHintTextColor(MUTED);
        search.setHint("Search projects, domains or tools");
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

        resultCount = text("Showing 16 projects", 12, MUTED, true);
        LinearLayout.LayoutParams countParams = params(-1, -2);
        countParams.topMargin = dp(4);
        content.addView(resultCount, countParams);

        projectList = new LinearLayout(this);
        projectList.setOrientation(LinearLayout.VERTICAL);
        LinearLayout.LayoutParams listParams = params(-1, -2);
        listParams.topMargin = dp(14);
        content.addView(projectList, listParams);

        TextView footer = text(
                "Built by Mr.Cheeku  •  Catalogue works offline\nProject code remains with its original maintainers.",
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
        button.setTextAllCaps(false);
        button.setTextSize(13);
        button.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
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

            String name = project.optString("name", "");
            String domain = project.optString("domain", "");
            String repository = project.optString("repository", "");
            String description = project.optString("description", "");
            String searchable = (name + " " + domain + " " + repository + " " + description + " " + kind)
                    .toLowerCase(Locale.ROOT);
            if (!searchable.contains(searchQuery)) continue;

            projectList.addView(projectCard(project));
            shown++;
        }
        resultCount.setText("Showing " + shown + " of " + projects.size() + " projects");
        if (shown == 0) {
            TextView empty = text("No projects match that search. Try another term.", 14, MUTED, false);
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

        String kind = project.optString("kind", "project");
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

        TextView repository = text(project.optString("repository", ""), 11, MUTED, false);
        LinearLayout.LayoutParams repoParams = params(-1, -2);
        repoParams.topMargin = dp(11);
        card.addView(repository, repoParams);

        LinearLayout.LayoutParams cardParams = params(-1, -2);
        cardParams.bottomMargin = dp(12);
        card.setLayoutParams(cardParams);
        card.setOnClickListener(v -> showProjectDetails(project));
        return card;
    }

    private void showProjectDetails(JSONObject project) {
        LinearLayout details = new LinearLayout(this);
        details.setOrientation(LinearLayout.VERTICAL);
        details.setPadding(dp(22), dp(14), dp(22), dp(8));
        details.setBackgroundColor(BG);

        TextView domain = text(project.optString("domain", ""), 12, BLUE, true);
        details.addView(domain);

        TextView description = text(project.optString("description", ""), 15, TEXT, false);
        LinearLayout.LayoutParams descParams = params(-1, -2);
        descParams.topMargin = dp(12);
        details.addView(description, descParams);

        TextView repository = text("Repository\n" + project.optString("repository", ""), 13, MUTED, true);
        LinearLayout.LayoutParams repoParams = params(-1, -2);
        repoParams.topMargin = dp(18);
        details.addView(repository, repoParams);

        TextView branch = text("Default branch: " + project.optString("branch", "main"), 12, MUTED, false);
        LinearLayout.LayoutParams branchParams = params(-1, -2);
        branchParams.topMargin = dp(12);
        details.addView(branch, branchParams);

        TextView setupTitle = text("Getting started", 14, BLUE, true);
        LinearLayout.LayoutParams setupTitleParams = params(-1, -2);
        setupTitleParams.topMargin = dp(18);
        details.addView(setupTitle, setupTitleParams);

        TextView setup = text(project.optString("setup", "Read the upstream README for instructions."), 13, TEXT, false);
        LinearLayout.LayoutParams setupParams = params(-1, -2);
        setupParams.topMargin = dp(7);
        details.addView(setup, setupParams);

        new AlertDialog.Builder(this)
                .setTitle(project.optString("name", "Project details"))
                .setView(details)
                .setPositiveButton("Open GitHub", (dialog, which) -> openRepository(project.optString("url", "")))
                .setNeutralButton("Copy URL", (dialog, which) -> copyRepository(project.optString("url", "")))
                .setNegativeButton("Close", null)
                .show();
    }

    private void openRepository(String url) {
        try {
            Intent intent = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
            startActivity(intent);
        } catch (Exception error) {
            Toast.makeText(this, "No browser is available to open this link.", Toast.LENGTH_SHORT).show();
        }
    }

    private void copyRepository(String url) {
        ClipboardManager clipboard = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        if (clipboard != null) {
            clipboard.setPrimaryClip(ClipData.newPlainText("Repository URL", url));
            Toast.makeText(this, "Repository URL copied.", Toast.LENGTH_SHORT).show();
        }
    }

    private TextView text(String value, int sp, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sp);
        view.setTextColor(color);
        view.setGravity(Gravity.CENTER_VERTICAL);
        if (bold) view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return view;
    }

    private GradientDrawable rounded(int fill, int stroke, int radiusDp) {
        GradientDrawable drawable = new GradientDrawable();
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
