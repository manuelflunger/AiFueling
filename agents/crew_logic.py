from crewai import Agent, Crew, LLM, Task
from crewai.tools import tool

from models.strategy import FatigueAnalysis, PacingStrategy
from tools.physics_calc import calculate_energy_demand


@tool
def calculate_energy_demand_tool(weight_kg: float, distance_km: float, elevation_m: float) -> dict:
    """
    Berechnet den Kalorien- und Kohlenhydratbedarf für eine Rennradtour.
    Nutzt realistische Näherungswerte für mechanische Arbeit und Körper-Effizienz.

    Args:
        weight_kg: Körpergewicht in kg
        distance_km: Distanz der Route in km
        elevation_m: Höhenmeter der Route in Metern

    Returns:
        Dictionary mit calories_kcal und carbohydrates_g
    """
    return calculate_energy_demand(weight_kg, distance_km, elevation_m)


llm = LLM(model="anthropic/claude-sonnet-4-6")


fatigue_analyst = Agent(
    role="Renommierter Kraft- und Konditionstrainer",
    goal="Analysiere das gestrige Krafttraining des Athleten und bewerte die Muskelermüdung und den Zustand der Glykogenspeicher.",
    backstory="Du verstehst sofort, welche Muskeln nach Kniebeugen oder Ausfallschritten am meisten brennen und wie leer die Beine am nächsten Tag sind.",
    llm=llm,
    verbose=True,
)


race_nutrition_strategist = Agent(
    role="Sportwissenschaftler und Ernährungsberater für Profi-Radfahrer",
    goal="Erstelle einen exakten Ernährungs- und Pacing-Plan (Puls-Limit) für die geplante Radroute, basierend auf dem Zustand des Athleten.",
    backstory="Du nutzt mathematische Tools, um den Energiebedarf zu berechnen, und kombinierst das mit der Muskelermüdung, um Hungeräste zu verhindern.",
    tools=[calculate_energy_demand_tool],
    llm=llm,
    verbose=True,
)


def _build_tasks() -> tuple[Task, Task]:
    task_analyze_fatigue = Task(
        description=(
            "Analysiere das gestrige Krafttraining des Athleten. "
            "Bewerte die Muskelermüdung und den Zustand der Glykogenspeicher.\n\n"
            "Gestriges Training: {gym_training}"
        ),
        expected_output=(
            "Strukturierte JSON-Analyse mit betroffenen Muskelgruppen, "
            "Glykogenverbrauch in Prozent und kurzer Zusammenfassung."
        ),
        agent=fatigue_analyst,
        output_pydantic=FatigueAnalysis,
    )

    task_create_strategy = Task(
        description=(
            "Erstelle einen exakten Ernährungs- und Pacing-Plan für die geplante Radroute.\n"
            "Athleten-Profil:\n"
            "- Gewicht: {weight_kg} kg\n"
            "- FTP / Max Puls: {ftp_max_hr} bpm\n"
            "- Distanz: {distance_km} km\n"
            "- Höhenmeter: {elevation_m} m\n\n"
            "Nutze das calculate_energy_demand_tool mit Gewicht, Distanz und Höhenmetern.\n"
            "Kombiniere die Tool-Ergebnisse mit der Ermüdungsanalyse des Fatigue Analyst "
            "(wird automatisch als Kontext bereitgestellt).\n\n"
            "Leite ein realistisches Puls-Limit ab: Bei hoher Vorermüdung deutlich unter FTP/Max Puls. "
            "Erstelle mindestens 3 konkrete Fueling-Events mit phase 'vorbereitung' oder 'fahrt'. "
            "Halte alle Texte kurz und verständlich (keine langen Absätze). "
            "recovery_shake und pacing_warning jeweils nur ein kurzer Satz."
        ),
        expected_output=(
            "Strukturiertes JSON mit max_heart_rate_bpm, pacing_warning, "
            "fueling_timeline und recovery_shake."
        ),
        agent=race_nutrition_strategist,
        context=[task_analyze_fatigue],
        output_pydantic=PacingStrategy,
    )

    return task_analyze_fatigue, task_create_strategy


def run_pacing_crew(
    weight_kg: float,
    distance_km: float,
    elevation_m: float,
    gym_training: str,
    ftp_max_hr: int,
) -> dict:
    """
    Startet die Crew und gibt Fatigue- und Strategie-Daten als Dict zurück.
    """
    task_analyze_fatigue, task_create_strategy = _build_tasks()

    crew = Crew(
        agents=[fatigue_analyst, race_nutrition_strategist],
        tasks=[task_analyze_fatigue, task_create_strategy],
        verbose=True,
    )

    result = crew.kickoff(
        inputs={
            "weight_kg": weight_kg,
            "distance_km": distance_km,
            "elevation_m": elevation_m,
            "gym_training": gym_training,
            "ftp_max_hr": ftp_max_hr,
        }
    )

    fatigue_output = result.tasks_output[0].pydantic
    strategy_output = result.tasks_output[1].pydantic

    if not isinstance(fatigue_output, FatigueAnalysis):
        raise ValueError("Fatigue-Analyse konnte nicht als strukturiertes JSON geliefert werden.")
    if not isinstance(strategy_output, PacingStrategy):
        raise ValueError("Strategie konnte nicht als strukturiertes JSON geliefert werden.")

    return {
        "fatigue": fatigue_output.model_dump(),
        "strategy": strategy_output.model_dump(),
    }
