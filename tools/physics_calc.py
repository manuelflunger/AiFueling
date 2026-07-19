REFERENCE_WEIGHT_KG = 75.0


def _estimate_ride_duration_hours(distance_km: float, elevation_m: float) -> float:
    """Schätzt Fahrtdauer aus Distanz und Steigung (sportliches Tempo, hilly)."""
    if distance_km <= 0:
        return 1.0

    climb_density = elevation_m / distance_km
    effective_speed_kmh = max(18.0, 27.0 - climb_density * 0.35)
    return distance_km / effective_speed_kmh


def _weight_factor(weight_kg: float) -> float:
    """+5 % Kohlenhydratbedarf pro 10 kg über Referenzgewicht (75 kg)."""
    factor = 1.0 + ((weight_kg - REFERENCE_WEIGHT_KG) / 10.0) * 0.05
    return max(0.85, min(factor, 1.25))


def calculate_energy_demand(weight_kg: float, distance_km: float, elevation_m: float) -> dict:
    """
    Schätzt Energieverbrauch und empfohlene Kohlenhydrat-Zufuhr während der Fahrt.

    Kalorien:     Gewicht + Distanz + Höhenmeter
    Kohlenhydrate: Route (g/h × Dauer) × Gewichtsfaktor, gedeckelt durch kcal-Verbrauch
    """
    if weight_kg <= 0:
        weight_kg = REFERENCE_WEIGHT_KG

    system_weight_kg = weight_kg + 8.0

    energy_flat = distance_km * 13.0
    energy_elevation = elevation_m * system_weight_kg * 0.0045
    total_kcal = int(energy_flat + energy_elevation)

    duration_h = _estimate_ride_duration_hours(distance_km, elevation_m)
    climb_density = elevation_m / max(distance_km, 1.0)

    # Basis: 60–90 g/h je nach Steilheit (Sporternährung)
    base_carbs_per_hour = 60.0 + min(climb_density / 25.0, 1.0) * 30.0
    weight_scaled_carbs_g = base_carbs_per_hour * duration_h * _weight_factor(weight_kg)

    # Obergrenzen: Verbrauch (indirekt Gewicht), Aufnahmefähigkeit (~90 g/h), absolutes Max
    kcal_carb_ceiling_g = (total_kcal * 0.68) / 4.0
    absorption_cap_g = 90.0 * duration_h

    recommended_carbs_g = int(
        min(weight_scaled_carbs_g, kcal_carb_ceiling_g, absorption_cap_g, 280)
    )
    recommended_carbs_g = max(30, recommended_carbs_g)

    effective_carbs_per_hour = recommended_carbs_g / duration_h if duration_h > 0 else base_carbs_per_hour

    return {
        "calories_kcal": total_kcal,
        "carbohydrates_g": recommended_carbs_g,
        "estimated_duration_h": round(duration_h, 1),
        "carbs_per_hour_g": round(effective_carbs_per_hour),
    }
