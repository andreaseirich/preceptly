# Product Requirements Document — Preceptly

**Stand:** 16.11.2026 — beschreibt, was live ist. Geplantes steht ausdrücklich als „geplant".

## Produktvision

Preceptly ist die Verwaltungsplattform für selbständige Nachhilfelehrer. Sie
nimmt ihnen die Verwaltung ab — Termine, Verträge, Rechnungen, Einnahmen — und
gibt Schülern und Eltern einen eigenen Zugang, über den sie Termine sehen,
buchen und mit dem Tutor schreiben können.

Ziel: zwei bis drei Stunden Verwaltung pro Woche einsparen, ohne dass ein Tutor
ein allgemeines CRM oder mehrere Werkzeuge zusammenstecken muss.

## Zielgruppen

1. **Tutoren** — selbständig, allein oder über Institute tätig
2. **Schüler** — über das Portal: Stunden, Hausaufgaben, Buchung, Nachrichten
3. **Eltern** — über das Portal: Überblick über ein oder mehrere Kinder
4. **Betreiber** — Moderation von Bewertungen, Zugriffsstatistik

## Kernfunktionen (live)

### Schüler und Verträge
- Schüler sind **Verträge** (`contracts.Contract`): Stundensatz, Laufzeit, Fächer, Kontakt- und Elterndaten
- Institute als Auftraggeber, auch mit abweichendem Rechnungsempfänger
- Verträge aktiv/inaktiv schalten, Familien verknüpfen
- Dokumente je Schüler (mit Prüfung des Dateiinhalts)

### Stunden und Kalender
- Einzelstunden anlegen, verschieben, absagen; Monats- und Wochenansicht
- **Serientermine** mit Massenbearbeitung und Ende nach Vertragslaufzeit
- **Konfliktprüfung**: Überschneidungen, Fahrzeiten, Sperrzeiten
- **Sperrzeiten** (Urlaub, private Termine)
- Buchung durch Schüler läuft über das **Portal** (siehe unten). Die frühere öffentliche Buchungsseite ist seit 24.09.2026 entfernt.
- **iCloud-Kalender-Sync** (CalDAV): zukünftige Stunden werden übertragen, vergangene entfernt; Konflikte sichtbar
- **Kalender per Adresse** (Google): die „geheime Adresse im iCal-Format“ als Quelle für Blockzeiten, nur lesend, nur Titel und Zeit; eigene Preceptly-Termine im Kalender werden mit den echten Stunden verglichen (Abweichungen und fehlende Stunden werden gemeldet, nichts wird geändert)
- **Kalender-Abo** für Tutoren: geheimer Link (iCal-Feed), den Google Kalender, iCloud oder Outlook abonnieren; Titel standardmäßig „Nachhilfe“ ohne Schülername
- Beides: `docs/features/feat-kalender-adresse-und-abo.md`; die Kalender-Karte ist auf allen Geräten sichtbar

### Abrechnung und Einnahmen
- Rechnungen aus gehaltenen Stunden, als PDF; Status offen/versendet/bezahlt
- Einnahmenübersicht nach bezahlten **Einheiten** je Monat
- Ausgaben, EÜR-Export, Steuerjahr-Übersicht, Berichte

### Portal für Schüler und Eltern
- Eigener Login, Aktivierung per E-Mail-Einladung, Passwort zurücksetzen
- Kommende und vergangene Stunden, Hausaufgaben, Fortschrittsnotizen
- Stunden buchen, verschieben, absagen; Serien verwalten
- Nachrichten mit dem Tutor
- Kalenderfeed (iCal) mit erneuerbarem Link
- Push-Benachrichtigungen, als App installierbar (PWA)
- Details: `docs/features/feat-portal.md`

### Listen (Schüler, Rechnungen, Stunden, Serien, Ausgaben)
- Jede Liste erreicht alle Einträge über Seiten (20 bzw. 50 je Seite), mit "Einträge 21–40 von 45"
- Sortieren nach Spalten, Suchen und Filtern; Filter und Sortierung bleiben beim Blättern erhalten
- Der Statusfilter bei Rechnungen bleibt ein Pro-Merkmal
- Details: `docs/features/feat-listen-seiten-sortieren-filtern.md`

### Video-Meetings
- Meeting-Raum je Stunde, direkt im Browser (WebRTC)
- Eigener TURN- und STUN-Server (coturn bei Hetzner) für Verbindungen hinter NAT, Zugangsdaten nur 8 Stunden gültig; keine IP-Adresse geht an Google
- Dokumente im Raum teilen, PDF-Anzeige mit selbst ausgeliefertem pdf.js
- Es wird nichts aufgezeichnet
- Auf dem Handy pausiert ein Browser die Seite, sobald man in eine andere App wechselt (Mikrofon und Verbindung ruhen). Bei der Rückkehr verbindet sich der Raum sofort neu, holt das Mikrofon bei Bedarf neu und hält den Bildschirm wach; die Lobby weist darauf hin
- Details: `docs/features/feat-meeting-reparatur.md`, `docs/features/feat-meeting-radierer-und-hintergrund.md`

### KI-Unterrichtsplanung
- Unterrichtsplan für eine Stunde erzeugen, neu erzeugen, speichern
- Zusätzlicher Kontext als Text oder PDF
- Gespeicherte Personenfelder werden nicht an das Modell gesendet; in Freitext und PDF werden Namen, Kontaktdaten und weitere erkennbare Angaben nach Möglichkeit maskiert (keine Anonymisierung); eigene Eingaben verlangen eine Bestätigung
- Warnhinweise an den Eingabefeldern und Informationsseite `/ai-data/`
- Sprachmodell selbst gehostet (über Tailscale), ohne Schlüssel Mock-Modus

### Konto, Recht und Betrieb
- Beim Abo-Abschluss wird die Zustimmung zum vorzeitigen Leistungsbeginn (Widerrufsverzicht) mit Zeitpunkt gespeichert
- Rechtstexte über e-Recht24, Widerrufs-Button, AVV mit Zustimmung
- Zweisprachig (Deutsch/Englisch)
- Demo-Konten zum Ausprobieren

## Tarife

| Tarif | Umfang |
|---|---|
| **Free** | Stunden, Kalender, Konflikte, Rechnungen — für Konten ab dem 02.07.2026 ein Hinweis auf die bezahlten Tarife beim Anlegen des 6. Schülervertrags und der 9. Rechnung eines Kalendermonats (gespeichert wird trotzdem; gezählt werden Verträge, nicht verschiedene Personen, beendete eingeschlossen). Keine Dokumente, keine Portal-Buchung |
| **Starter** | + Serientermine, Sperrzeiten, Statusfilter der Rechnungsliste, Schüler-Portal; **höchstens 3 Dokumente je Schüler**, **höchstens 3 Portal-Buchungen je Monat** (nur Einzeltermine) |
| **Pro** | + unbegrenzte Dokumente, unbegrenzte Portal-Buchungen und **Serien im Portal**, Familien-Zugang (mehrere Kinder an einem Konto), Meeting-Räume, KI-Unterrichtspläne, EÜR-Export, Berichte |
| **Business** | alles aus Pro, dazu bevorzugter Support und früher Zugang zu neuen Funktionen |

Abos laufen über Stripe Checkout, Verwaltung über das Stripe-Kundenportal.
Maßgeblich ist `backend/apps/core/feature_flags.py`.

**Was der Code durchsetzt (Stand 24.09.2026):**

| Grenze | Wo |
|---|---|
| Free: Hinweis beim 6. Schülervertrag / bei der 9. Rechnung im Kalendermonat (Konten ab 02.07.2026), kein Sperren; gezählt werden alle Verträge (auch beendete) und alle im Monat angelegten Rechnungen | `students/views.py`, `billing/views.py` |
| Dokumente: Free keine, Starter 3 je Schüler — beim Tutor und im Portal | `document_limit_reached()` |
| Portal-Buchungen: Free keine, Starter 3 je Tutor und Kalendermonat, gezählt nach Anlagedatum | `portal_booking_limit_reached()` |
| Serien im Portal selbst anlegen: erst ab Pro | `Feature.FEATURE_PORTAL_RECURRING` |
| KI-Pläne, Berichte, Statusfilter der Rechnungsliste („Billing Pro"; eigene Rechnungsnummern gibt es seit 28.09.2026 in allen Tarifen) | `user_has_feature()` in den jeweiligen Views |
| Sperrzeiten anlegen/ändern (Starter) | `BlockedTimeCreateView`, `BlockedTimeUpdateView` |
| Serien anlegen/ändern/fortschreiben, auch über das Stunden-Formular (Starter) | Serien-Views, `SessionForm.series_locked` |
| Portal-Einladungen (Starter) | `PortalInviteView`, `PortalInviteResendView` |
| Familien-Zugang: mehrere Kinder an einem Portal-Konto (Pro) | `FamilyLinkView`, Einladung an vorhandene E-Mail |
| Meeting-Raum öffnen (Pro) | `StartMeetingView` |

Seit 25.09.2026 setzt der Code **alle** Tarif-Zuordnungen der Preisseite durch.
Gemeinsamer Baustein: `apps/core/tier_gate.py`; für Vorlagen der
Context-Processor `plan_features` (`{% if plan.meetings %}` usw.).

**Regel für gesperrte Funktionen:** Neues anlegen und Ändern erst ab dem Tarif.
Ansehen, Absagen und Löschen bleiben immer möglich, bestehende Portal-Konten
bleiben aktiv und können sich weiter anmelden. Läuft ein Abo aus, verlieren
Schüler und Eltern also nicht, was schon da ist — sie können nur nichts Neues
buchen oder hochladen.

**Familien-Zugang (Pro):** Es gibt keine getrennten Eltern-Konten — ein
Portal-Konto gehört zu einem Vertrag, und Eltern nutzen ab Starter das Konto
ihres Kindes. Pro erlaubt zusätzlich, mehrere Kinder an ein Konto zu hängen;
dann zeigt das Portal die Familien-Übersicht. Im Starter-Tarif braucht jedes
Kind eine eigene E-Mail-Adresse. Auf der Preisseite hieß das bis 25.09.2026
„Elternportal" und klang, als hätten Eltern bei Starter keinen Zugang.

**Ausnahme:** Der iCloud-Kalender-Sync legt weiterhin Sperrzeiten an, auch im
Free-Tarif — er spiegelt Termine aus dem Kalender, damit nichts doppelt gebucht
wird. Gesperrt ist nur das eigene Anlegen über die Oberfläche. Dasselbe gilt für den Import per Kalenderadresse (Google).

**Wichtig:** Stripe rechnet nur die Abos der Tutoren ab. Zahlungen der Schüler
an den Tutor laufen außerhalb von Preceptly; Preceptly erstellt die Rechnung
und hält den Zahlungsstatus fest.

## Nicht im Scope

- Native Mobile-App — stattdessen responsive Web und PWA
- Lernmanagementsystem (Kurse, Aufgaben einreichen, Noten)
- Aufzeichnung von Video-Meetings
- Zahlungsabwicklung zwischen Schülern und Tutoren
- Echtzeit-Unterrichtsmetriken

## Erfolgsmetriken

- Tutor-Onboarding < 5 Min
- 95 % Verfügbarkeit
- Abrechnungsgenauigkeit 99,9 %
- NPS > 60

## Technik

Siehe `CLAUDE.md` (Stack, Struktur, Konventionen) und `docs/ARCHITECTURE.md`.
