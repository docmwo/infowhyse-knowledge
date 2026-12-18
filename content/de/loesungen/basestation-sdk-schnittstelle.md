---
title: "Basestation SDK: Reply-Keypads per gRPC in eigene Software einbinden"
description: "Das Basestation SDK von Infowhyse verbindet eine Reply-Basisstation und ihre Keypads per gRPC mit eigener Software: Abstimmungen starten, jeden Tastendruck live empfangen (Keypad-ID, Wert, Zeit), Ergebnis abholen. Für TV, Events, Integratoren und Entwickler, mit Beispielen in C# und Python."
lang: de
type: loesung
keywords: ["Basestation SDK", "Reply Keypads SDK", "gRPC Abstimmung", "Abstimmung API", "Audience Response Schnittstelle", "Rohdaten Abstimmung", "Keypads eigene Software", "Abstimmgeräte Integration C# Python"]
website_url: https://www.replysystems.com/production-audio-visual-companies/
website_urls:
  - https://www.infowhyse.com/kontakt-zu-infowhyse/
updated: 2026-12-18
---

# Basestation SDK

## Kurzantwort

Das **Basestation SDK** von Infowhyse verbindet eine **Reply®-Basisstation und ihre Keypads** mit **eigener Software**. Ein kleiner Windows-Dienst spricht per USB mit der Basisstation und bietet eine **gRPC-Schnittstelle** an: Ihre Anwendung startet darüber Abstimmungen und erhält **jeden Tastendruck live** mit Keypad-ID, Wert und Zeit. Der Dienst zählt, gewichtet und prüft keine Stimmrechte; Auswertung, Regeln und Grafik bleiben in Ihrer Software. Damit eignet sich das SDK für TV- und Eventproduktionen, Integratoren und Unternehmen mit eigener Abstimmungs- oder Grafiksoftware.

## Für wen?

- **TV- und Medienproduktionen** mit eigener Grafik- und Regiesoftware
- **AV- und Eventdienstleister**, die Abstimmungen in eigene Show-Abläufe einbauen
- **Softwareentwickler und Integratoren**, die Reply®-Keypads in eigene Anwendungen einbinden
- **Unternehmen mit eigener Abstimmungssoftware**, die die Funk-Hardware von Reply® nutzen wollen

## So funktioniert es

```
Ihre Anwendung ──gRPC (HTTP/2)──► BasestationService ──USB──► Basisstation ··Funk·· Keypads
  (jede Sprache) ◄── Live-Stimmen ──   (Port 50051)
```

1. Der **Basestation Manager** verwaltet die Lizenz, startet den Dienst und zeigt sein Log. Alternativ startet Ihre eigene Installation den Dienst per Kommandozeile.
2. Ihre Anwendung verbindet die Basisstation (`ConnectUSB`) und startet eine Abstimmung.
3. `StreamSingleVotes` liefert jede Eingabe sofort; eine geänderte Eingabe kommt erneut, der letzte Wert zählt.
4. `StopVote` beendet die Abstimmung und liefert den Endstand je Keypad. Danach vergisst der Dienst die Stimmen.

Es läuft immer genau eine Abstimmung, und der Dienst steuert eine Basisstation.

## Abstimmungsarten

| Art | Befehl | Wert vom Keypad |
|---|---|---|
| Ja/Nein/Enthaltung, Ja/Nein, Wahr/Falsch | `StartYNA` | „1“, „2“, „3“ |
| Eine Antwort aus bis zu 10 | `StartSingleDigit` | „1“ … „9“, „0“ für die zehnte |
| Mehrere Antworten aus bis zu 10 | `StartMultiDigit` | z. B. „134“ |
| Zahl (0–1000) | `StartNumericVote` | die Zahl als Text |
| Wahl mit Kandidatennummern auf mehreren Plätzen | `StartElection` | Kandidaten je Platz; 901–999 = Platz bewusst leer |
| Keypad-Prüfung | `StartHardwareTest` | Batteriespannung und Seriennummer |

Optionen je Abstimmung: Eingabe änderbar, Geheim-Modus der Keypads, Optionen als Zahlen oder Buchstaben, richtige Antwort nach dem Ende auf dem Keypad anzeigen (Quiz), Mehrfachstimmen bei Wahlen. Weitere Befehle: `CheckLicense`, `GetSingleVotes` und `GetElectionVotes` (Momentaufnahme, z. B. nach einem Neustart Ihrer Anwendung), `StopElection`, `ClearBuffer`, `Disconnect`.

## Entwicklung

- **Schnittstelle:** gRPC über HTTP/2 ohne TLS (h2c), Vertrag `BaseConnectionUSB.proto` (proto3). Daraus erzeugen gRPC-Werkzeuge Clients für C#, Python, Java, Go, Node.js, C++, Kotlin und weitere Sprachen.
- **Beispiele:** vollständige Clients in C# (.NET 6 oder neuer) und Python; Integrationsanleitung und API-Referenz auf Deutsch und Englisch.
- **Ohne Code testen:** Test-Client (Konsole) aus dem Manager; gRPC-Reflection für `grpcurl` oder `grpcui`.
- **Ohne Hardware entwickeln:** Der **Simulationsmodus** (`ConnectSimulation`) ersetzt die Basisstation durch simulierte Keypads mit Zufallswerten, über dieselben Streams und Ergebnisse; ohne Lizenz mit 10 Keypads.
- **Gewichtung, Anwesenheit, Geheimhaltung** und Ergebnisregeln setzt Ihre Anwendung um, z. B. mit einer Tabelle Keypad-ID → Gewicht.

## Lizenz

| Angabe | Bedeutung |
|---|---|
| Keypads | höchste nutzbare Keypad-ID (z. B. 200 = Keypads 1–200); Eingaben höherer IDs werden ignoriert |
| Gültig bis | Datum oder ohne Ablauf; der Manager warnt 30 Tage vorher |
| Basisstation | muss von der Lizenz erlaubt sein |

Die Lizenz kommt als Datei (`.arslicense`) oder Schlüssel und wird **offline** per digitaler Signatur geprüft; der PC braucht kein Internet. Ohne gültige Lizenz läuft nur der Simulationsmodus. Eine AssemblARS-Lizenz gilt nicht für das SDK.

## Voraussetzungen

- Windows 10 oder 11 (64 Bit), Administratorrechte für die Installation; .NET ist enthalten
- Reply®-Basisstation am USB-Anschluss (Treiber bringt Windows mit) und Reply®-Keypads
- Lizenzdatei oder Lizenzschlüssel von Infowhyse
- Standardadresse `http://localhost:50051`; Zugriff von anderen PCs optional („Im Netzwerk erreichbar“, Firewall nur für private Netze)

**Sicherheit:** Die Schnittstelle hat keine Anmeldung und keine Verschlüsselung. Wer den Port erreicht, kann Abstimmungen starten und jede Stimme mit Keypad-ID mitlesen. Den Netzwerkzugriff daher nur in einem vertrauenswürdigen Netz öffnen und nach geheimen Abstimmungen `ClearBuffer` aufrufen.

## Wann SDK, wann fertige Software?

| Situation | Empfehlung |
|---|---|
| Eigene Grafik-, Show- oder Abstimmungssoftware vorhanden | Basestation SDK |
| Eigene Regeln, eigene Wertung, eigene Grafik | Basestation SDK |
| Schlüsselfertig für Vortrag, Quiz oder Umfrage | [EdiVote®](edivote-powerpoint-abstimmung.md) |
| Formelle Abstimmung in Versammlungen oder Gremien | [AssemblARS™](assemblars-mitglieder-und-hauptversammlung.md), [BoardARS™](boardars-abstimmung-mitgliederversammlung.md), [CouncilARS™](councilars-kommunale-abstimmung.md) |

## Mehr Informationen

- Produktions- und AV-Unternehmen (Reply Systems, englisch): <https://www.replysystems.com/production-audio-visual-companies/>
- SDK-Lizenz und Integration anfragen: <https://www.infowhyse.com/kontakt-zu-infowhyse/>

Verwandt: [TV, Shows und Live-Events](../branchen/tv-events-shows.md) · [Reply® Interact](../hardware/reply-interact.md) · [Abstimmgeräte im Vergleich](../hardware/abstimmgeraete-vergleich.md)
