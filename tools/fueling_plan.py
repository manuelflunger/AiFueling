"""Baut eine Fueling-Timeline aus den berechneten Energie-Metriken."""


def build_fueling_timeline(energy_metrics: dict) -> list[dict]:
    """
    Verteilt die berechnete Kohlenhydrat-Zufuhr auf konkrete Zeitpunkte.
    Summe aller carbs_g entspricht carbohydrates_g aus der Physik-Berechnung.
    """
    total_carbs_g = int(energy_metrics["carbohydrates_g"])
    duration_h = float(energy_metrics["estimated_duration_h"])
    carbs_per_hour_g = int(energy_metrics.get("carbs_per_hour_g", 0))

    prep_carbs_g = max(15, int(total_carbs_g * 0.12))
    ride_carbs_g = total_carbs_g - prep_carbs_g

    events: list[dict] = [
        {
            "phase": "vorbereitung",
            "label": "Vor dem Start",
            "timing": "Start",
            "intake": f"500 ml Isodrink + Riegel/Gel ({prep_carbs_g} g KH)",
            "carbs_g": prep_carbs_g,
        }
    ]

    ride_minutes = max(int(duration_h * 60), 60)
    slot_count = max(2, min(5, round(duration_h / 0.75)))
    slot_minutes = ride_minutes // (slot_count + 1)

    slot_carbs = ride_carbs_g // slot_count
    remainder = ride_carbs_g - slot_carbs * slot_count

    for index in range(slot_count):
        carbs_g = slot_carbs + (1 if index < remainder else 0)
        minute = slot_minutes * (index + 1)
        label = "Vor Anstieg" if index == slot_count - 1 and duration_h > 2 else f"Fueling {index + 1}"
        events.append(
            {
                "phase": "fahrt",
                "label": label,
                "timing": f"Minute {minute}",
                "intake": f"Gel oder Riegel ({carbs_g} g KH)",
                "carbs_g": carbs_g,
            }
        )

    return events
