import gpxpy
from typing import TypedDict


class ElevationPoint(TypedDict):
    distance_km: float
    elevation_m: float


class GpxRouteData(TypedDict):
    distance_km: float
    elevation_gain_m: float
    profile: list[ElevationPoint]


def parse_gpx(file_content: str) -> GpxRouteData:
    """
    Parse GPX file content to extract distance, elevation gain and profile.

    Args:
        file_content: The content of the GPX file as a string.

    Returns:
        distance_km, elevation_gain_m and cumulative elevation profile points.
    """
    gpx = gpxpy.parse(file_content)

    distance_3d = 0.0
    for track in gpx.tracks:
        for segment in track.segments:
            distance_3d += segment.length_3d()

    distance_km = distance_3d / 1000.0

    elevation_gain = 0.0
    previous_elevation = None
    profile: list[ElevationPoint] = []
    cumulative_distance_m = 0.0
    previous_point = None

    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                if previous_point is not None:
                    cumulative_distance_m += point.distance_3d(previous_point)

                if point.elevation is not None:
                    if previous_elevation is not None:
                        elevation_diff = point.elevation - previous_elevation
                        if elevation_diff > 0:
                            elevation_gain += elevation_diff
                    previous_elevation = point.elevation

                    profile.append(
                        {
                            "distance_km": round(cumulative_distance_m / 1000.0, 2),
                            "elevation_m": round(point.elevation, 1),
                        }
                    )

                previous_point = point

    return {
        "distance_km": round(distance_km, 2),
        "elevation_gain_m": round(elevation_gain, 2),
        "profile": profile,
    }
