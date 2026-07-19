from typing import Literal

from pydantic import BaseModel, Field


class MuscleFatigue(BaseModel):
    muscle: str = Field(description="Name der Muskelgruppe, z.B. Quadrizeps")
    level: str = Field(description="Ermüdungslevel: niedrig, mittel oder hoch")


class FatigueAnalysis(BaseModel):
    muscles: list[MuscleFatigue] = Field(
        description="Liste der betroffenen Muskelgruppen mit Ermüdungslevel"
    )
    glycogen_depletion_percent: int = Field(
        ge=0,
        le=100,
        description="Geschätzter Glykogenverbrauch in Prozent (0=volle Speicher, 100=leer)",
    )
    summary: str = Field(
        description="Maximal 1 kurzer Satz (unter 120 Zeichen) für den Athleten"
    )


class FuelingEvent(BaseModel):
    phase: Literal["vorbereitung", "fahrt"] = Field(
        description="vorbereitung = vor dem Start, fahrt = während der Tour"
    )
    label: str = Field(description="Kurzer Titel, max. 5 Wörter")
    timing: str = Field(description="Kurzer Zeitpunkt, z.B. 'Vor dem Start' oder 'km 32'")
    intake: str = Field(description="Konkrete Empfehlung mit Grammangabe Kohlenhydrate")
    carbs_g: int = Field(ge=0, description="Kohlenhydrate in Gramm für diesen Zeitpunkt")


class PacingStrategy(BaseModel):
    max_heart_rate_bpm: int = Field(
        ge=100,
        le=220,
        description="Empfohlenes maximales Herzfrequenz-Limit für die gesamte Tour",
    )
    pacing_warning: str = Field(
        description="Ein kurzer Satz (max. 120 Zeichen), warum das Puls-Limit gilt"
    )
    fueling_timeline: list[FuelingEvent] = Field(
        default_factory=list,
        description="Wird vom System aus Physik-Berechnung befüllt",
    )
    recovery_shake: str = Field(
        description="Recovery-Empfeilung in einem kurzen Satz mit Mengenangaben (max. 25 Wörter)"
    )
