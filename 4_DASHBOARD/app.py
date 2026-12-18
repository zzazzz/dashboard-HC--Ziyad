"""Dashboard HC Adira: Produktivitas Karyawan (PA) dan Adira vs Peers.

Jalankan:  streamlit run app.py
Data      : folder ../3_DATA_OLAHAN (Data_Olahan_HC.xlsx dan PA_Bersih.csv.gz)
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

BASE = Path(__file__).resolve().parent.parent / "3_DATA_OLAHAN"

# ------------------------------------------------------------------ palet
ORANGE, BROWN, GOLD = "#ED7D31", "#7B3F12", "#FFC000"
INK, MUTED, LINE, CARD, BG = "#2B1B12", "#8A7B72", "#EADFD6", "#FFFFFF", "#FBF7F3"
GREEN, RED, NEUTRAL = "#3E8E5A", "#C0392B", "#CFC4BB"
PEERCOL = {"ADIRA": ORANGE, "FIF": "#4C78A8", "BCA FINANCE": "#59A14F", "BFI": "#B07AA1", "BAF": "#9C755F",
           "MUF": "#76B7B2", "MTF": "#D4A72C", "SOF": "#8C8C8C"}
SEQ_BR = [[0, "#FCEBDD"], [0.5, ORANGE], [1, BROWN]]
PA_COL = {1: "#B83232", 2: "#E08E7B", 3: "#E8DED6", 4: "#F6BE93", 5: ORANGE, 6: BROWN}
BULAN = {"2026-01": "Jan", "2026-02": "Feb", "2026-03": "Mar", "2026-04": "Apr", "2026-05": "Mei",
         "2026-06": "Jun", "2026-07": "Jul", "2026-08": "Agu", "2026-09": "Sep"}
ORDER_BM = ["<1 th", "1-3 th", "3-5 th", "5-10 th", "10-15 th", "15-20 th", "20+ th"]
ORDER_BU = ["<25", "25-29", "30-34", "35-39", "40-44", "45-49", "50+"]
DIMN = {"wilayah": "Wilayah", "direktorat": "Direktorat", "fungsi": "Fungsi", "level": "Level", "kontrak": "Status kontrak",
        "jk": "Jenis kelamin", "edu": "Pendidikan", "band_usia": "Kelompok usia", "band_masa": "Masa kerja"}
METR = {"laba_bersih": "Laba bersih (Rp miliar)", "pendapatan": "Pendapatan (Rp miliar)", "total_aset": "Total aset (Rp miliar)",
        "pembiayaan_baru": "Pembiayaan baru (Rp miliar)", "piutang": "Piutang (Rp miliar)", "karyawan": "Karyawan (orang)",
        "biaya_sdm": "Biaya SDM (Rp miliar)", "npl_persen": "NPL (%)"}

pio.templates["adira"] = go.layout.Template(layout=dict(
    font=dict(family="Inter, 'Segoe UI', sans-serif", size=12.5, color=INK),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    colorway=[ORANGE, BROWN, GOLD, "#4C78A8", "#59A14F", "#B07AA1", "#76B7B2", "#8C8C8C"],
    xaxis=dict(gridcolor="#F1E9E2", zerolinecolor=LINE, linecolor=LINE, tickfont=dict(color=MUTED), title_font=dict(color=MUTED, size=12)),
    yaxis=dict(gridcolor="#F1E9E2", zerolinecolor=LINE, linecolor="rgba(0,0,0,0)", tickfont=dict(color=MUTED), title_font=dict(color=MUTED, size=12)),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title=None, font=dict(size=12)),
    margin=dict(l=10, r=10, t=30, b=30),
    hoverlabel=dict(bgcolor="white", bordercolor=LINE, font=dict(family="Inter, sans-serif", color=INK)),
))
pio.templates.default = "adira"

st.set_page_config(page_title="HC Analytics Adira", page_icon=None, layout="wide", initial_sidebar_state="expanded")
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input {{font-family:'Inter','Segoe UI',sans-serif;}}
.stApp {{background:{BG};}}
.block-container {{padding-top:1.1rem; padding-bottom:3rem; max-width:1440px;}}
header[data-testid="stHeader"] {{background:transparent;}}
[data-testid="stSidebar"] {{background:#F3EAE2; border-right:1px solid {LINE};}}
[data-testid="stSidebar"] .block-container {{padding-top:1rem;}}
h1,h2,h3,h4 {{font-family:'Plus Jakarta Sans','Inter',sans-serif; color:{BROWN}; letter-spacing:-0.01em;}}
h3 {{font-size:1.05rem !important; margin-bottom:.2rem;}}
.hero {{background:linear-gradient(120deg,#5E2E0C 0%,#7B3F12 45%,#C8601E 100%); border-radius:22px; padding:26px 32px; color:#fff; position:relative; overflow:hidden; margin-bottom:16px;}}
.hero:after {{content:""; position:absolute; right:-60px; top:-80px; width:300px; height:300px; border-radius:50%; background:radial-gradient(circle,rgba(255,192,0,.35),rgba(255,192,0,0) 70%);}}
.hero .eyebrow {{font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:#FFD9B8; font-weight:600;}}
.hero h1 {{color:#fff; font-size:1.95rem; font-weight:800; margin:.25rem 0 .35rem 0; line-height:1.15;}}
.hero p {{color:#FBE3D0; font-size:.93rem; margin:0 0 .8rem 0; max-width:780px;}}
.chip {{display:inline-block; padding:3px 11px; margin:0 6px 4px 0; border-radius:99px; font-size:.74rem; font-weight:600; background:rgba(255,255,255,.16); color:#fff; border:1px solid rgba(255,255,255,.25);}}
.kpi {{background:{CARD}; border:1px solid {LINE}; border-radius:16px; padding:15px 17px 12px 17px; height:100%; position:relative; box-shadow:0 1px 2px rgba(60,30,10,.04);}}
.kpi .l {{font-size:.72rem; letter-spacing:.06em; text-transform:uppercase; color:{MUTED}; font-weight:600;}}
.kpi .v {{font-family:'Plus Jakarta Sans',sans-serif; font-size:1.75rem; font-weight:800; color:{INK}; line-height:1.15; margin-top:4px; font-variant-numeric:tabular-nums;}}
.kpi .v small {{font-size:.9rem; font-weight:600; color:{MUTED}; margin-left:3px;}}
.kpi .s {{font-size:.78rem; color:{MUTED}; margin-top:3px; min-height:20px;}}
.kpi svg {{display:block; width:100%; height:30px; margin-top:8px;}}
.tag {{display:inline-block; font-size:.72rem; font-weight:700; border-radius:6px; padding:1px 7px; margin-right:5px;}}
.tag.up {{background:#E4F3EA; color:{GREEN};}} .tag.down {{background:#FBE5E2; color:{RED};}} .tag.flat {{background:#EFE9E4; color:{MUTED};}}
.insight {{background:{CARD}; border:1px solid {LINE}; border-radius:16px; padding:14px 16px; height:100%;}}
.insight .t {{font-size:.72rem; letter-spacing:.07em; text-transform:uppercase; font-weight:700; margin-bottom:5px;}}
.insight .b {{font-size:.9rem; color:{INK}; line-height:1.45;}}
.insight.hi {{border-left:5px solid {GREEN};}} .insight.lo {{border-left:5px solid {RED};}} .insight.nt {{border-left:5px solid {ORANGE};}}
.insight.hi .t {{color:{GREEN};}} .insight.lo .t {{color:{RED};}} .insight.nt .t {{color:{ORANGE};}}
.sec {{display:flex; align-items:baseline; gap:10px; margin:18px 0 4px 0;}}
.sec .n {{font-family:'Plus Jakarta Sans'; font-weight:800; font-size:1.12rem; color:{BROWN};}}
.sec .d {{font-size:.84rem; color:{MUTED};}}
/* Navigation tabs: full width and evenly distributed */
div[data-baseweb="tab-list"], div[role="tablist"] {{
    display: flex !important;
    width: 100% !important;
    max-width: 100% !important;
    gap: 6px;
    background: #F3EAE2;
    padding: 5px;
    border-radius: 14px;
    flex-wrap: nowrap !important;
    box-sizing: border-box;
    border-bottom: none !important;
    box-shadow: none !important;
}}
button[data-baseweb="tab"], button[role="tab"] {{
    flex: 1 1 0 !important;
    min-width: 0 !important;
    text-align: center !important;
    justify-content: center !important;
    white-space: nowrap !important;
    border-radius: 10px;
    padding: 10px 8px;
    height: auto;
    font-weight: 600;
    color: {MUTED};
    background: transparent;
}}
button[data-baseweb="tab"][aria-selected="true"], button[role="tab"][aria-selected="true"] {{
    background: #fff;
    color: {BROWN};
    box-shadow: 0 1px 3px rgba(60,30,10,.12);
}}
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"], .react-aria-SelectionIndicator {{
    display: none !important;
}}
[data-testid="stTab"] {{
    flex: 1 1 0 !important;
    min-width: 0 !important;
    text-align: center !important;
    border-radius: 10px;
    padding: 10px 8px;
    height: auto;
    background: transparent;
    color: {MUTED};
}}
[data-testid="stTab"] p {{font-weight: 600; color: inherit; margin: 0;}}
[data-testid="stTab"][aria-selected="true"] {{
    background: #fff;
    color: {BROWN};
    box-shadow: 0 1px 3px rgba(60,30,10,.12);
}}
[data-testid="stVerticalBlockBorderWrapper"] {{border-radius:16px;}}
div[data-testid="stPlotlyChart"] {{background:{CARD}; border:1px solid {LINE}; border-radius:16px; padding:0; box-sizing:border-box;}}
.stAppDeployButton, [data-testid="stToolbar"] {{display:none !important;}}
.kpi {{min-height:148px;}}
.stDataFrame {{border:1px solid {LINE}; border-radius:12px; overflow:hidden;}}
.foot {{color:{MUTED}; font-size:.78rem; margin-top:22px; border-top:1px solid {LINE}; padding-top:10px;}}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ util
def fmt(v, d=0):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "n/a"
    return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def spark(vals, color=ORANGE, w=200, h=30):
    v = [x for x in vals if x is not None and not np.isnan(x)]
    if len(v) < 2:
        return ""
    lo, hi = min(v), max(v)
    rng = (hi - lo) or 1
    pts = [(i / (len(v) - 1) * (w - 6) + 3, h - 4 - (x - lo) / rng * (h - 8)) for i, x in enumerate(v)]
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none"><polyline points="{d}" fill="none" stroke="{color}" stroke-width="2.2" vector-effect="non-scaling-stroke" '
            f'stroke-linecap="round" stroke-linejoin="round"/><circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.2" fill="{color}"/></svg>')


def tag(txt, kind):
    return f'<span class="tag {kind}">{txt}</span>'


def kpi(label, value, unit="", sub="", t=None, sp=None, color=ORANGE):
    u = f"<small>{unit}</small>" if unit else ""
    return (f'<div class="kpi"><div class="l">{label}</div><div class="v">{value}{u}</div>'
            f'<div class="s">{t or ""}{sub}</div>{spark(sp, color) if sp else ""}</div>')


def delta_tag(v, d=1, suffix="%", good_up=True):
    if v is None or np.isnan(v):
        return ""
    kind = "flat" if abs(v) < 0.05 else ("up" if (v > 0) == good_up else "down")
    arrow = "▲" if v > 0 else ("▼" if v < 0 else "■")
    return tag(f"{arrow} {fmt(abs(v), d)}{suffix}", kind)


def insight(title, body, kind="nt"):
    return f'<div class="insight {kind}"><div class="t">{title}</div><div class="b">{body}</div></div>'


def section(n, d=""):
    st.markdown(f'<div class="sec"><span class="n">{n}</span><span class="d">{d}</span></div>', unsafe_allow_html=True)


def show(fig, h=360, **kw):
    fig.update_layout(height=h, **kw)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


@st.cache_data(show_spinner="Memuat data PA...")
def load_pa():
    d = pd.read_csv(BASE / "PA_Bersih.csv.gz")
    for c in ["wilayah", "direktorat", "fungsi", "kontrak", "jk", "level", "edu", "band_usia", "band_masa", "bulan", "job"]:
        d[c] = d[c].astype("category")
    d["bln"] = d["bulan"].astype(str).map(BULAN)
    return d


@st.cache_data
def load_xlsx():
    return pd.read_excel(BASE / "Data_Olahan_HC.xlsx", sheet_name=None)


try:
    PA = load_pa()
    X = load_xlsx()
except FileNotFoundError as e:
    st.error(f"File data tidak ditemukan: {e}. Pastikan folder 3_DATA_OLAHAN berisi Data_Olahan_HC.xlsx dan PA_Bersih.csv.gz "
             "(jalankan notebook di 2_NOTEBOOK terlebih dahulu bila belum ada).")
    st.stop()

PE, P26, KOR, OLS, CAT = X["Peers"], X["Peers_2026"], X["Peers_Korelasi"], X["OLS"], X["Catatan"]
PE["roa_persen"] = PE["laba_bersih"] / PE["total_aset"] * 100
ELIG = PA[PA["eligible"]]
NAMES = sorted(PE["perusahaan"].unique())
YEARS = [2021, 2022, 2023, 2024, 2025]

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown(f"<div style='font-family:Plus Jakarta Sans;font-weight:800;font-size:1.25rem;color:{BROWN}'>HC Analytics</div>"
                f"<div style='color:{MUTED};font-size:.8rem;margin-bottom:10px'>Filter berlaku untuk data internal (PA)</div>", unsafe_allow_html=True)
    with st.expander("Bulan"):
        f_bulan = st.multiselect("Bulan", list(BULAN.values()), default=list(BULAN.values()), label_visibility="collapsed")
    f_fungsi = st.multiselect("Fungsi", sorted(ELIG["fungsi"].unique()), default=sorted(ELIG["fungsi"].unique()))
    f_level = st.multiselect("Level", sorted(ELIG["level"].dropna().unique()), default=sorted(ELIG["level"].dropna().unique()))
    kont_all = ELIG["kontrak"].value_counts()
    kont_opts = list(kont_all[kont_all > 1000].index)
    f_kontrak = st.multiselect("Status kontrak", kont_opts, default=kont_opts)
    with st.expander("Wilayah"):
        f_wil = st.multiselect("Wilayah", sorted(ELIG["wilayah"].unique()), default=sorted(ELIG["wilayah"].unique()), label_visibility="collapsed")
    f_jk = st.multiselect("Jenis kelamin", ["M", "F"], default=["M", "F"])

F = ELIG[ELIG["bln"].isin(f_bulan) & ELIG["fungsi"].isin(f_fungsi) & ELIG["level"].isin(f_level) & ELIG["kontrak"].isin(f_kontrak)
         & ELIG["wilayah"].isin(f_wil) & ELIG["jk"].isin(f_jk)]
F = F.assign(bln=F["bln"].astype(str))
n_all = len(ELIG)
with st.sidebar:
    st.progress(min(len(F) / n_all, 1.0), text=f"{fmt(len(F))} dari {fmt(n_all)} karyawan-bulan")
    st.caption("Tab peers memakai data publik perusahaan dan tidak terpengaruh filter ini.")

# ------------------------------------------------------------------ hero
st.markdown(f"""<div class="hero"><div class="eyebrow">Adira Finance · Business Analytic · Use case HC</div>
<h1>Produktivitas karyawan Adira dan pembanding industri</h1>
<p>Penilaian kinerja (PA, skala 1-6) Januari-September 2026 dan data publik tujuh perusahaan pembiayaan pembanding, 2021-2026.</p>
<span class="chip">{fmt(len(PA))} baris PA</span><span class="chip">9 bulan</span><span class="chip">8 perusahaan</span><span class="chip">2021-2026</span></div>""",
            unsafe_allow_html=True)

tabs = st.tabs(["Ringkasan", "Tren dan segmen", "Profil karyawan", "Adira vs peers", "Karyawan dan bisnis", "Data dan catatan"])
ma = PE[PE.perusahaan == "ADIRA"].set_index("tahun")
bulan_order = [b for b in BULAN.values() if b in set(F["bln"])]


def rank_of(df, col, name="ADIRA", asc=False):
    d = df.dropna(subset=[col]).sort_values(col, ascending=asc).reset_index(drop=True)
    if name not in set(d["perusahaan"]):
        return None, len(d)
    return int(d.index[d["perusahaan"] == name][0]) + 1, len(d)


# ================================================================== RINGKASAN
with tabs[0]:
    section("Posisi Adira", "Data publik perusahaan; angka 2025 berbasis pasca penggabungan dengan Mandala")
    c = st.columns(5)
    pb, pb0 = ma.loc[2025, "pembiayaan_baru"], ma.loc[2024, "pembiayaan_baru"]
    lb = ma.loc[2025, "laba_bersih"]
    lb_restated = 1810.8
    c[0].markdown(kpi("Pembiayaan baru 2025", "Rp" + fmt(pb / 1000, 1), " T", t=delta_tag((pb / pb0 - 1) * 100, 0), sub="vs 2024",
                      sp=ma["pembiayaan_baru"].tolist()), unsafe_allow_html=True)
    c[1].markdown(kpi("Laba bersih 2025", "Rp" + fmt(lb / 1000, 2), " T", t=delta_tag((lb / lb_restated - 1) * 100, 1),
                      sub="vs 2024 (ulang)", sp=ma["laba_bersih"].tolist(), color=BROWN), unsafe_allow_html=True)
    c[2].markdown(kpi("Piutang kelola 2025", "Rp" + fmt(ma.loc[2025, "piutang"] / 1000, 1), " T", sub="tumbuh stabil sejak 2021",
                      sp=ma["piutang"].tolist()), unsafe_allow_html=True)
    c[3].markdown(kpi("Karyawan 2024", fmt(ma.loc[2024, "karyawan"]), "", sub="tetap + kontrak", sp=[x for x in ma["karyawan"].tolist()], color=BROWN),
                  unsafe_allow_html=True)
    c[4].markdown(kpi("Gross NPL 2025", fmt(ma.loc[2025, "npl_persen"], 1), "%", sub="rasio kredit bermasalah", sp=ma["npl_persen"].tolist()),
                  unsafe_allow_html=True)

    section("Produktivitas internal (PA)", f"Pada filter terpilih · {fmt(len(F))} karyawan-bulan")
    if F.empty:
        st.warning("Tidak ada data pada kombinasi filter ini.")
    else:
        mt = F.groupby("bln")["pa"].mean().reindex(bulan_order)
        p56 = F.groupby("bln")["pa"].apply(lambda s: (s >= 5).mean() * 100).reindex(bulan_order)
        p12 = F.groupby("bln")["pa"].apply(lambda s: (s <= 2).mean() * 100).reindex(bulan_order)
        cnt = F.groupby("bln").size().reindex(bulan_order)
        d_pa = (mt.iloc[-1] - mt.iloc[0]) if len(mt) > 1 else np.nan
        c = st.columns(5)
        c[0].markdown(kpi("Rata-rata PA", fmt(F["pa"].mean(), 2), "/ 6", t=delta_tag(d_pa, 2, "", True) if len(mt) > 1 else "",
                          sub="awal-akhir", sp=mt.tolist()), unsafe_allow_html=True)
        c[1].markdown(kpi("PA 5-6 (tinggi)", fmt((F["pa"] >= 5).mean() * 100, 1), "%", sub="porsi karyawan", sp=p56.tolist(), color=GREEN),
                      unsafe_allow_html=True)
        c[2].markdown(kpi("PA 1-2 (rendah)", fmt((F["pa"] <= 2).mean() * 100, 1), "%", sub="porsi karyawan", sp=p12.tolist(), color=RED),
                      unsafe_allow_html=True)
        c[3].markdown(kpi("Karyawan-bulan", fmt(len(F)), "", sub="eligible PA", sp=cnt.tolist(), color=BROWN), unsafe_allow_html=True)
        c[4].markdown(kpi("Karyawan tetap", fmt((F["kontrak"] == "Permanent").mean() * 100, 1), "%", sub="sisanya outsource dan kontrak"),
                      unsafe_allow_html=True)

        # sorotan otomatis
        section("Sorotan", "Dihitung otomatis dari filter yang aktif")
        ins = []
        gk = F.groupby("kontrak", observed=True)["pa"].agg(["mean", "size"])
        gk = gk[gk["size"] >= 500]
        if "Permanent" in gk.index and len(gk) > 1:
            lo = gk.drop("Permanent")["mean"].idxmin()
            ins.append(insight("Kesenjangan status kontrak", f"Karyawan <b>{lo}</b> rata-rata <b>{fmt(gk.loc['Permanent','mean']-gk.loc[lo,'mean'],2)}</b> poin di bawah karyawan tetap "
                               f"({fmt(gk.loc[lo,'mean'],2)} vs {fmt(gk.loc['Permanent','mean'],2)}).", "lo"))
        gw = F.groupby("wilayah", observed=True)["pa"].agg(["mean", "size"])
        gw = gw[gw["size"] >= 300].sort_values("mean")
        if len(gw) > 1:
            ins.append(insight("Rentang antar wilayah", f"Tertinggi <b>{gw.index[-1]}</b> ({fmt(gw['mean'].iloc[-1],2)}), terendah <b>{gw.index[0]}</b> ({fmt(gw['mean'].iloc[0],2)}): "
                               f"selisih <b>{fmt(gw['mean'].iloc[-1]-gw['mean'].iloc[0],2)}</b> poin.", "nt"))
        gm = F.groupby("band_masa", observed=True)["pa"].agg(["mean", "size"])
        gm = gm[gm["size"] >= 300]
        if len(gm) > 1:
            b = gm["mean"].idxmin(); t = gm["mean"].idxmax()
            ins.append(insight("Masa kerja", f"PA terendah pada masa kerja <b>{b}</b> ({fmt(gm.loc[b,'mean'],2)}), tertinggi pada <b>{t}</b> ({fmt(gm.loc[t,'mean'],2)}).", "nt"))
        rp, npp = rank_of(PE[PE.tahun == 2025], "pembiayaan_baru")
        rl, nl = rank_of(PE[PE.tahun == 2024].assign(x=lambda d: d.laba_bersih / d.karyawan), "x")
        if rp and rl:
            ins.append(insight("Adira vs peers", f"Peringkat <b>{rp} dari {npp}</b> dalam pembiayaan baru 2025, tetapi <b>{rl} dari {nl}</b> dalam laba per karyawan 2024.", "hi" if rl <= 3 else "lo"))
        cols = st.columns(len(ins))
        for cc, i in zip(cols, ins):
            cc.markdown(i, unsafe_allow_html=True)

        l, r = st.columns([3, 2])
        with l:
            section("Rata-rata PA per bulan", "garis oranye = rata-rata, area = rentang antar wilayah")
            gwm = F.groupby(["wilayah", "bln"], observed=True)["pa"].agg(["mean", "size"]).reset_index()
            gwm = gwm[gwm["size"] >= 30]
            lo = gwm.groupby("bln")["mean"].min().reindex(bulan_order); hi = gwm.groupby("bln")["mean"].max().reindex(bulan_order)
            fig = go.Figure()
            fig.add_scatter(x=bulan_order, y=hi, mode="lines", line=dict(width=0), hoverinfo="skip", showlegend=False)
            fig.add_scatter(x=bulan_order, y=lo, mode="lines", line=dict(width=0), fill="tonexty", fillcolor="rgba(237,125,49,.16)", name="Rentang wilayah", hoverinfo="skip")
            fig.add_scatter(x=bulan_order, y=mt, mode="lines+markers+text", line=dict(color=ORANGE, width=3.5), marker=dict(size=9, color="#fff", line=dict(color=ORANGE, width=3)),
                            text=[fmt(v, 2) for v in mt], textposition="top center", textfont=dict(color=BROWN, size=11), name="Rata-rata PA")
            fig.update_yaxes(range=[max(1, np.nanmin(lo) - .25), np.nanmax(hi) + .3], title="PA")
            show(fig, 340)
        with r:
            section("Komposisi nilai PA", "porsi per nilai, tiap bulan")
            ct = pd.crosstab(F["bln"], F["pa"], normalize="index").reindex(bulan_order) * 100
            fig = go.Figure()
            for k in sorted(ct.columns):
                fig.add_bar(x=ct.index, y=ct[k], name=f"PA {k}", marker_color=PA_COL.get(k, NEUTRAL), hovertemplate="%{y:.1f}%")
            fig.update_layout(barmode="stack", legend=dict(orientation="h", y=1.08, x=0, traceorder="normal"))
            fig.update_yaxes(title="% karyawan", range=[0, 100])
            show(fig, 340)

# ================================================================== TREN DAN SEGMEN
with tabs[1]:
    if F.empty:
        st.warning("Tidak ada data pada kombinasi filter ini.")
    else:
        l, r = st.columns(2)
        with l:
            section("Tren bulanan", "pecah menurut dimensi")
            dim = st.selectbox("Pecah menurut", ["Total"] + [k for k in DIMN if k not in ("edu", "band_usia", "band_masa", "direktorat")],
                               format_func=lambda x: "Total" if x == "Total" else DIMN[x], key="t_dim", label_visibility="collapsed")
            if dim == "Total":
                t = F.groupby("bln")["pa"].mean().reindex(bulan_order).reset_index()
                t.columns = ["bln", "mean"]
                fig = go.Figure(go.Scatter(x=t["bln"], y=t["mean"], mode="lines+markers", line=dict(color=ORANGE, width=3.5), fill="tozeroy", fillcolor="rgba(237,125,49,.10)",
                                           marker=dict(size=8, color="#fff", line=dict(color=ORANGE, width=3))))
            else:
                t = F.groupby([dim, "bln"], observed=True)["pa"].agg(["mean", "size"]).reset_index()
                t = t[t["size"] >= 30]
                t[dim] = t[dim].astype(str)
                fig = px.line(t, x="bln", y="mean", color=dim, markers=True, category_orders={"bln": bulan_order}, color_discrete_sequence=[ORANGE, BROWN, GOLD, "#4C78A8", "#59A14F", "#B07AA1", "#76B7B2", "#8C8C8C", "#D4A72C", "#C0392B"])
                fig.update_traces(line_width=2.8)
            fig.update_yaxes(range=[max(1, t["mean"].min() - .25), t["mean"].max() + .25], title="Rata-rata PA")
            show(fig, 390)
        with r:
            section("Selisih terhadap rata-rata keseluruhan", "titik di kanan = di atas rata-rata")
            c1, c2 = st.columns(2)
            seg = c1.selectbox("Dimensi", list(DIMN), format_func=DIMN.get, key="s_dim", label_visibility="collapsed")
            met = c2.selectbox("Metrik", ["Rata-rata PA", "% PA 5-6", "% PA 1-2"], key="s_met", label_visibility="collapsed")
            g = F.groupby(seg, observed=True)["pa"].agg(n="size", rata2="mean", p56=lambda s: (s >= 5).mean() * 100, p12=lambda s: (s <= 2).mean() * 100).reset_index()
            g = g[g["n"] >= 100]
            col = {"Rata-rata PA": "rata2", "% PA 5-6": "p56", "% PA 1-2": "p12"}[met]
            ref = {"rata2": F["pa"].mean(), "p56": (F["pa"] >= 5).mean() * 100, "p12": (F["pa"] <= 2).mean() * 100}[col]
            g["delta"] = g[col] - ref
            g[seg] = g[seg].astype(str)
            if seg == "band_masa": g[seg] = pd.Categorical(g[seg], ORDER_BM, ordered=True)
            if seg == "band_usia": g[seg] = pd.Categorical(g[seg], ORDER_BU, ordered=True)
            g = g.sort_values(seg if seg in ("band_usia", "band_masa") else "delta")
            good_up = col != "p12"
            colors = [GREEN if (d > 0) == good_up else RED for d in g["delta"]]
            fig = go.Figure()
            fig.add_bar(y=g[seg].astype(str), x=g["delta"], orientation="h", width=0.12, marker_color=colors, hoverinfo="skip", showlegend=False)
            fig.add_scatter(y=g[seg].astype(str), x=g["delta"], mode="markers+text", marker=dict(size=15, color=colors, line=dict(color="#fff", width=2)),
                            text=[f"{d:+.2f}".replace(".", ",") if col == "rata2" else f"{d:+.1f}".replace(".", ",") for d in g["delta"]],
                            textposition=["middle right" if d >= 0 else "middle left" for d in g["delta"]], textfont=dict(size=11.5, color=INK),
                            customdata=np.stack([g["n"], g[col]], axis=1), hovertemplate="%{y}<br>nilai %{customdata[1]:.2f}<br>n=%{customdata[0]:,.0f}<extra></extra>", showlegend=False)
            fig.add_vline(x=0, line_color=INK, line_width=1)
            pad = max(abs(g["delta"]).max() * 0.35, 0.05)
            fig.update_xaxes(range=[g["delta"].min() - pad, g["delta"].max() + pad], zeroline=False, title=f"Selisih {met} terhadap rata-rata ({fmt(ref, 2)})")
            fig.update_yaxes(autorange="reversed" if seg in ("band_usia", "band_masa") else True)
            show(fig, 390)

        l, r = st.columns(2)
        with l:
            section("Peta panas wilayah x bulan")
            h = F.pivot_table(index="wilayah", columns="bln", values="pa", aggfunc="mean", observed=True)
            h = h[[b for b in bulan_order if b in h.columns]].sort_values(h.columns[-1] if len(h.columns) else None, ascending=False)
            fig = px.imshow(h, text_auto=".2f", color_continuous_scale=SEQ_BR, aspect="auto", zmin=3.0, zmax=4.3)
            fig.update_xaxes(side="top", title=None); fig.update_yaxes(title=None)
            fig.update_coloraxes(colorbar=dict(title="PA", thickness=10, len=.8))
            show(fig, 430)
        with r:
            section("Peta panas fungsi x level")
            h = F.pivot_table(index="fungsi", columns="level", values="pa", aggfunc="mean", observed=True)
            fig = px.imshow(h, text_auto=".2f", color_continuous_scale=SEQ_BR, aspect="auto", zmin=2.8, zmax=4.3)
            fig.update_xaxes(side="top", title=None); fig.update_yaxes(title=None)
            fig.update_coloraxes(showscale=False)
            show(fig, 150)
            section("Distribusi nilai PA", "seluruh periode terpilih")
            dist = F["pa"].value_counts(normalize=True).sort_index() * 100
            fig = go.Figure(go.Bar(x=[f"PA {int(k)}" for k in dist.index], y=dist.values, marker_color=[PA_COL.get(int(k), NEUTRAL) for k in dist.index],
                                   text=[f"{v:.1f}%".replace(".", ",") for v in dist.values], textposition="outside"))
            fig.update_yaxes(title=None, range=[0, dist.max() * 1.22]); fig.update_layout(showlegend=False)
            show(fig, 240)
        with st.expander("Tabel segmen dan unduhan"):
            tb = F.groupby(seg, observed=True)["pa"].agg(Karyawan_bulan="size", Rata2_PA="mean", Pct_PA_5_6=lambda s: (s >= 5).mean() * 100,
                                                          Pct_PA_1_2=lambda s: (s <= 2).mean() * 100).round(2).reset_index()
            st.dataframe(tb, width="stretch", hide_index=True)
            st.download_button("Unduh tabel segmen (CSV)", tb.to_csv(index=False).encode(), "segmen_pa.csv", "text/csv")

# ================================================================== PROFIL
with tabs[2]:
    if F.empty:
        st.warning("Tidak ada data pada kombinasi filter ini.")
    else:
        l, r = st.columns(2)
        with l:
            section("PA menurut masa kerja", "batang = rata-rata PA, garis = % PA 1-2")
            g = F.groupby("band_masa", observed=True)["pa"].agg(["mean", "size", lambda s: (s <= 2).mean() * 100]).reset_index()
            g.columns = ["band", "PA", "n", "p12"]
            g["band"] = pd.Categorical(g["band"], ORDER_BM, ordered=True); g = g.sort_values("band")
            fig = go.Figure()
            fig.add_bar(x=g["band"].astype(str), y=g["PA"], marker_color=ORANGE, name="Rata-rata PA", text=g["PA"].round(2), textposition="outside", cliponaxis=False)
            fig.add_scatter(x=g["band"].astype(str), y=g["p12"], mode="lines+markers", name="% PA 1-2", yaxis="y2", line=dict(color=BROWN, width=3), marker=dict(size=8))
            fig.update_layout(yaxis=dict(range=[2.8, 4.3], title="Rata-rata PA"), yaxis2=dict(overlaying="y", side="right", title="% PA 1-2", range=[0, 40], tickvals=[0, 10, 20, 30, 40], showgrid=False))
            show(fig, 360)
        with r:
            section("PA menurut kelompok usia")
            g = F.groupby("band_usia", observed=True)["pa"].agg(["mean", "size"]).reset_index()
            g["band_usia"] = pd.Categorical(g["band_usia"], ORDER_BU, ordered=True); g = g.sort_values("band_usia")
            fig = go.Figure(go.Bar(x=g["band_usia"].astype(str), y=g["mean"], marker_color=BROWN, text=g["mean"].round(2), textposition="outside", cliponaxis=False,
                                   customdata=g["size"], hovertemplate="%{x}<br>PA %{y:.2f}<br>n=%{customdata:,.0f}<extra></extra>"))
            fig.update_yaxes(range=[2.8, 4.3], title="Rata-rata PA")
            show(fig, 360)

        section("Peta struktur karyawan", "luas = jumlah karyawan-bulan, warna = rata-rata PA (gelap = tinggi)")
        tm = F.groupby(["fungsi", "level", "kontrak"], observed=True)["pa"].agg(n="size", m="mean").reset_index()
        tm = tm[tm["n"] > 0]
        for cc in ["fungsi", "level", "kontrak"]: tm[cc] = tm[cc].astype(str)
        fig = px.treemap(tm, path=[px.Constant("Semua karyawan"), "fungsi", "level", "kontrak"], values="n", color="m", color_continuous_scale=SEQ_BR, range_color=[3.0, 4.2])
        fig.update_traces(texttemplate="<b>%{label}</b><br>%{value:,.0f}", textfont=dict(size=13), marker=dict(cornerradius=6), hovertemplate="%{label}<br>n=%{value:,.0f}<br>PA %{color:.2f}<extra></extra>")
        fig.update_coloraxes(colorbar=dict(title="PA", thickness=10)); fig.update_layout(margin=dict(l=4, r=4, t=4, b=4))
        show(fig, 420)

        l, r = st.columns([2, 3])
        with l:
            section("Pekerjaan terbanyak", "warna = rata-rata PA")
            jb = F.groupby("job", observed=True)["pa"].agg(n="size", rata2="mean").sort_values("n", ascending=False).head(10).reset_index().sort_values("n")
            jb["job"] = jb["job"].astype(str).str.slice(0, 34)
            fig = px.bar(jb, x="n", y="job", orientation="h", color="rata2", color_continuous_scale=SEQ_BR, range_color=[3.0, 4.2], hover_data={"rata2": ":.2f"})
            fig.update_coloraxes(colorbar=dict(title="PA", thickness=10)); fig.update_xaxes(title="Karyawan-bulan"); fig.update_yaxes(title=None)
            show(fig, 380)
        with r:
            section("Faktor yang berkaitan dengan PA", "regresi OLS; hijau = menaikkan, merah = menurunkan, abu = tidak signifikan")
            o = OLS.copy()
            o["variabel"] = (o["variabel"].str.replace(r'C\(kontrak, Treatment\("Permanent"\)\)\[T\.', "Kontrak: ", regex=True)
                             .str.replace(r"C\((\w+)\)\[T\.", r"\1: ", regex=True).str.replace("]", "", regex=False)
                             .str.replace("masa_kerja", "Masa kerja (per tahun)").str.replace("usia", "Usia (per tahun)"))
            o = o[o["variabel"] != "Intercept"].sort_values("koefisien")
            cl = [NEUTRAL if p > 0.05 else (GREEN if k > 0 else RED) for k, p in zip(o["koefisien"], o["p_value"])]
            fig = go.Figure(go.Bar(y=o["variabel"], x=o["koefisien"], orientation="h", marker_color=cl, text=[f"{k:+.2f}".replace(".", ",") for k in o["koefisien"]], textposition="outside", cliponaxis=False))
            fig.add_vline(x=0, line_color=INK, line_width=1)
            fig.update_xaxes(title="Selisih PA terhadap referensi (karyawan tetap, COLLECTION, ASM)", range=[min(-0.8, o["koefisien"].min() - .2), o["koefisien"].max() + .25])
            show(fig, 380)
        st.caption("R-kuadrat model sekitar 3,5%: sebagian besar variasi PA dijelaskan faktor yang tidak ada di data. Status kontrak tetap berpengaruh setelah masa kerja, usia, fungsi, dan level dikendalikan.")

# ================================================================== PEERS
with tabs[3]:
    c1, c2, c3 = st.columns([2, 4, 2])
    m = c1.selectbox("Metrik", list(METR), format_func=METR.get, key="pm")
    pil = c2.multiselect("Perusahaan", NAMES, default=NAMES, key="pp")
    mode = c3.radio("Tampilan", ["Nilai", "Indeks 2021=100"], horizontal=True, key="pmode")
    if "ADIRA" not in pil: pil = ["ADIRA"] + pil
    l, r = st.columns([3, 2])
    with l:
        section("Tren 2021-2025", "tahun tanpa titik = data belum ditemukan")
        d = PE[PE["perusahaan"].isin(pil)].copy()
        y = m
        if mode.startswith("Indeks"):
            base = d.dropna(subset=[m]).sort_values("tahun").groupby("perusahaan")[m].transform("first")
            d["idx"] = d[m] / base.reindex(d.index) * 100
            d.loc[d[m].isna(), "idx"] = np.nan
            d.loc[(base.reindex(d.index) <= 0), "idx"] = np.nan
            y = "idx"
        fig = go.Figure()
        for nme in [n for n in NAMES if n in pil]:
            g = d[d.perusahaan == nme].dropna(subset=[y])
            if g.empty: continue
            ad = nme == "ADIRA"
            fig.add_scatter(x=g["tahun"], y=g[y], mode="lines+markers", name=nme, line=dict(color=PEERCOL[nme], width=5 if ad else 2.2),
                            marker=dict(size=11 if ad else 6), opacity=1 if ad else .85, connectgaps=True)
            last = g.iloc[-1]
            fig.add_annotation(x=last["tahun"], y=last[y], text=f"<b>{nme}</b>", showarrow=False, xanchor="left", xshift=8, font=dict(size=11, color=PEERCOL[nme]))
        fig.update_layout(showlegend=False, margin=dict(r=70))
        fig.update_xaxes(dtick=1, range=[2020.8, 2025.5]); fig.update_yaxes(title="Indeks (tahun pertama = 100)" if y == "idx" else METR[m])
        show(fig, 420)
    with r:
        thn = st.select_slider("Tahun", options=YEARS, value=2024, key="pyr")
        section(f"Peringkat {thn}", METR[m])
        dd = PE[(PE["tahun"] == thn) & PE["perusahaan"].isin(pil)].dropna(subset=[m]).sort_values(m)
        fig = go.Figure(go.Bar(y=dd["perusahaan"], x=dd[m], orientation="h", marker_color=[PEERCOL[p] if p == "ADIRA" else NEUTRAL for p in dd["perusahaan"]],
                               text=[fmt(v, 1 if m == "npl_persen" else 0) for v in dd[m]], textposition="outside", cliponaxis=False))
        fig.update_xaxes(range=[min(0, dd[m].min() * 1.1) if len(dd) else 0, dd[m].max() * 1.18 if len(dd) else 1]); fig.update_yaxes(title=None)
        show(fig, 330)
        rk, nn = rank_of(PE[(PE["tahun"] == thn) & PE["perusahaan"].isin(pil)], m, asc=(m == "npl_persen"))
        if rk:
            st.markdown(insight("Posisi Adira", f"Peringkat <b>{rk} dari {nn}</b> perusahaan yang datanya tersedia pada {thn}." + (" (NPL: peringkat 1 = terendah)" if m == "npl_persen" else ""), "hi" if rk <= 2 else "nt"), unsafe_allow_html=True)
        else:
            st.markdown(insight("Posisi Adira", "Data Adira untuk metrik dan tahun ini belum tersedia.", "nt"), unsafe_allow_html=True)

    section("Kartu skor efisiensi", "peringkat per indikator (1 = terbaik); angka di dalam sel = nilai sebenarnya")
    ys = st.select_slider("Tahun kartu skor", options=YEARS, value=2024, key="sc_y")
    s = PE[(PE["tahun"] == ys) & PE["perusahaan"].isin(pil)].set_index("perusahaan").copy()
    s["pembiayaan_tumbuh"] = np.nan
    prev = PE[PE["tahun"] == ys - 1].set_index("perusahaan")["pembiayaan_baru"]
    s["pembiayaan_tumbuh"] = (s["pembiayaan_baru"] / prev.reindex(s.index) - 1) * 100
    ind = [("laba_per_karyawan_jt", "Laba / karyawan (Rp jt)", False, 0), ("pembiayaan_per_karyawan_jt", "Pembiayaan baru / karyawan (Rp jt)", False, 0),
           ("biaya_sdm_pct_pendapatan", "Biaya SDM / pendapatan (%)", True, 1), ("roa_persen", "ROA (%)", False, 1),
           ("npl_persen", "NPL (%)", True, 1), ("pembiayaan_tumbuh", "Pertumbuhan pembiayaan (%)", False, 0)]
    z, tx = [], []
    for col, lab, asc, dd_ in ind:
        v = s[col]
        rnk = v.rank(ascending=asc, method="min")
        z.append([rnk.get(p, np.nan) for p in s.index]); tx.append([fmt(v.get(p, np.nan), dd_) for p in s.index])
    zz = np.array(z, dtype=float); nmax = np.nanmax(zz) if zz.size and not np.all(np.isnan(zz)) else 1
    fig = go.Figure(go.Heatmap(z=zz, x=list(s.index), y=[i[1] for i in ind], text=tx, texttemplate="%{text}", textfont=dict(size=12), xgap=3, ygap=3,
                               colorscale=[[0, BROWN], [0.5, ORANGE], [1, "#FBE9DA"]], zmin=1, zmax=max(nmax, 2), showscale=False, hovertemplate="%{y}<br>%{x}: %{text}<br>peringkat %{z:.0f}<extra></extra>"))
    fig.update_xaxes(side="top", tickfont=dict(color=INK, size=12)); fig.update_yaxes(autorange="reversed", tickfont=dict(color=INK))
    show(fig, 330, margin=dict(l=8, r=8, t=8, b=8))
    st.caption("Sel kosong berarti data perusahaan belum tersedia. Gelap = peringkat lebih baik. Rasio per karyawan sensitif terhadap definisi karyawan (tetap vs outsource).")

    l, r = st.columns(2)
    with l:
        section("Skala vs efisiensi", f"gelembung = total aset · {ys}")
        b = s.dropna(subset=["karyawan", "laba_per_karyawan_jt", "total_aset"]).reset_index()
        b = b[b["total_aset"] > 0]
        if b.empty:
            st.info("Data tidak lengkap untuk tahun ini.")
        else:
            fig = px.scatter(b, x="karyawan", y="laba_per_karyawan_jt", size="total_aset", color="perusahaan", color_discrete_map=PEERCOL, text="perusahaan", size_max=60, log_x=True)
            fig.update_traces(textposition="top center", textfont=dict(size=11), marker=dict(line=dict(color="#fff", width=1.5), opacity=.9))
            fig.update_layout(showlegend=False); fig.update_xaxes(title="Karyawan (skala log)"); fig.update_yaxes(title="Laba per karyawan (Rp juta)")
            show(fig, 400)
    with r:
        section("Ketersediaan data peers", "% sel terisi pada 2021-2025")
        comp = PE.pivot_table(index="perusahaan", values=["laba_bersih", "pendapatan", "total_aset", "pembiayaan_baru", "piutang", "karyawan", "biaya_sdm", "npl_persen"], aggfunc="count") / 5 * 100
        comp = comp.rename(columns={k: METR.get(k, k).split(" (")[0] for k in comp.columns})
        fig = px.imshow(comp.round(0), text_auto=".0f", color_continuous_scale=[[0, "#F3EAE2"], [0.5, GOLD], [1, ORANGE]], aspect="auto", zmin=0, zmax=100)
        fig.update_xaxes(side="top", title=None, tickangle=-30); fig.update_yaxes(title=None); fig.update_coloraxes(showscale=False)
        show(fig, 400)

# ================================================================== KARYAWAN DAN BISNIS
with tabs[4]:
    section("Apakah jumlah karyawan menjelaskan hasil bisnis?", "korelasi pada data panel perusahaan-tahun 2021-2025")
    cc = st.columns(4)
    for col_, (_, rw) in zip(cc, KOR.iterrows()):
        strong = rw["r"] >= 0.7
        col_.markdown(kpi(f"Korelasi karyawan vs {rw['metrik'].lower()}", fmt(rw["r"], 2), "", sub=f"r log {fmt(rw['r_log'],2)} · n={int(rw['n'])}",
                          t=tag("kuat" if strong else ("sedang" if rw["r"] >= 0.4 else "lemah"), "up" if strong else "flat")), unsafe_allow_html=True)
    l, r = st.columns([3, 2])
    with l:
        c1, c2, c3 = st.columns(3)
        yv = c1.selectbox("Sumbu Y", ["laba_bersih", "pembiayaan_baru", "pendapatan", "total_aset"], format_func=METR.get, key="kv_y")
        logx = c2.checkbox("Skala logaritmik", value=True, key="kv_log")
        tren = c3.checkbox("Garis tren", value=True, key="kv_tr")
        sc = PE.dropna(subset=["karyawan", yv]).copy()
        sc = sc[(sc[yv] > 0) | (not logx)]
        fig = px.scatter(sc, x="karyawan", y=yv, color="perusahaan", color_discrete_map=PEERCOL, hover_data=["tahun"], log_x=logx, log_y=logx)
        fig.update_traces(marker=dict(size=11, line=dict(color="#fff", width=1.2)))
        if tren and len(sc) > 3:
            xs, ys_ = (np.log(sc["karyawan"]), np.log(sc[yv])) if logx else (sc["karyawan"], sc[yv])
            k, b0 = np.polyfit(xs, ys_, 1)
            xr = np.linspace(xs.min(), xs.max(), 50)
            fig.add_scatter(x=np.exp(xr) if logx else xr, y=np.exp(k * xr + b0) if logx else k * xr + b0, mode="lines", line=dict(color=INK, dash="dot", width=2), name="Tren", hoverinfo="skip")
        fig.update_xaxes(title="Karyawan (orang)"); fig.update_yaxes(title=METR[yv])
        if logx:
            fig.update_xaxes(tickmode="array", tickvals=[3000, 5000, 10000, 15000, 20000], ticktext=["3 rb", "5 rb", "10 rb", "15 rb", "20 rb"])
            fig.update_yaxes(tickmode="array", tickvals=[100, 300, 1000, 3000, 10000, 30000], ticktext=["100", "300", "1.000", "3.000", "10.000", "30.000"], minor_showgrid=False)
        show(fig, 430)
    with r:
        section("Ilustrasi: jika Adira setara pembanding", "bukan prediksi; hitungan sederhana dari rasio tahun terpilih")
        yy = st.select_slider("Tahun ilustrasi", options=YEARS, value=2024, key="kv_year")
        ref = PE[PE["tahun"] == yy].set_index("perusahaan")
        opts = ["Median peers"] + [n for n in NAMES if n != "ADIRA" and not np.isnan(ref.loc[n, "laba_per_karyawan_jt"])]
        pick = st.selectbox("Pembanding", opts, key="kv_pick")
        emp = ref.loc["ADIRA", "karyawan"] if "ADIRA" in ref.index else np.nan
        act = ref.loc["ADIRA", "laba_bersih"] if "ADIRA" in ref.index else np.nan
        peer_ratio = (ref.drop("ADIRA")["laba_per_karyawan_jt"].median() if pick == "Median peers" else ref.loc[pick, "laba_per_karyawan_jt"])
        if np.isnan(emp) or np.isnan(peer_ratio):
            st.info("Data karyawan Adira pada tahun ini tidak tersedia.")
        else:
            implied = emp * peer_ratio / 1000
            gap = implied - act
            st.markdown(kpi("Laba bersih jika rasio setara", "Rp" + fmt(implied, 0), " M", t=delta_tag(gap / act * 100, 0, "%"), sub=f"aktual Rp{fmt(act,0)} M · {fmt(emp)} karyawan"), unsafe_allow_html=True)
            fig = go.Figure(go.Bar(x=["Aktual", pick], y=[act, implied], marker_color=[ORANGE, NEUTRAL], text=[fmt(act, 0), fmt(implied, 0)], textposition="outside", cliponaxis=False))
            fig.update_yaxes(title="Rp miliar", range=[0, max(act, implied) * 1.2]); fig.update_layout(showlegend=False)
            show(fig, 260)
    section("Tabel rasio per karyawan")
    yr = st.select_slider("Tahun rasio", options=YEARS, value=2024, key="y_tab")
    tb = PE[PE["tahun"] == yr].set_index("perusahaan")[["karyawan", "laba_bersih", "pendapatan", "biaya_sdm", "laba_per_karyawan_jt", "pembiayaan_per_karyawan_jt", "biaya_sdm_per_karyawan_jt", "biaya_sdm_pct_pendapatan"]]
    tb.columns = ["Karyawan", "Laba (Rp M)", "Pendapatan (Rp M)", "Biaya SDM (Rp M)", "Laba/karyawan (Rp jt)", "Pembiayaan/karyawan (Rp jt)", "Biaya SDM/karyawan (Rp jt)", "Biaya SDM/pendapatan (%)"]
    st.dataframe(tb.apply(lambda col: col.map(lambda v: fmt(v, 1))), width="stretch")
    st.caption("Korelasi bukan sebab-akibat: skala perusahaan ikut berpengaruh dan jumlah titik data kecil. Karyawan Adira 2022 dan 2025 hanya karyawan tetap; karyawan BAF bersifat indikatif.")

# ================================================================== DATA
with tabs[5]:
    l, r = st.columns([3, 2])
    with l:
        section("Keterbatasan data")
        for k in CAT["catatan"]:
            st.markdown(f"- {k}")
        section("Data 2026 (semester I dan kuartal III) yang tersedia")
        st.dataframe(P26, width="stretch", hide_index=True)
    with r:
        section("Unduh")
        st.download_button("Data peers (CSV)", PE.to_csv(index=False).encode(), "peers.csv", "text/csv", width="stretch")
        st.download_button("Data PA terfilter (CSV)", F.drop(columns=["bln"]).to_csv(index=False).encode(), "pa_terfilter.csv", "text/csv", width="stretch")
        st.download_button("Excel olahan lengkap", (BASE / "Data_Olahan_HC.xlsx").read_bytes(), "Data_Olahan_HC.xlsx", width="stretch")
        section("Alur data")
        st.markdown("`1_DATA_ASLI` → notebook di `2_NOTEBOOK` → `3_DATA_OLAHAN` → dashboard ini.")
    with st.expander("Data peers lengkap"):
        st.dataframe(PE, width="stretch", hide_index=True)

st.markdown('<div class="foot">Data PA bersifat dummy dan analisis berupa potret bulanan karena NIP tidak stabil antar bulan. Data peers dari sumber publik; angka bersifat indikatif.</div>', unsafe_allow_html=True)
