import streamlit as st
from dotenv import load_dotenv

from agents.crew_logic import run_pacing_crew
from tools.gpx_parser import parse_gpx
from tools.physics_calc import calculate_energy_demand
from ui.strategy_dashboard import render_elevation_profile, render_strategy_dashboard

load_dotenv()


def main():
    st.set_page_config(
        page_title="AI Pacing Strategist",
        page_icon="🚴",
        layout="wide",
    )

    st.title("AI Pacing Strategist")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Eingabe", "Deine Strategie"])

    with tab1:
        st.header("The Setup")

        col1, col2 = st.columns(2)

        with col1:
            weight = st.number_input(
                "Gewicht (kg)",
                min_value=30.0,
                max_value=150.0,
                value=75.0,
                step=0.5,
            )

        with col2:
            ftp_max_hr = st.number_input(
                "FTP / Max Puls",
                min_value=100,
                max_value=220,
                value=180,
                step=1,
            )

        gym_training = st.text_area(
            "Gestriges Gym-Training",
            placeholder="Beschreibe dein Training von gestern...",
            height=100,
        )

        gpx_file = st.file_uploader(
            "GPX-Datei hochladen",
            type=["gpx"],
            help="Lade deine GPX-Route hier hoch",
        )

        if st.button("Generiere Strategie", type="primary"):
            if gpx_file is None:
                st.error("Bitte lade zuerst eine GPX-Datei hoch!")
            elif not gym_training.strip():
                st.error("Bitte beschreibe dein gestriges Gym-Training.")
            else:
                gpx_content = gpx_file.getvalue().decode("utf-8")
                parsed_gpx = parse_gpx(gpx_content)
                distance = parsed_gpx["distance_km"]
                elevation = parsed_gpx["elevation_gain_m"]
                energy_result = calculate_energy_demand(weight, distance, elevation)

                st.session_state.route_profile = parsed_gpx["profile"]
                st.session_state.ftp_max_hr = int(ftp_max_hr)
                st.session_state.energy_metrics = {
                    "distance_km": distance,
                    "elevation_m": elevation,
                    "calories_kcal": energy_result["calories_kcal"],
                    "carbohydrates_g": energy_result["carbohydrates_g"],
                    "estimated_duration_h": energy_result["estimated_duration_h"],
                    "carbs_per_hour_g": energy_result["carbs_per_hour_g"],
                }

                st.markdown("### Berechnete Werte")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Distanz", f"{distance:.2f} km")
                m2.metric("Höhenmeter", f"{elevation:.0f} m")
                m3.metric("Kalorien (Verbrauch)", f"{energy_result['calories_kcal']:.0f} kcal")
                m4.metric(
                    "Kohlenhydrate (Zufuhr)",
                    f"{energy_result['carbohydrates_g']:.0f} g",
                    f"~{energy_result['carbs_per_hour_g']} g/h · ca. {energy_result['estimated_duration_h']} h",
                )

                if parsed_gpx["profile"]:
                    render_elevation_profile(parsed_gpx["profile"], chart_key="elevation_setup")

                with st.spinner("Agenten analysieren Route und Muskelstatus..."):
                    try:
                        crew_result = run_pacing_crew(
                            weight_kg=weight,
                            distance_km=distance,
                            elevation_m=elevation,
                            gym_training=gym_training.strip(),
                            ftp_max_hr=int(ftp_max_hr),
                            energy_metrics=energy_result,
                        )
                        st.session_state.fatigue = crew_result["fatigue"]
                        st.session_state.strategy = crew_result["strategy"]
                        st.session_state.energy_metrics = {
                            **st.session_state.energy_metrics,
                            **crew_result["energy_metrics"],
                        }
                        st.success("Strategie erfolgreich generiert!")
                    except Exception as exc:
                        st.error(f"Strategie-Generierung fehlgeschlagen: {exc}")

    with tab2:
        if "strategy" not in st.session_state or "fatigue" not in st.session_state:
            st.info("Generiere zuerst eine Strategie in Tab 1!")
        else:
            render_strategy_dashboard(
                fatigue=st.session_state.fatigue,
                strategy=st.session_state.strategy,
                ftp_max_hr=st.session_state.get("ftp_max_hr", 180),
                route_profile=st.session_state.get("route_profile"),
                energy_metrics=st.session_state.get("energy_metrics"),
            )


if __name__ == "__main__":
    main()
