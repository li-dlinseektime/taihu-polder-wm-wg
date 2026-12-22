"""Render Fig. 1: Study Area and Case Locations (GeoPandas + Natural Earth 10m CC0 + OSM ODbL).

Outputs: outputs/sp11b/figures/fig1_study_area.{svg,pdf,png}
Projection: Main map in UTM Zone 51N (EPSG:32651) with WGS84 degree ticks; Inset in WGS84.
Explicitly avoids fabricating polder polygon boundaries or exact facility coordinates,
and clearly states that administrative borders are not hydraulic control boundaries.
"""

from __future__ import annotations

import csv
from pathlib import Path

import geopandas as gpd
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from pyproj import Transformer
from shapely.geometry import Point, box

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pub_style import DOUBLE_COL_W, MM_TO_IN, PALETTE, add_panel_label, apply_journal_style, save_pub_figure

ROOT = Path(__file__).resolve().parents[2]
GIS_DIR = ROOT / "outputs" / "sp11b" / "figure_data" / "gis"
FDATA = ROOT / "outputs" / "sp11b" / "figure_data"
FIG_OUT = ROOT / "outputs" / "sp11b" / "figures"


def load_sites() -> gpd.GeoDataFrame:
    with (FDATA / "fig1_case_locations.csv").open("r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    geoms = [Point(float(r["lon"]), float(r["lat"])) for r in rows]
    return gpd.GeoDataFrame(rows, geometry=geoms, crs="EPSG:4326")


def render_fig1() -> dict[str, str]:
    apply_journal_style()
    proj_crs = "EPSG:32651"  # UTM Zone 51N (meters) for accurate scale bar across 119E-122E

    prov_inset = gpd.read_file(GIS_DIR / "ne10m_china_provinces_inset.geojson")
    rivers_inset = gpd.read_file(GIS_DIR / "ne10m_rivers_inset.geojson")
    coast_inset = gpd.read_file(GIS_DIR / "ne10m_coast_inset.geojson")

    prov_main = gpd.read_file(GIS_DIR / "ne10m_taihu_provinces_main.geojson").to_crs(proj_crs)
    lakes_main = gpd.read_file(GIS_DIR / "ne10m_lakes_main.geojson").to_crs(proj_crs)
    rivers_main = gpd.read_file(GIS_DIR / "ne10m_rivers_main.geojson").to_crs(proj_crs)
    coast_main = gpd.read_file(GIS_DIR / "ne10m_coast_main.geojson").to_crs(proj_crs)

    osm_lakes_p = GIS_DIR / "osm_secondary_lakes.geojson"
    osm_rivers_p = GIS_DIR / "osm_trunk_rivers.geojson"
    osm_lakes = gpd.read_file(osm_lakes_p).to_crs(proj_crs) if osm_lakes_p.exists() else None
    osm_rivers = gpd.read_file(osm_rivers_p).to_crs(proj_crs) if osm_rivers_p.exists() else None

    sites_wgs = load_sites()
    sites_utm = sites_wgs.to_crs(proj_crs)

    fig = plt.figure(figsize=(DOUBLE_COL_W, 108.0 * MM_TO_IN), dpi=450)
    gs = fig.add_gridspec(1, 2, width_ratios=[0.95, 2.05], wspace=0.16)

    # --- Panel A: Eastern China / YRD Macro Context (WGS84) ---
    ax_in = fig.add_subplot(gs[0, 0])
    ax_in.set_facecolor("#E8F1F5")
    prov_inset.plot(ax=ax_in, facecolor="#F4F3EE", edgecolor="#94A3B8", linewidth=0.45, zorder=1)
    yrd_names = {"Jiangsu", "Zhejiang", "Shanghai", "Anhui"}
    yrd_sub = prov_inset[prov_inset["name"].isin(yrd_names)]
    if len(yrd_sub) > 0:
        yrd_sub.plot(ax=ax_in, facecolor="#E6ECE9", edgecolor="#64748B", linewidth=0.55, zorder=2)
    rivers_inset.plot(ax=ax_in, color=PALETTE["water_edge"], linewidth=0.55, alpha=0.85, zorder=3)
    coast_inset.plot(ax=ax_in, color="#64748B", linewidth=0.45, zorder=3)

    # Panel B study window bbox
    main_lon_min, main_lon_max = 119.45, 122.05
    main_lat_min, main_lat_max = 30.48, 32.08
    rect = mpatches.Rectangle(
        (main_lon_min, main_lat_min),
        main_lon_max - main_lon_min,
        main_lat_max - main_lat_min,
        facecolor="none", edgecolor=PALETTE["terracotta"], linewidth=1.15, zorder=5,
    )
    ax_in.add_patch(rect)

    # Clean province labels on inset (no coastline or callout collisions)
    for txt, xy in [
        ("Jiangsu", (118.25, 33.45)),
        ("Anhui", (116.7, 31.85)),
        ("Zhejiang", (120.0, 29.0)),
        ("East China\nSea", (122.75, 28.4)),
    ]:
        ax_in.text(xy[0], xy[1], txt, fontsize=6.1, color="#475569", ha="center", va="center",
                   style="italic" if "Sea" in txt else "normal")
    ax_in.annotate(
        "SH", xy=(121.55, 31.22), xytext=(122.75, 31.35),
        fontsize=6.0, color="#475569", ha="center", va="center",
        arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.45, shrinkA=1, shrinkB=1),
    )

    ax_in.text(120.75, 32.25, "Panel B\n(Taihu region)", fontsize=6.2, fontweight="bold",
               color=PALETTE["terracotta"], ha="center", va="bottom", linespacing=1.1)
    ax_in.set_xlim(114.2, 124.2)
    ax_in.set_ylim(27.0, 35.3)
    ax_in.set_xticks([115, 118, 121, 124])
    ax_in.set_xticklabels(["115°E", "118°E", "121°E", "124°E"], fontsize=6.5)
    ax_in.set_yticks([28, 30, 32, 34])
    ax_in.set_yticklabels(["28°N", "30°N", "32°N", "34°N"], fontsize=6.5)
    ax_in.set_xlabel("")
    ax_in.set_ylabel("")
    ax_in.set_title("Yangtze River Delta context", fontsize=8.0, fontweight="bold", pad=5)
    add_panel_label(ax_in, "A", x=-0.16, y=1.03)

    # --- Panel B: Taihu Region Hydrological & Case Locator Map (UTM 51N) ---
    ax = fig.add_subplot(gs[0, 1])
    ax.set_facecolor("#E8F1F5")

    tr = Transformer.from_crs("EPSG:4326", proj_crs, always_xy=True)
    xmin, ymin = tr.transform(main_lon_min, main_lat_min)
    xmax, ymax = tr.transform(main_lon_max, main_lat_max)

    prov_main.plot(ax=ax, facecolor="#F5F5F0", edgecolor="#7B8A97", linewidth=0.75, linestyle="--", zorder=1)
    coast_main.plot(ax=ax, color="#64748B", linewidth=0.55, zorder=2)
    lakes_main.plot(ax=ax, facecolor=PALETTE["water_fill"], edgecolor=PALETTE["water_edge"], linewidth=0.65, zorder=3)
    if osm_lakes is not None and len(osm_lakes) > 0:
        osm_lakes.plot(ax=ax, facecolor=PALETTE["water_fill"], edgecolor=PALETTE["water_edge"], linewidth=0.55, zorder=3)
    rivers_main.plot(ax=ax, color=PALETTE["water_edge"], linewidth=1.05, zorder=4)
    if osm_rivers is not None and len(osm_rivers) > 0:
        osm_rivers.plot(ax=ax, color=PALETTE["water_edge"], linewidth=0.85, alpha=0.92, zorder=4)

    # Water body & province reference labels (clear of markers, callouts & scale bar)
    water_labels = [
        ("Lake Taihu", 120.17, 31.22, 7.6, "bold", PALETTE["navy"]),
        ("Yangtze Estuary", 121.30, 31.84, 6.6, "italic", PALETTE["water_edge"]),
        ("Hangzhou Bay", 121.40, 30.61, 6.6, "italic", PALETTE["water_edge"]),
        ("JIANGSU", 119.72, 31.83, 6.6, "normal", "#64748B"),
        ("ZHEJIANG", 120.12, 30.82, 6.6, "normal", "#64748B"),
        ("SHANGHAI", 121.74, 30.86, 6.4, "normal", "#64748B"),
    ]
    for lbl, lon, lat, fs, st, col in water_labels:
        px, py = tr.transform(lon, lat)
        ax.text(px, py, lbl, fontsize=fs,
                fontweight="bold" if st == "bold" else "normal",
                style="italic" if st == "italic" else "normal",
                color=col, ha="center", va="center", zorder=5)

    if osm_lakes is not None and len(osm_lakes) > 0:
        for lbl, lon, lat in [("Yangcheng L.", 120.75, 31.43), ("Dianshan L.", 120.96, 31.12)]:
            px, py = tr.transform(lon, lat)
            ax.text(px, py, lbl, fontsize=5.6, color=PALETTE["water_edge"], style="italic", ha="center", va="center", zorder=5)

    # Plot study sites with explicit visual encoding of precision tier
    style_map = {
        "historical_core": dict(marker="o", s=44, facecolor=PALETTE["white"], edgecolor=PALETTE["navy"], linewidth=1.6, zorder=8),
        "historical_counterexample": dict(marker="D", s=34, facecolor=PALETTE["white"], edgecolor=PALETTE["terracotta"], linewidth=1.5, zorder=8),
        "contemporary_mechanism": dict(marker="s", s=30, facecolor=PALETTE["olive"], edgecolor=PALETTE["white"], linewidth=0.7, zorder=7),
        "contemporary_municipal": dict(marker="^", s=36, facecolor=PALETTE["teal"], edgecolor=PALETTE["white"], linewidth=0.7, zorder=7),
    }
    for cat, st in style_map.items():
        sub = sites_utm[sites_utm["category"] == cat]
        if len(sub) > 0:
            ax.scatter(sub.geometry.x, sub.geometry.y, **st)
            if cat == "historical_core":
                ax.scatter(sub.geometry.x, sub.geometry.y, marker="o", s=6, color=PALETTE["navy"], zorder=9)

    # Carefully placed non-overlapping site annotations (offset in meters UTM 51N)
    offsets = {
        "S_JP": (32000, 14000, "left", "bottom"),
        "S_SX": (34000, -6000, "left", "top"),
        "S_ZS": (24000, 23000, "left", "bottom"),
        "S_ST": (-2000, -32000, "center", "top"),
        "S_YX": (-30000, -10000, "right", "center"),
        "S_LT": (-10000, 15000, "right", "bottom"),
        "S_SIP": (-26000, 16000, "right", "bottom"),
        "S_XZ": (22000, -6000, "left", "center"),
        "S_SH": (-4000, -24000, "center", "top"),
    }
    for _, row in sites_utm.iterrows():
        sid = row["site_id"]
        dx, dy, ha, va = offsets[sid]
        x0, y0 = row.geometry.x, row.geometry.y
        col = PALETTE["navy"] if row["category"] == "historical_core" else (
            PALETTE["terracotta"] if row["category"] == "historical_counterexample" else "#1E293B"
        )
        weight = "bold" if row["category"] in ("historical_core", "historical_counterexample") else "normal"
        ax.annotate(
            row["label_short"],
            xy=(x0, y0),
            xytext=(x0 + dx, y0 + dy),
            fontsize=6.1,
            fontweight=weight,
            color=col,
            ha=ha,
            va=va,
            linespacing=1.12,
            arrowprops=dict(arrowstyle="-", color="#64748B", lw=0.55, shrinkA=1.5, shrinkB=3.0),
            bbox=dict(boxstyle="square,pad=0.14", fc=(1, 1, 1, 0.85), ec="none"),
            zorder=10,
        )

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)

    # Clean WGS84 degree ticks along projected axes
    lon_ticks = [119.5, 120.0, 120.5, 121.0, 121.5, 122.0]
    lat_ticks = [30.5, 31.0, 31.5, 32.0]
    xt_pos = [tr.transform(lo, main_lat_min)[0] for lo in lon_ticks]
    yt_pos = [tr.transform(main_lon_min, la)[1] for la in lat_ticks]
    ax.set_xticks(xt_pos)
    ax.set_xticklabels([f"{lo:.1f}°E" for lo in lon_ticks], fontsize=6.6)
    ax.set_yticks(yt_pos)
    ax.set_yticklabels([f"{la:.1f}°N" for la in lat_ticks], fontsize=6.6)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.grid(True, linestyle=":", linewidth=0.4, color="#94A3B8", alpha=0.55)

    # Metric scale bar (50 km in UTM meters)
    sb_x = xmin + 14000
    sb_y = ymin + 11000
    ax.plot([sb_x, sb_x + 50000], [sb_y, sb_y], color=PALETTE["ink"], lw=1.8, zorder=11)
    for ox, lbl in [(0, "0"), (25000, "25"), (50000, "50 km")]:
        ax.plot([sb_x + ox, sb_x + ox], [sb_y, sb_y + 3200], color=PALETTE["ink"], lw=0.9, zorder=11)
        ax.text(sb_x + ox, sb_y + 4800, lbl, fontsize=6.2, ha="center", va="bottom", color=PALETTE["ink"], zorder=11)

    # Minimalist North Arrow
    na_x = xmax - 15000
    na_y = ymax - 23000
    ax.annotate("", xy=(na_x, na_y + 15000), xytext=(na_x, na_y),
                arrowprops=dict(arrowstyle="-|>", color=PALETTE["ink"], lw=1.1, mutation_scale=9), zorder=11)
    ax.text(na_x, na_y + 16500, "N", fontsize=7.2, fontweight="bold", ha="center", va="bottom", color=PALETTE["ink"], zorder=11)

    ax.set_title("Taihu region hydrography and purposive study locations (UTM 51N)", fontsize=8.0, fontweight="bold", pad=5)
    add_panel_label(ax, "B", x=-0.09, y=1.03)

    # Clean bottom legend strip across figure
    handles = [
        plt.Line2D([], [], marker="o", linestyle="none", markersize=5.8, mfc=PALETTE["white"], mec=PALETTE["navy"], mew=1.5,
                   label="Historical core case (approx. town centroid; polder polygons not depicted)"),
        plt.Line2D([], [], marker="D", linestyle="none", markersize=5.0, mfc=PALETTE["white"], mec=PALETTE["terracotta"], mew=1.4,
                   label="Historical counterexample (Sangtian / Xietang)"),
        plt.Line2D([], [], marker="s", linestyle="none", markersize=5.0, mfc=PALETTE["olive"], mec=PALETTE["white"], mew=0.6,
                   label="Contemporary mechanism case (town/district)"),
        plt.Line2D([], [], marker="^", linestyle="none", markersize=5.4, mfc=PALETTE["teal"], mec=PALETTE["white"], mew=0.6,
                   label="Municipal planning/guideline jurisdiction (Shanghai)"),
        plt.Line2D([], [], linestyle="--", color="#7B8A97", lw=0.85,
                   label="Provincial boundary (orientation only; not hydraulic catchment boundary)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, fontsize=6.35, frameon=False,
               bbox_to_anchor=(0.5, -0.065), columnspacing=1.3, handletextpad=0.5)

    fig.text(
        0.5, -0.095,
        "GIS sources: Natural Earth 1:10m (Public Domain CC0); OpenStreetMap Nominatim centroids & waterways (ODbL). Exact basin watershed boundary omitted where open vector is unavailable.",
        ha="center", va="top", fontsize=5.9, color=PALETTE["slate"],
    )
    plt.subplots_adjust(left=0.06, right=0.985, top=0.91, bottom=0.16)
    return save_pub_figure(fig, FIG_OUT, "fig1_study_area")


if __name__ == "__main__":
    print(render_fig1())
