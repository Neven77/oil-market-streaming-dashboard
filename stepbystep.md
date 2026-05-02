# Streamlit App testen (Anfänger-Guide)

Diese Anleitung führt dich Schritt für Schritt durch Setup, Start und einen einfachen Funktionstest.

## 1. Projektordner prüfen

Bevor du startest, prüfst du zuerst, ob dein Terminal im richtigen Ordner geöffnet ist.

Stelle sicher, dass dein Terminal im Projektordner ist:

```powershell
Get-Location
```

Der Pfad sollte auf den Ordner oil-market-streaming-dashboard zeigen.

## 2. Virtuelle Umgebung erstellen

Damit dein Projekt sauber getrennte Python-Pakete nutzt, erstellst du eine virtuelle Umgebung.

```powershell
python -m venv .venv
```

## 3. Virtuelle Umgebung aktivieren

Erst nach der Aktivierung werden Installationen in genau diese Umgebung geschrieben.

```powershell
.venv\Scripts\Activate.ps1
```

Falls eine Policy-Fehlermeldung kommt:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 4. Abhaengigkeiten installieren

Jetzt installierst du alle benötigten Pakete aus der requirements.txt.

```powershell
pip install -r requirements.txt
```

## 5. App starten

Mit diesem Befehl startest du die Streamlit-Anwendung lokal auf deinem Rechner.

```powershell
streamlit run app.py
```

Danach im Browser öffnen:

http://localhost:8501

## 6. Mini-Testplan (manuell)

Prüfe kurz diese Punkte:

1. App startet ohne Fehlermeldung.
2. Datumsbereich in der Sidebar ändern -> Charts aktualisieren sich.
3. Oil Benchmark zwischen Brent und WTI wechseln -> Kennzahlen und Kurven verändern sich.
4. Normalisierung an/aus -> Hauptchart reagiert sichtbar.
5. Lag-Slider bewegen -> Lag-Chart und Best-Lag-Wert aendern sich.
6. Rolling Correlation aktivieren -> Chart erscheint und reagiert auf Fenstergrösse.
7. Data Preview zeigt reale Zeilen statt leerer Tabelle.

## 7. Häufige Fehler und schnelle Lösung

Wenn etwas nicht sofort klappt, helfen dir diese schnellen Checks:

- Fehlende Pakete/ImportError:

```powershell
pip install -r requirements.txt
```

- Streamlit nicht gefunden:

```powershell
python -m streamlit run app.py
```

- Keine Daten (API/Netzwerk):
  - Internetverbindung prüfen
  - Datum auf 1-3 Jahre begrenzen
  - App neu starten

## Hinweis zu `pip freeze`

Nutze `pip freeze > requirements.txt` nur bewusst.
Dieser Befehl überschreibt deine bestehende requirements.txt und schreibt oft viele unnötige Pakete hinein.