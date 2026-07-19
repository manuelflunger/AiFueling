# AI Pacing & Fueling Strategist

**KI-gestützter Renntraining-Assistent für Pacing und Ernährung — angepasst an dein Gym-Training und deine GPX-Route.**

Normale Apps zeigen dir, was du getan hast. Diese App sagt dir, **was du heute tun sollst**: maximales Puls-Limit, zeitgesteuerte Ernährung und Recovery — auch wenn du gestern schwer im Gym warst und heute trotzdem die Rennradtour fährst.

---

## App-Demo

**[Visual Walkthrough (PDF)](docs/AiFueling_Visual.pdf)** — zeigt die Web-App mit beiden Tabs (**Eingabe** und **Deine Strategie**) und einen vollständigen Beispiel-Durchlauf mit der Beispiel-Radfahrtroute **Kühtai** (`data/test_route.gpx`): GPX-Upload, berechnete Energie-/Kohlenhydrat-Werte, KI-Strategie und das 3-Phasen-Dashboard.

---

## Highlights

- **Multi-Agent-System** mit [CrewAI](https://github.com/crewAIInc/crewAI): Muskelanalyse und Strategieplanung in getrennten, spezialisierten Agenten
- **Tool Use / Function Calling**: Der Strategie-Agent ruft echte Python-Berechnungen auf — keine Halluzination bei Kalorien und Kohlenhydraten
- **Strukturierte JSON-Outputs** via Pydantic: zuverlässige Weiterverarbeitung im Dashboard
- **3-Phasen-Dashboard**: Vorbereitung · Fahrt · Nachbereitung — übersichtlich und sofort nutzbar

---

## Funktionsüberblick

| Phase | Inhalt |
|-------|--------|
| **Vorbereitung** | Muskelbelastung nach Gym-Training, Energiereserve, Tipps vor dem Start |
| **Während der Fahrt** | Puls-Limit (Plotly-Tacho), Höhenprofil, Ernährung unterwegs |
| **Nachbereitung** | Recovery-Empfehlung (Shake / Mahlzeit) |

**Eingaben:** Gewicht, FTP/Max-Puls, gestriges Gym-Training, GPX-Route  
**Ausgaben:** Puls-Limit, Fueling-Timeline, Recovery-Plan

---

## Architektur

```mermaid
flowchart LR
    subgraph Input
        GPX[GPX-Upload]
        Profile[Athleten-Profil]
    end

    subgraph Tools
        Parser[gpx_parser]
        Physics[calculate_energy_demand]
    end

    subgraph Agents
        A1[Fatigue Analyst]
        A2[Race & Nutrition Strategist]
    end

    subgraph UI
        Tab1[Streamlit: Eingabe]
        Tab2[Streamlit: Strategie]
    end

    GPX --> Parser
    Parser --> Tab1
    Profile --> A1
    Profile --> A2
    Parser --> A2
    A1 -->|context| A2
    A2 -->|Tool Call| Physics
    A1 --> Tab2
    A2 --> Tab2
    Tab1 --> Tab2
```

### Agent 1 — Fatigue Analyst
Analysiert den Freitext des gestrigen Krafttrainings und liefert strukturiert:
- betroffene Muskelgruppen mit Belastungslevel
- geschätzter Glykogenverbrauch
- kurze Zusammenfassung für Agent 2

### Agent 2 — Race & Nutrition Strategist
Erhält Route, Athleten-Profil und die Analyse von Agent 1. Ruft das Physik-Tool auf und erstellt:
- `max_heart_rate_bpm` und Pacing-Warnung
- Fueling-Timeline (`vorbereitung` / `fahrt`)
- Recovery-Empfehlung

---

## Tech Stack

| Bereich | Technologie |
|---------|-------------|
| Frontend / UI | Streamlit, Plotly |
| Multi-Agent AI | CrewAI |
| LLM | Anthropic Claude (`claude-sonnet-4-6`) |
| Datenvalidierung | Pydantic |
| Routen-Parsing | gpxpy |
| Sprache | Python 3.11+ |

---

## Projektstruktur

```
AiFueling/
├── main.py                 # Streamlit-Einstiegspunkt
├── agents/
│   └── crew_logic.py       # CrewAI-Agenten, Tasks, Tool-Binding
├── models/
│   └── strategy.py         # Pydantic-Schemas (FatigueAnalysis, PacingStrategy)
├── tools/
│   ├── gpx_parser.py       # GPX → Distanz, Höhenmeter, Profil
│   └── physics_calc.py     # Energie- & Kohlenhydratbedarf
├── ui/
│   └── strategy_dashboard.py  # 3-Phasen-Dashboard (Tab 2)
├── data/
│   └── test_route.gpx      # Beispiel-Route Kühtai zum Testen
├── docs/
│   └── AiFueling_Visual.pdf  # Screenshots beider Tabs (Beispiel-Durchlauf Kühtai)
├── requirements.txt
└── .env                    # ANTHROPIC_API_KEY (nicht committen)
```

---

## Installation

### 1. Repository klonen

```bash
git clone https://github.com/<dein-user>/AiFueling.git
cd AiFueling
```

### 2. Virtuelle Umgebung erstellen

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

### 4. API-Key hinterlegen

Erstelle eine `.env`-Datei im Projektroot:

```env
ANTHROPIC_API_KEY=dein_api_key_hier
```

Den Key erhältst du unter [console.anthropic.com](https://console.anthropic.com/).

---

## Nutzung

```bash
streamlit run main.py
```

1. **Tab „Eingabe“** — Gewicht, FTP/Max-Puls und Gym-Training eintragen, GPX hochladen  
2. **„Generiere Strategie“** klicken — Agenten analysieren Route und Muskelstatus  
3. **Tab „Deine Strategie“** — Tagesplan in drei Phasen ansehen  

Zum Testen kannst du `data/test_route.gpx` verwenden (Beispiel-Route **Kühtai**). Einen visuellen Durchlauf mit beiden Tabs findest du im [PDF in `docs/`](docs/AiFueling_Visual.pdf).

---

## Beispiel-Workflow

```
Gym gestern:  "Leg Day — Kniebeugen 5×5, schwere Ausfallschritte"
Route heute:  Kühtai · 39 km · 1.446 hm (data/test_route.gpx)
Ergebnis:     Puls-Limit unter Max-Puls · Fueling vor & während der Fahrt · Recovery-Plan
```

---

## Warum dieses Projekt?

Dieses Projekt demonstriert **AI Engineering** jenseits einfacher Chatbot-Integration:

1. **Tool Use** — LLM + deterministischer Python-Code für verlässliche Berechnungen  
2. **Multi-Agent-Orchestration** — Aufgaben in spezialisierte Agenten mit Kontext-Kette aufgeteilt  
3. **Domänenwissen in Software** — Sportwissenschaft (Ermüdung, Pacing, Fueling) als strukturiertes System  

---

## Roadmap (optional)

- [ ] FTP-Eingabe in Watt (zusätzlich zu Max-Puls)
- [ ] Nachweis, dass der Agent das Physik-Tool tatsächlich aufgerufen hat
- [ ] Export der Strategie als PDF oder Garmin-Notiz

---

## Autor

Portfolio-Projekt — AI Engineering & Data Science  
GitHub: [@manuelflunger](https://github.com/manuelflunger)

---

## Lizenz

Dieses Projekt ist für Portfolio-Zwecke erstellt. Nutzung und Weiterentwicklung auf Anfrage.
