"""
UI helper utilities: metric cards, page headers, tables, insight boxes.
"""
import pandas as pd
import streamlit as st
from typing import Any, Optional


def page_header(title: str, subtitle: str = "") -> None:
    """Render a premium styled page header."""
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#0f172a 0%,#1e3a5f 50%,#0f2027 100%);
                border-radius:16px;padding:24px 30px;margin-bottom:24px;
                box-shadow:0 6px 24px rgba(0,0,0,0.15);position:relative;overflow:hidden">
        <div style="position:absolute;top:-30px;right:-30px;width:160px;height:160px;
                    border-radius:50%;background:rgba(16,185,129,0.07)"></div>
        <div style="position:absolute;bottom:-50px;right:100px;width:120px;height:120px;
                    border-radius:50%;background:rgba(59,130,246,0.06)"></div>
        <div style="position:relative">
            <h1 style="margin:0 0 6px;font-size:1.65rem;font-weight:800;
                       color:white;letter-spacing:-0.02em">{title}</h1>
            {f'<p style="margin:0;color:#94a3b8;font-size:0.88rem;font-weight:400">{subtitle}</p>' if subtitle else ''}
        </div>
    </div>
    """, unsafe_allow_html=True)


def section_divider(label: str = "") -> None:
    if label:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;margin:24px 0 14px">
            <div style="font-size:0.9rem;font-weight:700;color:#1e293b;white-space:nowrap">{label}</div>
            <div style="flex:1;height:1px;background:#e2e8f0"></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("<hr>", unsafe_allow_html=True)


def stat_row(*stats: tuple) -> None:
    """Render a row of metric cards. Each stat is (icon, label, value, color_hex)."""
    cols = st.columns(len(stats))
    for col, (icon, label, value, color) in zip(cols, stats):
        with col:
            st.markdown(f"""
            <div style="background:white;border-radius:14px;padding:18px 20px;
                        box-shadow:0 1px 3px rgba(0,0,0,0.06),0 4px 14px rgba(0,0,0,0.04);
                        border:1px solid #f1f5f9;position:relative;overflow:hidden">
                <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{color}"></div>
                <div style="font-size:0.68rem;font-weight:700;color:#94a3b8;
                            text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px">{icon} {label}</div>
                <div style="font-size:1.75rem;font-weight:800;color:#0f172a;
                            letter-spacing:-0.02em;line-height:1">{value}</div>
            </div>
            """, unsafe_allow_html=True)


def searchable_table(df: pd.DataFrame, title: str = "", max_rows: int = 50) -> None:
    """Render a searchable, paginated, downloadable table."""
    col_search, col_dl = st.columns([3, 1])
    with col_search:
        search = st.text_input(
            "🔍 Search records",
            key=f"search_{title}",
            placeholder="Type to filter any column…",
            label_visibility="collapsed",
        )
    with col_dl:
        st.download_button(
            label="⬇️ Export CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=f"{title.lower().replace(' ', '_')}.csv",
            mime="text/csv",
            key=f"dl_{title}",
            use_container_width=True,
        )

    if search:
        mask = df.astype(str).apply(
            lambda col: col.str.contains(search, case=False, na=False)
        ).any(axis=1)
        df = df[mask]

    total = len(df)
    pages = max(1, (total - 1) // max_rows + 1)
    page = 1
    if pages > 1:
        page = st.number_input(
            f"Page (1–{pages})", min_value=1, max_value=pages,
            value=1, step=1, key=f"page_{title}"
        )

    start = (page - 1) * max_rows
    end = start + max_rows

    st.markdown(f"""
    <div style="font-size:0.75rem;color:#94a3b8;font-weight:500;margin-bottom:6px">
        Showing {min(end, total):,} of {total:,} records
        {f'· Page {page} of {pages}' if pages > 1 else ''}
    </div>
    """, unsafe_allow_html=True)

    st.dataframe(df.iloc[start:end], use_container_width=True, hide_index=True)


def format_date(dt) -> str:
    if pd.isna(dt):
        return "—"
    return pd.Timestamp(dt).strftime("%b %d, %Y")


# Legacy shims so old pages don't break
def render_kpi_row(kpis: dict) -> None:
    cols = st.columns(4)
    items = [
        ("🏢", "Providers",    kpis["total_providers"],    "#10b981"),
        ("👥", "Receivers",    kpis["total_receivers"],    "#3b82f6"),
        ("🍱", "Listings",     kpis["total_food_listings"],"#f59e0b"),
        ("📋", "Claims",       kpis["total_claims"],       "#8b5cf6"),
    ]
    for col, (icon, label, val, color) in zip(cols, items):
        with col:
            stat_row((icon, label, f"{val:,}", color))


def render_rate_cards(kpis: dict) -> None:
    cols = st.columns(3)
    rates = [
        ("✅", "Completion Rate",   f"{kpis['completion_rate']}%",   "#10b981"),
        ("⏳", "Pending Rate",      f"{kpis['pending_rate']}%",      "#f59e0b"),
        ("❌", "Cancellation Rate", f"{kpis['cancellation_rate']}%", "#ef4444"),
    ]
    for col, (icon, label, val, color) in zip(cols, rates):
        with col:
            stat_row((icon, label, val, color))


def insight_box(icon: str, title: str, value: str, detail: str = "") -> None:
    st.markdown(f"""
    <div style="background:white;border-radius:14px;padding:16px 18px;margin-bottom:10px;
                border:1px solid #f1f5f9;box-shadow:0 1px 3px rgba(0,0,0,0.05);
                border-left:4px solid #10b981">
        <div style="font-size:1.1rem;font-weight:800;color:#0f172a">{icon} {value}</div>
        <div style="font-size:0.7rem;font-weight:700;color:#64748b;
                    text-transform:uppercase;letter-spacing:0.08em;margin:3px 0 2px">{title}</div>
        {f'<div style="font-size:0.75rem;color:#94a3b8">{detail}</div>' if detail else ''}
    </div>
    """, unsafe_allow_html=True)
