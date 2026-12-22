"""Render SP-11C Fig. 1: Study Area and Case Locations (zero crossing leader lines, clean hierarchy).

GIS layers: Natural Earth 1:10m (Public Domain CC0) + OpenStreetMap Nominatim centroids & waterways (ODbL).
Projection: Panel B in UTM Zone 51N (EPSG:32651) with WGS84 degree ticks; Panel A in WGS84.
Controlled fallback: Exact basin watershed boundary omitted where open authoritative vector is unavailable.
Outputs: outputs/sp11c/figures/fig1_study_area.{svg,pdf,png}
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from pyproj import Transformer
from shapely.geometry import Point

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
GIS_DIR = ROOT / "outputs" / "sp11c" / "figure_data" / "gis"
FDATA = ROOT / "outputs" / "sp11c" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11c" / "figures"


def load_sites() -> gpd.GeoDataFrame:
    with (FDATA / "fig1_case_locations.csv").open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    geoms = [Point(float(r["lon"]), float(r["lat"])) for r in rows]
    return gpd.GeoDataFrame(rows, geometry=geoms, crs="EPSG:4326")


def render_fig1() -> dict[str, str]:
    apply_journal_style()
    proj_crs = "EPSG:32651"

    prov_inset = gpd.read_file(GIS_DIR / "ne10m_china_provinces_inset.geojson")
    rivers_inset = gpd.read_file(GIS_DIR / "ne10m_rivers_inset.geojson")
    coast_inset = gpd.read_file(GIS_DIR / "ne10m_coast_inset.geojson")

    prov_main = gpd.read_file(GIS_DIR / "ne10m_taihu_provinces_main.geojson").to_crs(proj_crs)
    lakes_main = gpd.read_file(GIS_DIR / "ne10m_lakes_main.geojson").to_crs(proj_crs)
    rivers_main = gpd.read_file(GIS_DIR / "ne10m_rivers_main.geojson").to_crs(proj_crs)
    coast_main = gpd.read_file(GIS_DIR / "ne10m_coast_main.geojson").to_crs(proj_crs)
    osm_lakes = gpd.read_file(GIS_DIR / "osm_secondary_lakes.geojson").to_crs(proj_crs)
    osm_rivers = gpd.read_file(GIS_DIR / "osm_trunk_rivers.geojson").to_crs(proj_crs)

    sites_utm = load_sites().to_crs(proj_crs)

    fig = plt.figure(figsize=(DOUBLE_COL_W, 110.0 * MM_TO_IN), dpi=450)
    gs = fig.add_gridspec(1, 2, width_ratios=[0.92, 2.08], wspace=0.16)

    # --- Panel A: Yangtze River Delta Context ---
    ax_in = fig.add_subplot(gs[0, 0])
    ax_in.set_facecolor("#EBF3F7")
    prov_inset.plot(ax=ax_in, facecolor="#F5F4EF", edgecolor="#94A3B8", linewidth=0.45, zorder=1)
    yrd_sub = prov_inset[prov_inset["name"].isin({"Jiangsu", "Zhejiang", "Shanghai", "Anhui"})]
    if len(yrd_sub) > 0:
        yrd_sub.plot(ax=ax_in, facecolor="#E7ECE9", edgecolor="#64748B", linewidth=0.55, zorder=2)
    rivers_inset.plot(ax=ax_in, color=PALETTE["water_edge"], linewidth=0.50, alpha=0.85, zorder=3)
    coast_inset.plot(ax=ax_in, color="#64748B", linewidth=0.45, zorder=3)

    main_lon_min, main_lon_max = 119.45, 122.05
    main_lat_min, main_lat_max = 30.48, 32.08
    ax_in.add_patch(mpatches.Rectangle(
        (main_lon_min, main_lat_min),
        main_lon_max - main_lon_min,
        main_lat_max - main_lat_min,
        facecolor="none", edgecolor=PALETTE["terracotta"], linewidth=1.15, zorder=5,
    ))

    for txt, xy in [
        ("Jiangsu", (118.2, 33.45)),
        ("Anhui", (116.7, 31.85)),
        ("Zhejiang", (120.0, 29.0)),
        ("East China\nSea", (122.75, 28.35)),
    ]:
        ax_in.text(xy[0], xy[1], txt, fontsize=6.0, color="#64748B", ha="center", va="center",
                   style="italic" if "Sea" in txt else "normal")
    ax_in.annotate(
        "SH", xy=(121.55, 31.22), xytext=(122.8, 31.35),
        fontsize=5.9, color="#64748B", ha="center", va="center",
        arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.45, shrinkA=1, shrinkB=1),
    )
    ax_in.text(120.75, 32.25, "Panel B\n(Taihu region)", fontsize=6.2, fontweight="bold",
               color=PALETTE["terracotta"], ha="center", va="bottom", linespacing=1.1)

    ax_in.set_xlim(114.2, 124.2)
    ax_in.set_ylim(27.0, 35.3)
    ax_in.set_xticks([115, 118, 121, 124])
    ax_in.set_xticklabels(["115°E", "118°E", "121°E", "124°E"], fontsize=6.4)
    ax_in.set_yticks([28, 30, 32, 34])
    ax_in.set_yticklabels(["28°N", "30°N", "32°N", "34°N"], fontsize=6.4)
    ax_in.set_xlabel("")
    ax_in.set_ylabel("")
    ax_in.set_title("Yangtze River Delta context", fontsize=8.0, fontweight="bold", pad=5)
    add_panel_label(ax_in, "A", x=-0.16, y=1.03)

    # --- Panel B: Taihu Region Hydrography & Purposive Study Locations (UTM 51N) ---
    ax = fig.add_subplot(gs[0, 1])
    ax.set_facecolor("#EBF3F7")

    tr = Transformer.from_crs("EPSG:4326", proj_crs, always_xy=True)
    xmin, ymin = tr.transform(main_lon_min, main_lat_min)
    xmax, ymax = tr.transform(main_lon_max, main_lat_max)

    prov_main.plot(ax=ax, facecolor="#F6F5F0", edgecolor="#8B99A6", linewidth=0.72, linestyle="--", zorder=1)
    coast_main.plot(ax=ax, color="#64748B", linewidth=0.55, zorder=2)
    lakes_main.plot(ax=ax, facecolor=PALETTE["water_fill"], edgecolor=PALETTE["water_edge"], linewidth=0.65, zorder=3)
    osm_lakes.plot(ax=ax, facecolor=PALETTE["water_fill"], edgecolor=PALETTE["water_edge"], linewidth=0.55, zorder=3)
    rivers_main.plot(ax=ax, color=PALETTE["water_edge"], linewidth=1.0, zorder=4)
    osm_rivers.plot(ax=ax, color=PALETTE["water_edge"], linewidth=0.80, alpha=0.90, zorder=4)

    # Tier-3 geographic watermarks (subdued hierarchy below study sites)
    water_labels = [
        ("Lake Taihu", 120.16, 31.22, 7.6, "bold", "#2D5B78"),
        ("Yangtze Estuary", 121.38, 31.86, 6.4, "italic", "#5D86A1"),
        ("Hangzhou Bay", 121.42, 30.60, 6.4, "italic", "#5D86A1"),
        ("JIANGSU", 119.72, 31.84, 6.4, "normal", "#94A3B8"),
        ("ZHEJIANG", 120.10, 30.82, 6.4, "normal", "#94A3B8"),
        ("SHANGHAI", 121.74, 30.86, 6.2, "normal", "#94A3B8"),
    ]
    for lbl, lon, lat, fs, st, col in water_labels:
        px, py = tr.transform(lon, lat)
        ax.text(px, py, lbl, fontsize=fs,
                fontweight="bold" if st == "bold" else "normal",
                style="italic" if st == "italic" else "normal",
                color=col, ha="center", va="center", zorder=5)

    for lbl, lon, lat in [("Yangcheng L.", 120.75, 31.43), ("Dianshan L.", 120.96, 31.11)]:
        px, py = tr.transform(lon, lat)
        ax.text(px, py, lbl, fontsize=5.3, color="#5D86A1", style="italic", ha="center", va="center", zorder=5)

    # Clear symbol hierarchy with subtle white halos preventing occlusion in Suzhou cluster
    style_map = {
        "contemporary_mechanism": dict(marker="s", s=26, facecolor=PALETTE["olive"], edgecolor=PALETTE["white"], linewidth=0.85, zorder=7),
        "contemporary_municipal": dict(marker="^", s=36, facecolor=PALETTE["teal"], edgecolor=PALETTE["white"], linewidth=0.85, zorder=7),
        "historical_counterexample": dict(marker="D", s=34, facecolor=PALETTE["white"], edgecolor=PALETTE["terracotta"], linewidth=1.45, zorder=9),
        "historical_core": dict(marker="o", s=46, facecolor=PALETTE["white"], edgecolor=PALETTE["navy"], linewidth=1.6, zorder=10),
    }
    for cat in ("contemporary_mechanism", "contemporary_municipal", "historical_counterexample", "historical_core"):
        sub = sites_utm[sites_utm["category"] == cat]
        if len(sub) > 0:
            ax.scatter(sub.geometry.x, sub.geometry.y, **style_map[cat])
            if cat == "historical_core":
                ax.scatter(sub.geometry.x, sub.geometry.y, marker="o", s=6, color=PALETTE["navy"], zorder=11)

    # Strictly radial non-crossing leader rays around the central Suzhou-Qingpu cluster
    offsets = {
        "S_LT":  (-10000, +13000, "right",  "bottom"), # NW
        "S_SX":  ( -5000, +34000, "center", "bottom"), # N (clear corridor between Wuxi & Zhoushi!)
        "S_ZS":  (+26000, +18000, "left",   "bottom"), # NE
        "S_JP":  (+28000, +10000, "left",   "bottom"), # ENE
        "S_SH":  ( +2000, -23000, "center", "top"),    # S of Shanghai
        "S_ST":  ( +2000, -33000, "center", "top"),    # S of Sangtian
        "S_XZ":  (+22000,  -4000, "left",   "center"), # E of Xiuzhou
        "S_YX":  (-28000, -10000, "right",  "center"), # W over south Taihu
        "S_SIP": (-28000, +15000, "right",  "bottom"), # WNW over north Taihu shore
    }
    for _, row in sites_utm.iterrows():
        sid = row["site_id"]
        dx, dy, ha, va = offsets[sid]
        x0, y0 = row.geometry.x, row.geometry.y
        is_hist = row["category"] in ("historical_core", "historical_counterexample")
        col = PALETTE["navy"] if row["category"] == "historical_core" else (
            PALETTE["terracotta"] if row["category"] == "historical_counterexample" else "#334155"
        )
        ax.annotate(
            row["label_short"],
            xy=(x0, y0),
            xytext=(x0 + dx, y0 + dy),
            fontsize=6.15 if is_hist else 5.85,
            fontweight="bold" if is_hist else "normal",
            color=col,
            ha=ha,
            va=va,
            linespacing=1.12,
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.55, shrinkA=1.8, shrinkB=3.5),
            bbox=dict(boxstyle="square,pad=0.14", fc=(1, 1, 1, 0.88), ec="none"),
            zorder=12,
        )

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)

    lon_ticks = [119.5, 120.0, 120.5, 121.0, 121.5, 122.0]
    lat_ticks = [30.5, 31.0, 31.5, 32.0]
    ax.set_xticks([tr.transform(lo, main_lat_min)[0] for lo in lon_ticks])
    ax.set_xticklabels([f"{lo:.1f}°E" for lo in lon_ticks], fontsize=6.5)
    ax.set_yticks([tr.transform(main_lon_min, la)[1] for la in lat_ticks])
    ax.set_yticklabels([f"{la:.1f}°N" for la in lat_ticks], fontsize=6.5)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.grid(True, linestyle=":", linewidth=0.4, color="#94A3B8", alpha=0.55)

    # Metric scale bar (50 km)
    sb_x = xmin + 14000
    sb_y = ymin + 11000
    ax.plot([sb_x, sb_x + 50000], [sb_y, sb_y], color=PALETTE["ink"], lw=1.8, zorder=13)
    for ox, lbl in [(0, "0"), (25000, "25"), (50000, "50 km")]:
        ax.plot([sb_x + ox, sb_x + ox], [sb_y, sb_y + 3200], color=PALETTE["ink"], lw=0.9, zorder=13)
        ax.text(sb_x + ox, sb_y + 4800, lbl, fontsize=6.1, ha="center", va="bottom", color=PALETTE["ink"], zorder=13)

    # North Arrow
    na_x = xmax - 14000
    na_y = ymax - 23000
    ax.annotate("", xy=(na_x, na_y + 15000), xytext=(na_x, na_y),
                arrowprops=dict(arrowstyle="-|>", color=PALETTE["ink"], lw=1.1, mutation_scale=9), zorder=13)
    ax.text(na_x, na_y + 16500, "N", fontsize=7.1, fontweight="bold", ha="center", va="bottom", color=PALETTE["ink"], zorder=13)

    ax.set_title("Taihu region hydrography and purposive study locations (UTM 51N)", fontsize=8.0, fontweight="bold", pad=5)
    add_panel_label(ax, "B", x=-0.09, y=1.03)

    handles = [
        plt.Line2D([], [], marker="o", linestyle="none", markersize=5.8, mfc=PALETTE["white"], mec=PALETTE["navy"], mew=1.5,
                   label="Historical core case (approx. town centroid; polder polygons not depicted)"),
        plt.Line2D([], [], marker="D", linestyle="none", markersize=5.0, mfc=PALETTE["white"], mec=PALETTE["terracotta"], mew=1.4,
                   label="Historical counterexample (Sangtian / Xietang)"),
        plt.Line2D([], [], marker="s", linestyle="none", markersize=5.0, mfc=PALETTE["olive"], mec=PALETTE["white"], mew=0.6,
                   label="Contemporary mechanism case (town/district)"),
        plt.Line2D([], [], marker="^", linestyle="none", markersize=5.4, mfc=PALETTE["teal"], mec=PALETTE["white"], mew=0.6,
                   label="Municipal planning/guideline jurisdiction (Shanghai)"),
        plt.Line2D([], [], linestyle="--", color="#8B99A6", lw=0.85,
                   label="Provincial boundary (orientation only; not hydraulic catchment boundary)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, fontsize=6.3, frameon=False,
               bbox_to_anchor=(0.5, -0.06), columnspacing=1.3, handletextpad=0.5)
    fig.text(
        0.5, -0.092,
        "GIS sources: Natural Earth 1:10m (Public Domain CC0); OpenStreetMap Nominatim centroids & waterways (ODbL). Exact basin watershed boundary omitted where open vector is unavailable.",
        ha="center", va="top", fontsize=5.85, color=PALETTE["slate"],
    )
    plt.subplots_adjust(left=0.055, right=0.985, top=0.91, bottom=0.16)
    return save_pub_figure(fig, FIG_OUT, "fig1_study_area")


if __name__ == "__main__":
    print(render_fig1())
