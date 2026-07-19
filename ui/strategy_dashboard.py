"""Strategy dashboard — 3-Phasen-Layout (Vorbereitung · Fahrt · Nachbereitung)."""

from __future__ import annotations

import html
import re

import plotly.graph_objects as go
import streamlit as st

from tools.fueling_plan import build_fueling_timeline

PLOT_LAYOUT = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"family": "Segoe UI, sans-serif", "color": "#334155", "size": 12},
    "margin": {"l": 8, "r": 8, "t": 28, "b": 8},
}

LEVEL_LABELS = {
    "niedrig": ("Leicht belastet", "#16a34a", 0.25),
    "low": ("Leicht belastet", "#16a34a", 0.25),
    "mittel": ("Mittel belastet", "#d97706", 0.55),
    "medium": ("Mittel belastet", "#d97706", 0.55),
    "hoch": ("Stark belastet", "#dc2626", 0.85),
    "high": ("Stark belastet", "#dc2626", 0.85),
}

PREP_KEYWORDS = ("start", "km 0", "beginn", "vor der fahrt", "vor dem start", "vor dem losfahren")


def _level_info(level: str) -> tuple[str, str, float]:
    return LEVEL_LABELS.get(level.strip().lower(), ("Mittel belastet", "#d97706", 0.55))


def _energy_remaining(depletion_percent: int) -> int:
    return max(0, min(100, 100 - depletion_percent))


def _energy_status(remaining: int) -> tuple[str, str]:
    if remaining >= 60:
        return "Gut startklar", "#16a34a"
    if remaining >= 35:
        return "Etwas müde — vorsichtig starten", "#d97706"
    return "Deutlich erschöpft — langsam anfahren", "#dc2626"


def _short_text(text: str, max_len: int = 120) -> str:
    text = re.sub(r"\s+", " ", text.strip())
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rsplit(" ", 1)[0] + "…"


def _split_fueling(events: list[dict]) -> tuple[list[dict], list[dict]]:
    prep = [e for e in events if e.get("phase") == "vorbereitung"]
    during = [e for e in events if e.get("phase") == "fahrt"]

    if prep or during:
        return prep, during

    prep_list: list[dict] = []
    during_list: list[dict] = []

    for event in events:
        haystack = f"{event.get('timing', '')} {event.get('label', '')}".lower()
        if any(keyword in haystack for keyword in PREP_KEYWORDS):
            prep_list.append(event)
        else:
            during_list.append(event)

    if not prep_list and events:
        prep_list = [events[0]]
        during_list = events[1:]

    return prep_list, during_list


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .phase-head {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 1rem;
        }
        .phase-num {
            width: 2rem;
            height: 2rem;
            border-radius: 999px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 0.9rem;
            color: white;
            flex-shrink: 0;
        }
        .phase-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0;
        }
        .phase-sub {
            font-size: 0.82rem;
            color: #64748b;
            margin: 0.1rem 0 0 0;
        }
        .tip-row {
            display: flex;
            gap: 0.75rem;
            align-items: flex-start;
            padding: 0.65rem 0;
            border-bottom: 1px solid #f1f5f9;
        }
        .tip-row:last-child { border-bottom: none; }
        .tip-time {
            min-width: 5.5rem;
            font-size: 0.78rem;
            font-weight: 700;
            color: #2563eb;
        }
        .tip-body { flex: 1; }
        .tip-title {
            font-weight: 700;
            color: #0f172a;
            font-size: 0.92rem;
            margin-bottom: 0.15rem;
        }
        .tip-text {
            color: #475569;
            font-size: 0.86rem;
            line-height: 1.35;
        }
        .muscle-row { margin-bottom: 0.65rem; }
        .muscle-name {
            font-size: 0.88rem;
            font-weight: 600;
            color: #0f172a;
            margin-bottom: 0.2rem;
        }
        .muscle-bar-bg {
            background: #f1f5f9;
            border-radius: 999px;
            height: 8px;
            overflow: hidden;
        }
        .muscle-bar-fill {
            height: 8px;
            border-radius: 999px;
        }
        .muscle-tag {
            font-size: 0.75rem;
            margin-top: 0.2rem;
            font-weight: 600;
        }
        .recovery-box {
            background: #f0fdf4;
            border: 1px solid #bbf7d0;
            border-radius: 12px;
            padding: 1rem 1.1rem;
        }
        .recovery-title {
            font-weight: 700;
            color: #166534;
            margin-bottom: 0.35rem;
            font-size: 0.95rem;
        }
        .recovery-text {
            color: #14532d;
            font-size: 0.9rem;
            line-height: 1.45;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _phase_header(number: int, title: str, subtitle: str, color: str) -> None:
    st.markdown(
        f"""
        <div class="phase-head">
            <div class="phase-num" style="background:{color};">{number}</div>
            <div>
                <p class="phase-title">{html.escape(title)}</p>
                <p class="phase-sub">{html.escape(subtitle)}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_elevation_profile(profile: list[dict], *, chart_key: str, height: int = 200) -> None:
    if not profile:
        return

    fig = go.Figure(
        go.Scatter(
            x=[p["distance_km"] for p in profile],
            y=[p["elevation_m"] for p in profile],
            fill="tozeroy",
            mode="lines",
            line={"color": "#2563eb", "width": 2},
            fillcolor="rgba(37, 99, 235, 0.12)",
        )
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title={"text": "Höhenprofil", "font": {"size": 13}},
        xaxis={"title": "km", "showgrid": True, "gridcolor": "#f1f5f9"},
        yaxis={"title": "Höhe m", "showgrid": True, "gridcolor": "#f1f5f9"},
        height=height,
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True, key=chart_key)


def _render_hr_gauge(max_hr: int, ftp_max_hr: int, *, chart_key: str) -> None:
    fig = go.Figure(
        go.Indicator(
            mode="number+gauge",
            value=max_hr,
            number={"suffix": " bpm", "font": {"size": 36, "color": "#0f172a"}},
            title={"text": "Max. Puls heute", "font": {"size": 13, "color": "#64748b"}},
            gauge={
                "axis": {"range": [80, ftp_max_hr], "tickwidth": 0, "tickcolor": "#cbd5e1"},
                "bar": {"color": "#ef4444", "thickness": 0.35},
                "bgcolor": "#f8fafc",
                "borderwidth": 0,
                "steps": [
                    {"range": [80, max_hr], "color": "#fecaca"},
                    {"range": [max_hr, ftp_max_hr], "color": "#fef3c7"},
                ],
                "threshold": {
                    "line": {"color": "#b91c1c", "width": 4},
                    "thickness": 0.9,
                    "value": max_hr,
                },
            },
        )
    )
    fig.update_layout(**PLOT_LAYOUT, height=200)
    st.plotly_chart(fig, use_container_width=True, key=chart_key)


def _render_muscle_bars(fatigue: dict) -> None:
    for muscle in fatigue["muscles"]:
        label, color, fill = _level_info(muscle["level"])
        width_pct = int(fill * 100)
        st.markdown(
            f"""
            <div class="muscle-row">
                <div class="muscle-name">{html.escape(muscle['muscle'])}</div>
                <div class="muscle-bar-bg">
                    <div class="muscle-bar-fill" style="width:{width_pct}%;background:{color};"></div>
                </div>
                <div class="muscle-tag" style="color:{color};">{html.escape(label)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_tip_rows(events: list[dict]) -> None:
    if not events:
        st.caption("Keine extra Empfehlung für diese Phase.")
        return

    rows = []
    for event in events:
        rows.append(
            f"""
            <div class="tip-row">
                <div class="tip-time">{html.escape(event['timing'])}</div>
                <div class="tip-body">
                    <div class="tip-title">{html.escape(event['label'])} · {event.get('carbs_g', 0)} g KH</div>
                    <div class="tip-text">{html.escape(_short_text(event['intake'], 90))}</div>
                </div>
            </div>
            """
        )
    st.markdown("".join(rows), unsafe_allow_html=True)


def _ensure_fueling_timeline(strategy: dict, energy_metrics: dict | None) -> list[dict]:
    """Nutzt die Physik-Berechnung, falls die KI-Timeline fehlt oder nicht passt."""
    if not energy_metrics or not energy_metrics.get("carbohydrates_g"):
        return strategy.get("fueling_timeline", [])

    target = int(energy_metrics["carbohydrates_g"])
    events = strategy.get("fueling_timeline") or []
    planned = sum(int(e.get("carbs_g", 0)) for e in events)

    if not events or planned != target:
        return build_fueling_timeline(energy_metrics)

    return events


def render_strategy_dashboard(
    *,
    fatigue: dict,
    strategy: dict,
    ftp_max_hr: int,
    route_profile: list[dict] | None,
    energy_metrics: dict | None,
) -> None:
    inject_styles()

    metrics = energy_metrics or {}
    remaining = _energy_remaining(fatigue["glycogen_depletion_percent"])
    energy_label, energy_color = _energy_status(remaining)
    max_hr = strategy["max_heart_rate_bpm"]
    fueling_timeline = _ensure_fueling_timeline(strategy, metrics)
    prep_fuel, ride_fuel = _split_fueling(fueling_timeline)

    st.markdown("### Dein Tagesplan")
    st.caption("Alles Wichtige in drei Schritten — Vorbereitung, Fahrt, Nachbereitung.")

    overview1, overview2, overview3, overview4 = st.columns(4)
    overview1.metric("Route", f"{metrics.get('distance_km', 0):.0f} km")
    overview2.metric("Höhenmeter", f"{metrics.get('elevation_m', 0):.0f} m")
    overview3.metric("Puls-Limit", f"{max_hr} bpm")
    overview4.metric(
        "Kohlenhydrate",
        f"{metrics.get('carbohydrates_g', 0):.0f} g",
        "empfohlene Zufuhr",
    )

    with st.container(border=True):
        _phase_header(
            1,
            "Vorbereitung",
            "So startest du heute am besten in die Tour",
            "#2563eb",
        )

        col_body, col_energy = st.columns([1.2, 0.8])

        with col_body:
            st.markdown("**Betroffene Muskeln (gestern)**")
            _render_muscle_bars(fatigue)
            st.caption(_short_text(fatigue["summary"], 140))

        with col_energy:
            st.markdown("**Energiereserve**")
            st.markdown(
                f"<div style='font-size:2rem;font-weight:800;color:{energy_color};'>"
                f"Noch {remaining}%</div>",
                unsafe_allow_html=True,
            )
            st.progress(remaining / 100)
            st.markdown(
                f"<span style='color:{energy_color};font-weight:600;font-size:0.88rem;'>"
                f"{html.escape(energy_label)}</span>",
                unsafe_allow_html=True,
            )
            st.caption("Anteil der Kohlenhydratspeicher, die laut KI noch verfügbar sind.")

        if prep_fuel:
            st.markdown("**Vor dem Losfahren**")
            _render_tip_rows(prep_fuel)
            prep_carbs = sum(e.get("carbs_g", 0) for e in prep_fuel)
            st.caption(f"Vorbereitung: **{prep_carbs} g** Kohlenhydrate (Teil der Gesamtzufuhr)")

    with st.container(border=True):
        _phase_header(
            2,
            "Während der Fahrt",
            "Pacing, Route und Ernährung unterwegs",
            "#7c3aed",
        )

        col_pace, col_route = st.columns([0.95, 1.05])

        with col_pace:
            _render_hr_gauge(max_hr, ftp_max_hr, chart_key="hr_gauge")
            st.markdown(
                f"**Nicht über {max_hr} bpm gehen** · dein Normal-Max: {ftp_max_hr} bpm"
            )
            st.caption(_short_text(strategy["pacing_warning"], 160))

        with col_route:
            if route_profile:
                render_elevation_profile(route_profile, chart_key="elevation_strategy", height=200)
            else:
                st.caption("Kein Höhenprofil verfügbar.")

        if ride_fuel:
            st.markdown("**Unterwegs**")
            _render_tip_rows(ride_fuel)
            ride_carbs = sum(e.get("carbs_g", 0) for e in ride_fuel)
            prep_carbs = sum(e.get("carbs_g", 0) for e in prep_fuel)
            total_plan = ride_carbs + prep_carbs
            target = int(metrics.get("carbohydrates_g", 0))
            st.caption(
                f"Fueling-Summe: **{total_plan} g** Kohlenhydrate "
                f"(Ziel laut Berechnung: **{target} g** · ca. {metrics.get('carbs_per_hour_g', 0)} g/h)"
            )

    with st.container(border=True):
        _phase_header(
            3,
            "Nachbereitung",
            "So regenerierst du am besten nach der Tour",
            "#16a34a",
        )

        st.markdown(
            f"""
            <div class="recovery-box">
                <div class="recovery-title">Recovery innerhalb von 30 Minuten</div>
                <div class="recovery-text">{html.escape(_short_text(strategy['recovery_shake'], 220))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption("Ziel: Glykogen und Muskeln schnell wieder auffüllen nach Gym + Rad.")
