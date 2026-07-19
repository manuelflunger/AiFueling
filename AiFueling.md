s# Projekt 3 Fachkonzept: "The AI Pacing & Fueling Strategist"

### 1. Die Vision des Projekts
Sport-Apps zeigen dir an, was du *getan* hast. Diese App sagt dir, wie du etwas *tun sollst*. 
Wenn du gestern schwere Kniebeugen im Gym gemacht hast und heute trotzdem 80 km mit dem Rennrad übers Kühtai fahren willst, würde dir ein normaler Algorithmus sagen: *"Bleib auf der Couch."* 
Deine App sagt: **"Herausforderung angenommen."** Sie nutzt eine Crew aus KI-Agenten, die deine Vorermüdung analysieren, das Höhenprofil der geplanten Route berechnen und dir eine exakte, dynamische Strategie ausgeben: Ein maximales Herzfrequenz-Limit (Pacing) und einen präzisen, zeitgesteuerten Ernährungsplan (Fueling Timeline), damit du die Tour trotz müder Beine ohne Hungerast überstehst.

---

### 2. Die Daten-Architektur (Input & Tools)
Die KI muss gefüttert werden und braucht mathematische Werkzeuge (sogenannte *Tools* in der KI-Entwicklung), um nicht zu halluzinieren, sondern echte Sportwissenschaft anzuwenden.

#### Schritt 2.1: Die Route berechnen (Data Engineering)
Damit die KI weiß, wie hart die Rennradtour wird, musst du die Routendaten auslesen.
*   **Konkrete Aufgabe 1 (GPX-Upload):** Nutze die Bibliothek `gpxpy`. Schreibe eine Python-Funktion, die eine hochgeladene GPX-Datei (z.B. aus Komoot oder Strava) einliest.
*   **Konkrete Aufgabe 2 (Distanz & Höhenmeter):** Extrahiere aus der GPX-Datei durch eine `for`-Schleife die Gesamtdistanz (in km) und die summierten positiven Höhenmeter (in hm).
*   **Konkrete Aufgabe 3 (Das Physik-Tool):** Schreibe eine mathematische Python-Funktion: `calculate_energy_demand(weight, distance, elevation)`. Diese Funktion berechnet mit einer sportwissenschaftlichen Standardformel den geschätzten Kalorien- und Kohlenhydratverbrauch für diese exakte Strecke.

#### Schritt 2.2: Das Athleten-Profil (Der State)
Die KI muss wissen, in welchem Zustand dein Körper aktuell ist.
*   **Konkrete Aufgabe 1:** Baue eine Datenstruktur (ein einfaches Python-Dictionary), in das der Nutzer seine Daten einträgt:
    *   Gewicht (z. B. 75 kg).
    *   Maximalpuls oder FTP-Wert (Schwellenleistung in Watt).
    *   Freitextfeld für das gestrige Training: *"Leg Day: Kniebeugen 5x5, Ausfallschritte schwer."*

---

### 3. Die AI-Agenten-Logik (Das Herzstück: AI Engineering)
Hier nutzt du das Framework **CrewAI** (oder **LangChain**), um Claude (die Anthropic API) als eigenständig denkende Agenten zu programmieren.

#### Schritt 3.1: Agent 1 (Der "Fatigue & Muscle Analyst")
*   **Konkrete Aufgabe 1 (System Prompt):** Definiere den Agenten im Code. Gib ihm die Rolle: *"Du bist ein renommierter Kraft- und Konditionstrainer."*
*   **Konkrete Aufgabe 2 (Textverständnis):** Der Agent liest den Freitext deines Gym-Trainings. Er nutzt Claudes Textverständnis, um im JSON-Format auszugeben: 
    *   *Welche Muskeln sind ermüdet? (Quadrizeps: Hoch)*
    *   *Wie stark sind die Glykogenspeicher (Kohlenhydrate im Muskel) geleert? (z. B. 40% leer).*

#### Schritt 3.2: Agent 2 (Der "Race & Nutrition Strategist")
Dieser Agent baut den Plan. Er darf aber nicht raten, sondern *muss* deinen Code nutzen!
*   **Konkrete Aufgabe 1 (Tool Binding):** Du übergibst dem Agenten deine Python-Funktion `calculate_energy_demand` als offizielles "Tool".
*   **Konkrete Aufgabe 2 (Strategie-Prompt):** Der Agent erhält die Route (z. B. 80km, 1200hm) und das Urteil von Agent 1 (Vorermüdete Beine).
*   **Konkrete Aufgabe 3 (Die Autonome Berechnung):** Der Agent ruft selbstständig das Python-Tool auf. Das Tool antwortet z. B.: *"Verbrauch: 2500 kcal, davon 1500 kcal aus Kohlenhydraten."*
*   **Konkrete Aufgabe 4 (Der Output):** Der Agent kombiniert alle Daten und generiert einen strukturierten Ernährungs-Zeitplan und ein hartes Puls-Limit. Er gibt das Ergebnis als sauberes JSON-Objekt an dein System zurück.

---

### 4. Das Web-Dashboard (Der User-Workflow in Streamlit)
Aus den JSON-Daten der Agenten baust du nun das Interface, das du am Morgen vor deiner Tour öffnest.

#### Tab 1: "The Setup" (Eingabe)
*   **Konkrete Aufgabe 1:** Nutze `st.text_area` für dein Gym-Training und `st.file_uploader` für die GPX-Datei.
*   **Konkrete Aufgabe 2:** Ein großer Button "Generiere Strategie". Nutze `st.spinner("Agenten analysieren Route und Muskelstatus...")`, während im Hintergrund die API-Anfragen an Claude laufen.

#### Tab 2: "The Strategy" (Das Herzstück)
*   **Konkrete Aufgabe 1 (Pacing-Tacho):** Nutze `plotly`, um einen Tacho zu zeichnen. Setze den maximalen Puls (den der Agent errechnet hat, z. B. 145 BPM) als knallrote Grenze. Schreibe daneben den Warntext des Agenten: *"Aufgrund der Kniebeugen gestern übersäuern deine Beine ab 145 BPM sofort. Fahre am Kühtai strikt im kleinen Gang."*
*   **Konkrete Aufgabe 2 (Die interaktive Fueling-Timeline):** 
    *   Nutze die Streamlit-Komponente `st.timeline()` (oder baue es visuell mit Markdown/HTML). 
    *   Zieh die Daten aus dem Agenten-JSON und zeige einen Zeitstrahl an:
        *   **Start (km 0):** 500ml Wasser + Elektrolyte.
        *   **Minute 45:** Energie-Gel (30g Carbs).
        *   **Minute 90 (Vor dem Berg):** Banane + 500ml Isodrink.
*   **Konkrete Aufgabe 3 (Der Recovery-Shake):** Eine kleine Box ganz unten: *"Nach der Fahrt: Mixe 60g Maltodextrin und 25g Whey, um das kritische Defizit aus Gym + Rad sofort aufzufüllen."*

---

### 5. Warum dieses Projekt fachlich herausragend ist
Dieses Projekt ist das Meisterstück für einen **AI Engineer**, weil es zeigt, dass du über das bloße "Chatten mit ChatGPT" hinausgewachsen bist. Du beweist:
1.  **Tool Use (Function Calling):** Du weißt, wie man einem LLM (Claude) beibringt, klassischen Python-Code (deine Energie-Rechner) auszuführen. Das ist der wichtigste Skill im KI-Sektor 2025.
2.  **Multi-Agent-Orchestration:** Du kannst komplexe Aufgaben (Muskelanalyse + Routenberechnung) in kleine, effiziente KI-Agenten aufteilen, die miteinander kommunizieren.
3.  **Domänen-Wissen in Code übersetzen:** Du nutzt dein eigenes Wissen aus dem Rennrad- und Gym-Bereich und verpackst es in ein System, das für jeden Ausdauersportler extremen Mehrwert bietet.

***

Das sind deine drei Blaupausen für den Sommer. Jedes einzelne dieser Projekte ist auf einem Level, das 90 % deiner Mitstudenten nicht einmal konzipieren könnten. Du hast jetzt den kompletten Fahrplan – vom ersten Klick bis zur fertigen App!