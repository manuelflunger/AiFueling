def calculate_energy_demand(weight_kg: float, distance_km: float, elevation_m: float) -> dict:
    """
    Berechnet den Kalorien- und Kohlenhydratbedarf für eine Rennradtour.
    Nutzt realistische Näherungswerte für mechanische Arbeit und Körper-Effizienz.
    """
    # Standard-Gewicht, falls der Nutzer nichts eingibt
    if weight_kg <= 0:
        weight_kg = 75.0

    # 1. Energie für die Distanz in der Ebene (Roll- & Luftwiderstand stark vereinfacht)
    # ca. 15 kcal pro km für flottes Fahren im Feld/Soloride
    energy_flat = distance_km * 15.0

    # 2. Energie für die Höhenmeter (Hubarbeit)
    # Physikalisch: Masse * g * Höhe. Menschlicher Wirkungsgrad auf dem Rad ist ca. 22-25%
    # Faustformel: ca. 0.015 kcal pro kg Körpergewicht pro Höhenmeter
    energy_elevation = elevation_m * weight_kg * 0.015

    # Gesamtenergie
    total_kcal = int(energy_flat + energy_elevation)

    # 3. Kohlenhydratbedarf
    # Bei bergigen Touren kommen ca. 60% der Kalorien aus Kohlenhydraten (Intensität ist hoch)
    # 1 Gramm Kohlenhydrate = 4 kcal
    carbs_kcal = total_kcal * 0.60
    total_carbs_g = int(carbs_kcal / 4.0)

    return {
        "calories_kcal": total_kcal,
        "carbohydrates_g": total_carbs_g
    }