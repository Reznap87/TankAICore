TANKAI – VERBINDLICHER MASTERPLAN

Version: 5.7.54
Projektlinie: TankAI Web → TankAI Core → TankAI-Modellfamilie → TankBot/TankStation
Statusdatum: 24. Oktober 2026
Leitentscheidung: Webprodukt zuerst, eigener Modellstack schrittweise, jede Überlegenheit messbar

Ergänzung vom 28. Oktober 2026: Der normale HTTP-Chatpfad sperrt reale und
gemischte Modellpaare ohne angehängten gemeinsamen Besitzerpilot vor dem ersten
Modellaufruf mit HTTP 503. Damit ist der bislang ungeschützte Legacy-Ausweichweg
im Webserver geschlossen. Anmeldung und vorhandene Verläufe bleiben lesbar.
Vier zunächst fehlschlagende Regressionen und die bestehenden Besitzer-/Quellen-
Prüfungen belegen die Änderung lokal ohne Anbieteraufrufe. Konfiguration,
Installation, Linux-CI, reale Tarif-/Zählerfreigabe und öffentliche dauerhafte
Workspace-/Budget-Speicherung bleiben gesondert nachzuweisen. Details:
`docs/REQUIRED_WEB_BUDGET.md`. Kein automatischer Merge oder Deploy.

0. Verifizierter Projektstand und Ausführungsvertrag am 24. Oktober 2026

5.7.54: Die gemeinsame monetäre Reservierung aus 0.11.7 erhält ein separat
prüfbares SQLite-Fundament auf main-Ausgangsstand
`b9eb349363889efe90e84460258ee19f0892b003` (übernommene Review-Korrekturen #100).
Auftrags-, Tages- und Gesamtgrenzen gelten über mehrere lokale Prozesse; offene
Reservierungen bleiben nach Neustart erhalten. Wiederholte Versuch-IDs erlauben
keinen zweiten Versand. Ein Schemafilter-Fehler aus der privaten Vorarbeit wurde
mit fünf zunächst fehlschlagenden Manipulationstests reproduziert und korrigiert.
Vertrag, Prüfablauf und Grenzen: `docs/MONETARY_RESERVATIONS.md`.
Erweiterung vom 25. Oktober 2026: Eine programmatische Opt-in-Anbindung an den
Provider-Versand schützt die bestehenden OpenAI-/Anthropic-Textadapter. Der
vollständige Request wird vor dem SDK-Versuch eingefroren und konservativ
bepreist; erst die dauerhaft bestätigte Reservierung erlaubt den Versand.
SDK-/Transport-Retries, Redirects und Umgebungsproxies sind im geschützten Pfad
deaktiviert. Echte SDKs werden mit lokal abgefangenem HTTP geprüft. Die
Nachprüfung vom 26. Oktober 2026 sperrt außerdem einen Versand, wenn während der
letzten Berechtigungsprüfung nach dem Reservierungs-Commit Auftrag, Pilot oder
Tarif ablaufen. Unmittelbar vor dem SDK-Aufruf werden Tarif und dauerhafter
Reservierungs-/Auftragszustand erneut geprüft; auch inzwischen bestätigte
Auftragsabschlüsse oder Preissperren stoppen den Versand. Eine späte Ablehnung
erhält die volle Geldreservierung und erlaubt keinen automatischen Neuversuch.
Der geschützte Antwortpfad begrenzt außerdem den HTTP-Body vor dem SDK-JSON-Parser
auf 256.000 Bytes und den zurückgegebenen Text auf 128.000 UTF-8-Bytes. Gezählt
wird der gelesene Stream unabhängig von einer fehlenden oder falschen Längenangabe;
überzählige Daten sowie komprimierte Inhalts- oder Transferkodierungen werden vor
der Weiterverarbeitung abgewiesen und der Stream geschlossen. Gewöhnliches
HTTP-Chunking bleibt erlaubt und wird anhand der gelieferten Body-Bytes gezählt.
Geldreservierung und Auftragsstopp bleiben
auch nach einem Antwortlimit-Fehler über Anwendungsneustarts erhalten. Diese
Byte-Grenzen ersetzen keinen Nachweis tatsächlich berechneter Anbietertokens.
Die explizite Besitzer-Zulassung bindet diesen Pfad an aktuelle Sessions,
Besitzerrolle, Mandant und freigegebene Arbeitsräume. Nach unsicheren Ausgängen
oder Prozessabbruch bleibt der dauerhafte Auftragsplatz belegt; neue HTTP-Jobs
umgehen ihn auch nach Neustart nicht. Zusätzliche Memory-Modellaufbereitung
bleibt mit Nachweis ausstehend, der vollständige Lauf wird gespeichert.
Die öffentliche Standardkonfiguration aktiviert diesen Pfad nicht. Belegte
reale Tarife/Tokenzähler, freigegebene Quellen, geprüfte Wiederaufnahme,
Cloudflare-übergreifende Speicherkoordination und die konkrete Pilotfreigabe
bleiben offene Gates. Vertrag: `docs/OWNER_PILOT_ADMISSION.md`.
Ein begrenzter Prüfbaustein für Quellenfreigaben validiert nun
unveränderliche Text-Snapshots, Inhalts-/Dateiprüfsummen sowie Besitzer-,
Mandanten-, Arbeitsraum- und Zeitbindung. Die explizite Chat-/Core-Anbindung
dieser Freigaben ist implementiert und lokal ohne externe Aufrufe geprüft.
Fehlende oder abgelaufene Freigaben sperren den Besitzerpilot; jede Planrolle
nutzt nur diese Texte. Beide unabhängigen Ergebnisprüfungen erhalten die
Quellentexte, unbekannte oder fehlende Quellen-IDs sperren die Freigabe.
Externe Suche, zusätzliche Tools und ungeprüfter alter Quellenkontext bleiben
im Quellenmodus aus. Quellenprompts unterliegen denselben Geld-/Request-Grenzen.
Die öffentliche Standardkonfiguration aktiviert auch diesen Pfad nicht.
Prüfsummen belegen Textidentität, nicht Wahrheit oder Aktualität; semantische
Richtigkeit und echte Pilot-/Restore-Nachweise bleiben separat zu prüfen.
Vertrag und Grenze: `docs/SOURCE_GRANTS.md`.
Die Geldbuchhaltung besitzt jetzt zusätzlich einen begrenzten lokalen
Snapshot-/Restore-Baustein mit WAL-Erfassung. Wiederherstellung in eine neue
isolierte Datei erhält offene Reservierungen, aktive Auftragsplätze, Quoten,
Preissperren und beobachtete Zeitgrenzen. Bestehende Dateien und SQLite-
Begleitdateien werden nicht ersetzt. Ein frischer Prozess und die HTTP-
Besitzerzulassung bleiben bei unklaren restaurierten Aufträgen gesperrt.
Das Geldbuch akzeptiert außerdem keine Hardlink-Aliase: Vor dem Öffnen, vor jeder
Transaktion und beim Restore muss die SQLite-Datei genau einen Dateinamen besitzen,
damit abweichende WAL-/Journal-Pfade die gemeinsame Schreibsperre nicht umgehen.
Ergänzung vom 27. Oktober 2026: Nach Erwerb der SQLite-Schreibsperre und vor
jedem Commit werden Dateityp, Identität, Größe und Linkanzahl erneut geprüft.
Während der Sperrwartezeit oder der Transaktion entstandene Aliase brechen den
Vorgang ab; eine bereits bestätigte Geldreservierung bleibt bei einem gesperrten
Versand erhalten. Acht gezielt zunächst fehlschlagende Regressionen prüfen
Öffnen, Rollback und beide Adapter ohne tatsächlichen Anbieteraufruf.
Dies ersetzt keinen Betriebssystemschutz gegen spätere Dateimanipulation.
Auch die erstmalige Anlage des Geldbuchs weist vorhandene SQLite-Begleitdateien
(-wal/-shm/-journal), Verzeichnisse und verwaiste Symlinks zurück, bevor SQLite
den neuen Pfad öffnet. Ein zweiter Abgleich nach exklusiver Dateianlage erkennt
zwischenzeitlich erschienene Begleitdateien; die leere Diagnose-Datei bleibt
erhalten. Sechs zunächst fehlschlagende Fälle belegten die fehlende Sperre;
zusätzliche Verzeichnis-/Symlink-Tests und Restore-Regressionen prüfen den
gemeinsamen Schutz gegen unbeabsichtigtes Ersetzen alter Wiederherstellungsdaten.
Der rohe Snapshot-Baustein allein ist kein produktiver Gesamtrestore, keine Verschlüsselung und kein Schutz
gegen das absichtliche Zurückspielen alter Abbilder. Koordinierte Arbeitsraum-/
Kontodaten, externer Aktualitätsnachweis und Host-Abnahme bleiben offen.
Vertrag: `docs/BUDGET_SNAPSHOTS.md`.
Ein optionaler Betreiber-Wrapper verschlüsselt jetzt die gespeicherte
Geldbuch-Sicherung mit AES-256-GCM und prüft die zurückgelesene Datei. Schlüssel,
Dateipin und vollständige Budgetpolitik müssen unabhängig freigegeben sein;
Manipulationen oder abweichende Schlüssel/Politik sperren die Wiederherstellung.
Die Standardanwendung lädt diesen Wrapper nicht. Die Konten-/CSV-Vorarbeit in
PR #102 bleibt getrennt und unverändert; ein konsistenter gemeinsamer Stand aller
Konten-/Arbeitsraum-/Quellen-/Budgetdaten ist damit noch nicht nachgewiesen.
Erweiterung vom 26. Oktober 2026: Erfolgreiche Geldbuch-Sicherungen und neue
Restore-Dateien verlangen unter POSIX zusätzlich dauerhaft geschriebene
Verzeichniseinträge; ein bloßes Datei-`fsync` reicht für das Erfolgs-Receipt nicht.
Auch die erstmalige Anlage des aktiven Geldbuchs bestätigt Erfolg erst nach
Synchronisation seines Verzeichniseintrags; damit kann ein bestätigter
Schutzspeicher nicht allein wegen noch flüchtiger Verzeichnismetadaten fehlen.
Verschlüsselte Geldbuch-Sicherungen müssen unter POSIX außerdem genau einen
Dateinamen besitzen. Hardlink-Aliase und Änderungen der Linkanzahl während des
Lesens werden abgewiesen, damit der unabhängig gepinnte Betreiberpfad eindeutig
an das geprüfte Artefakt gebunden bleibt.
Windows-Verzeichnismetadaten und reale Host-Stromausfälle bleiben Betreiberpflicht.
Vertrag: `docs/ENCRYPTED_BUDGET_BACKUP.md`.
Ein zusätzlicher künstlicher Kalt-Restore-Probelauf erfasst jetzt Konten,
zwei getrennte Arbeitsräume mit Verlauf/Memory/Vektoren/Cold-Archive,
Quellenfreigabe und Geldbuch gemeinsam. Der Writer beendet sich vor der
Aufnahme; nach Entfernen der künstlichen Originaldaten prüfen zwei neue
Prozesse Anmeldung, Trennung, Daten und unveränderte Kosten-/Wiederholsperren.
Der Ablauf aktiviert keinen Produkt-Backupdienst und übernimmt PR #102 nicht.
Vertrag und ausdrücklich verbleibende Host-/Drain-Gates:
`docs/COLD_RECOVERY_DRILL.md`.
Issue #25 bleibt offen; PR #84 und #96 bleiben getrennt. Der bereits erfolgreiche
Deployment-Lauf 40092122086 veröffentlichte b9eb349, nicht dieses neue Inkrement.

5.7.53: Der Restore-Vertrag akzeptiert erforderliche Auth-Objekte nur noch als
gewöhnliche SQLite-Tabellen und weist Trigger auf diesen Tabellen zurück. Views mit
passenden Spalten oder nachgelagerte Trigger können damit keine Kontodatenbank ersetzen
und spätere Auth-Schreibzugriffe beeinflussen. Ausgangsstand:
cea6f42965bc10f3a39090794c5552ff34161057,
Tree 32fc47a9656c3df39f1d3e16e2ec29d45ea4d3d0; main-CI #198 erfolgreich.
Die Entwurfs-PRs #84 und #96 sowie Issue #25 bleiben getrennt offen. Keine
Produktions-, Provider-, Secret-, Berechtigungs- oder Abrechnungsänderung.

5.7.52: Der Restore-Vertrag des Kontospeichers prüft zusätzlich die für das
aktuelle Auth-Schema erforderlichen Spalten und sämtliche SQLite-Fremdschlüssel.
Ein Abbild mit bloß passenden Tabellennamen oder gebrochenen Beziehungen ersetzt
die bestehende lokale Kontodatenbank nicht. Ausgangsstand:
6ec668ef96bce5098811342e618f50fd3654809b,
Tree 8c410866c47ab42df6e46fb83db8147db910b1e2; main-CI #186 erfolgreich.
Die Entwurfs-PRs #84 und #96 sowie Issue #25 bleiben getrennt offen. Keine
Produktions-, Provider-, Secret-, Berechtigungs- oder Abrechnungsänderung.

5.7.51: Die Wiederherstellung des dauerhaften Kontospeichers akzeptiert nicht mehr
jedes technisch intakte SQLite-Abbild. Vor dem atomaren Austausch müssen der
TankAI-Tabellenvertrag und die aktuelle Auth-Schemaversion vollständig passen;
fremde oder inkompatible Datenbanken lassen den bestehenden lokalen Kontostand
unverändert. Ausgangsstand: 5e51377259ea5e0281607f7f1a7ce6592353543e,
Tree 1a75c2c10666cc8d3ef8f262d44e17111f69b48d; main-CI #183 erfolgreich.
Die Entwurfs-PRs #84 und #96 sowie Issue #25 bleiben getrennt offen. Keine
Produktions-, Provider-, Secret-, Berechtigungs- oder Abrechnungsänderung.

5.7.50: Abgeschlossene Human-Reviews benötigen einen expliziten Zeitzonenbezug.
Receipts normalisieren gültige Prüfzeitpunkte auf UTC, ohne Serverzeitzonen anzunehmen.
Ausgangsstand: 7e0e908afc5d6c98e930fd9f2ad0317ffdca4a27,
Tree 2b4dd7d79eb65e175b81b81ab30d401365cf1748; main-CI #170 erfolgreich.
Keine neue Qualitätsfreigabe; PR #84 und Produktion bleiben unangetastet.

5.7.49: Bewertungs-JSON weist doppelte Objektschlüssel auf allen Ebenen zurück,
statt widersprüchliche Felder stillschweigend durch den letzten Wert zu ersetzen.
Korpus, Baseline, Candidate und Human-Review nutzen dieselbe strikte Einleseprüfung.
Ausgangsstand: e943e61a4ac8b1778f17798b68414656f093cf33,
Tree 65c5d18e792592df15923fc3e8a21a7b73728a11; main-CI #168 erfolgreich.
Keine Qualitäts- oder Pilotfreigabe; PR #84 und Produktion bleiben unangetastet.

5.7.48: Candidate-Receipts schlüsseln die effektiven Kriterienurteile je Fall auf.
Ungeprüfte Human-Kriterien sind explizit markiert. Keine Ausgaben oder Dokumentinhalte
werden hinzugefügt; Gesamtscore und Pilotregeln bleiben unverändert.
Ausgangsstand: b311abe08bed5cc644798052faf843d0eb136ab0,
Tree 2ed7a88ce8dc9e8c6ae8d50cd0d39475c8c0b45d; main-CI #166 erfolgreich.
Nächster P2-Schritt bleibt ein fachlich erfolgreicher Candidate. PR #84 bleibt unangetastet.

5.7.47: Review-Vorlagen werden exklusiv neu angelegt. Vorhandene Dateien und Symlinks
werden abgewiesen, damit ausgefüllte Bewertungen beim erneuten Export erhalten bleiben.
Ausgangsstand: 317883fa39819c813e292700f6015b456c867084,
Tree 52816715c6979b09893ebab21a4280cae928fdeb; main-CI #164 erfolgreich.
Keine neue Qualitätsfreigabe, kein Human-Review durchgeführt. PR #84 bleibt unangetastet.

5.7.46: Prüferkennungen werden vor der Selbstprüfungs-Sperre mit strip/casefold
verglichen; reine Leerzeichen sind ungültig. Keine Identitätsverifikation oder neue
Qualitätsfreigabe. Ausgangsstand: cb851b63e6afccd504eba1b2e64a11a728ccba7f,
Tree 28a7a37c8c3e535533efdd5a224a1193ea4f876f; main-CI #162 erfolgreich.
Die folgenden 5.7.45-Receipts bleiben historisch gebunden. PR #84 bleibt unangetastet.

Dieser Abschnitt ist der aktuelle Reality Contract und damit die alleinige aktuelle
Statusquelle dieses Dokuments. Die historischen Produkt-, Release- und Entwicklungsabschnitte
ab Abschnitt 1 bleiben als Entwicklungsnachweis unverändert erhalten. Historische Statussätze
sind keine aktuelleren Behauptungen als dieser Reality Contract.

Der Reality Contract beendet die Arbeit nicht. Sobald ein Stand durch Commit, CI, Receipt und
externen Check gebunden ist, wird das nächste sichere Gate aktiv.

0.1 Verbindlicher Grundsatz

REALITÄT VOR PLANUNG.

TESTS VOR BEHAUPTUNGEN.

RECEIPTS VOR STATUSMELDUNGEN.

EIN GATE IST EIN ÜBERGANG UND KEIN ENDPUNKT.

EIN TOOLBLOCKER IST KEIN TASK-ENDE.

EINE FRÜHERE AUTORISIERUNG GILT NICHT AUTOMATISCH FÜR EINEN NEUEN COMMIT ODER EINEN NEUEN
PRODUKTIONSMUTATIONSSCHRITT.

Der verbindliche Arbeitsfluss lautet:

Realität -> Task -> Code -> Test -> Receipt -> Gate -> nächster Task.

Nach jedem bestandenen Gate wird das nächste Gate ausdrücklich benannt. Nach jedem
fehlgeschlagenen Gate wird ein konkreter Reparatur-Task aktiv. Ein externer Blocker stoppt nur
den davon abhängigen Schritt.

0.2 Aktive Source of Truth

Aktives Core-Repository: Reznap87/TankAICore, Branch main. Der Repository-Head wird live
aus dem geschützten Branch aufgelöst und ist nicht mit dem deployten Runtime-Commit
gleichzusetzen.

Verifizierter geschützter main-Ausgangsstand vor Beginn dieses 5.7.45-Inkrements:

f39f1a010db372e49ebb392173352828e885798d

Zugehöriger Repository-Git-Tree:

5ed5a4fadea14b6f7fdffcc71fe38b5386119422

Commit-Titel:

feat(evaluation): bind independent candidate reviews (#83)

Dieser Stand ist der Ausgangsstand des gebundenen Human-Review-Receipts. Ein
nachfolgender Merge darf den Branch-Head verändern, ohne dadurch den hier gebundenen
Ausgangsstand oder den unten getrennt ausgewiesenen Production-Runtime-Stand rückwirkend zu
ersetzen.

Verifizierter Production-Runtime-Basis-Commit:

d7edb12b764310f00804c724ad6d3b4bbc96b54a

Zugehöriger Runtime-Basis-Git-Tree:

f318d8ca72500b03f19635af0834c36d151ab232

Deployment-Basis-Commit-Titel:

fix(deployment): validate Cloudflare Containers access (#21)

PR #23 synchronisierte den Masterplan und erzeugte anschließend den signierten docs-only
Merge-Commit 681b678b25f624a15a322c1de944401c0249d0da mit Tree
83e179c64762d6edfae9734c37164cfa327f8b70. Dieser Dokumentations-Merge änderte weder
Runtimecode noch den bereits ausgeführten Cloudflare-Deploy und ist deshalb nicht der
Production-Runtime-Commit.

Verbindlicher Releasevertrag: TankAI-Core-1.10.0-module-ownership.

Verbindlicher Zustandsvertrag: ProjectState Schema 6.

main ist durch einen aktiven GitHub-Ruleset geschützt. Der Pull-Request-Pfad ist erzwungen,
Force-Pushes und Branch-Löschung sind blockiert. Die verpflichtenden GitHub-Actions-Checks für
den Merge-Pfad sind:

test

cloudflare

Die alte Reality-Contract-Identität 50547cf1d20a4ae8273774c2c14f0a4849b23a84 mit Tree
7814a1977e631dd45492ce4c1c1b2a38286bc645 ist nur historisch und darf nicht mehr als aktueller
Source-of-Truth-Stand interpretiert werden.

0.3 Aktuell verifizierter Betriebs- und Deploymentstatus

Verifiziert sind:

geschützter main-Ausgangsstand f39f1a010db372e49ebb392173352828e885798d mit Git-Tree
5ed5a4fadea14b6f7fdffcc71fe38b5386119422,

ein offener Entwurfs-Pull-Request #84 für die getrennte Hetzner-Grundinstallation und
genau ein offenes Issue, Issue #25
`ops: production live-provider readiness gate`, zum Prüfzeitpunkt dieses Reality-Syncs; der
verbleibende Teil von Issue #25 ist extern blockiert und wird durch dieses unabhängige
Human-Review-Reparatur-Inkrement nicht wiederholt; PR #84 bleibt unangetastet,

die repositoryseitige read-only Live-Provider-Readiness-Prüfung aus PR #26,

die fail-closed Worker-zu-Container-Weiterleitung für explizit freigegebene Provider-, Critic-
und Search-Konfiguration aus PR #27; der Default bleibt TANKAI_LLM=mock,

der harte gemeinsame LLM-Aufrufdeckel pro Run aus PR #28,

das persistente benutzer- und providergebundene Zeitfenster-Limit aus PR #29,

das External Agent Gateway v1 aus PR #31 mit workspace-, scope-, repository- und
agentengebundener Job-Isolation,

die lokale Owner-/Admin-Operator-CLI für Service-Agenten und deren vollständigen Token-Lifecycle
aus PR #32,

TankAI Core CI Run #53, Run 33297972325, auf dem PR-#32-Head
084f27043a96037284495877f2bbbc609fc8b592: completed/success; die Jobs test und cloudflare
bestanden einschließlich Compile, Pytests, Self-Test, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke,

TankAI Core CI Run #55, Run 33366324557, auf dem PR-#33-Head
ebdf6e88c2fccec4b0f3a8ce10331ae45105d746: completed/success; die Jobs test und cloudflare
bestanden ohne offene Reviews, Threads oder Mergekonflikt,

der read-only Single-Host-Runner-Doctor aus PR #34; die tatsächliche Host-Bereitschaft bleibt bis
zu einem vollständigen `ready=true`-Receipt offen,

TankAI Core CI Run #57, Run 33478205544, auf dem PR-#34-Head
57393f24c1fa6cef0c2207886c77b13948eb1149: completed/success; die Jobs test und cloudflare
bestanden ohne offene Reviews, Threads oder Mergekonflikt,

der authentifizierte External-Agent-Job-Schema-Vertrag aus PR #35, der maschinelle Discovery und
Vorvalidierung ermöglicht, ohne die serverseitige Admission zu ersetzen,

TankAI Core CI Run #59, Run 33602286155, auf dem PR-#35-Head
2d0585d909a1f8fc244eb44e697cc1f3565b4ba0: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke, ohne offene Reviews,
Threads oder Mergekonflikt,

die begrenzten, versionierten External-Agent-Validierungsfehler aus PR #36, die Fehlerpfade und
Codes ohne Eingabewerte oder interne Pydantic-Meldungen zurückgeben,

TankAI Core CI Run #61, Run 33722925902, auf dem PR-#36-Head
cb71462e056ec7dcf194179f6aa8258b614d5bfd: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke, ohne offene Reviews,
Threads oder Mergekonflikt,

der nicht einreihende External-Agent-Job-Preflight aus PR #37 mit gemeinsamem Admission-Vertrag
für Preflight und Submit,

TankAI Core CI Run #63, Run 33845023336, auf dem PR-#37-Head
35429ce950f9c6cd4ec03af3d6060df0f0ad453d: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke, ohne offene Reviews,
Threads oder Mergekonflikt,

TankAI Core CI Run #64, Run 33845771461, auf dem gemergten main-Commit
62e8addc852d2178f7ec415b9c6184f3bef92a04: completed/success; die Jobs test und cloudflare
bestanden. Beide Jobs meldeten jedoch weiterhin die bevorstehende Entfernung der von
`actions/checkout@v4`, `actions/setup-python@v5` und `actions/setup-node@v4` verwendeten
Node.js-20-Action-Runtime,

TankAI Core CI Run #65, Run 33951260538, auf dem PR-#38-Head
880ae0ac51541b6d6202216c9ba6e801359d29c1: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke ohne die vorherigen
Node.js-20-Action-Runtime-Warnungen; PR #38 wurde anschließend konfliktfrei gemergt,

TankAI Core CI Run #67, Run 33963674221, auf dem ursprünglichen PR-#39-Head
69ca078b408face5545bcbff3a5b3f2e6a220d97: completed/success; die Jobs test und cloudflare
bestanden; der PR wurde danach auf den aktuellen main-Stand gebracht und gehärtet,

TankAI Core CI Run #68, Run 34017724767, auf dem PR-#40-Head
450c1daf9811598a62dd675d164629aceb1c7815: completed/success; die Jobs test und cloudflare
bestanden einschließlich TypeScript-/Wrangler-Prüfung, Produktions-Container-Build und
Container-Smoke; PR #40 wurde anschließend konfliktfrei gemergt,

TankAI Core CI Run #69, Run 34017810046, auf dem gemergten main-Commit
357e8bb51d0b5be0f285a8699916746f321b289a: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

TankAI Core CI Run #70, Run 34092845781, auf dem finalen PR-#39-Head
e47d5ad56a50b555932ddf6b9507146fcac5a480: completed/success; die Jobs test und cloudflare
bestanden einschließlich Compose-Vertragsprüfung, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #39 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #71, Run 34093032087, auf dem gemergten main-Commit
39f9fc52816ca9d2fb12ebe93437b9718226a030: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich lokaler Compose-Vertragsprüfung, Produktions-Container-Build und
Container-Smoke,

TankAI Core CI Run #72, Run 34196769373, auf dem PR-#41-Head
8ce0326ca7c2e65403bd91aab30ed6e27ed48541: completed/success; die Jobs test und cloudflare
bestanden einschließlich SHA-256-Initializer-Regressionen, Compose-Vertragsprüfung,
TypeScript-/Wrangler-Prüfung, Produktions-Container-Build und Container-Smoke; PR #41 wurde
anschließend konfliktfrei gemergt,

TankAI Core CI Run #73, Run 34196963840, auf dem gemergten main-Commit
ae3622b905396a0212c797ecea9cdca056d7b36c: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Compose-Vertragsprüfung, Produktions-Container-Build und
Container-Smoke,

TankAI Core CI Run #74, Run 34197679925, auf dem PR-#42-Head
1a6b241e8ea17c6f8ec7ab6af20715348382e29b: completed/success; die Jobs test und cloudflare
bestanden einschließlich der Restart-Bypass-Regression, Compose-Vertragsprüfung,
Produktions-Container-Build und Container-Smoke; PR #42 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #75, Run 34197824142, auf dem gemergten main-Commit
bd546f8a34c17d2cb1f709779637bc77aa954ffc: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Compose-Vertragsprüfung, Produktions-Container-Build und
Container-Smoke,

der zusammenhängende Single-Host-Konfigurations-Readiness-Receipt aus PR #43 für aktive
Queue-Policy, weiterhin gültige Git-Registrierung und einreichungsfähigen Service-Agenten-Token,
ohne Host, Queue, Worker oder Agenten zu aktivieren,

TankAI Core CI Run #76, Run 34323108041, auf dem PR-#43-Head
41764eb63d2695a466e87d1b3f335c3fcc952e03: completed/success; die Jobs test und cloudflare
bestanden einschließlich Bootstrap-Readiness-Regressionen, TypeScript-/Wrangler-Prüfung,
Compose-Vertrag, Produktions-Container-Build und Container-Smoke; PR #43 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #77, Run 34323292500, auf dem gemergten main-Commit
e1548701a6acce5d71cc7246deec0d88ce985d83: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der begrenzte External-Agent-Jobverlauf aus PR #44 mit ausschließlich öffentlichen Zuständen,
ohne interne Eventdetails, Akteur-/Worker-IDs oder globale Queue-Sequenz,

TankAI Core CI Run #78, Run 34445565590, auf dem PR-#44-Head
fa0557f7e6af42e5b8a61aa3a0f59ada76fcae50: completed/success; die Jobs test und cloudflare
bestanden einschließlich Jobverlauf-Regressionen, TypeScript-/Wrangler-Prüfung,
Compose-Vertrag, Produktions-Container-Build und Container-Smoke; PR #44 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #79, Run 34445717186, auf dem gemergten main-Commit
4678d0749d460b639735927c0a7325e7a839d4ec: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

die stabile, begrenzte und agenten-/repositorygebundene External-Agent-Joblisten-Paginierung aus
PR #45,

TankAI Core CI Run #80, Run 34572005706, auf dem PR-#45-Head
fc986339721841309e503f3b8ef2760379e6ffd8: completed/success; die Jobs test und cloudflare
bestanden einschließlich Paginierungs-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #45 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #81, Run 34572191464, auf dem gemergten main-Commit
aa9aa456164f69386a01c00a38fd96621960486a: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

das authentifizierte External-Agent-Conditional-Polling aus PR #46, das Einzelstatus und
Zustandsverlauf mit starken Validatoren versieht, ohne die Zugriffskontrollen oder `no-store`
zu lockern,

TankAI Core CI Run #82, Run 34677862247, auf dem PR-#46-Head
29943bda892c509a964bb2a76c591299631b833d: completed/success; die Jobs test und cloudflare
bestanden einschließlich Conditional-Polling-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #46 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #83, Run 34677965690, auf dem gemergten main-Commit
25cc18115a0fa508ec868da1fb40a82d131fb3ad: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der maschinenlesbare External-Agent-Jobzustandsvertrag aus PR #47 mit vollständiger öffentlicher
Zustandsmenge, terminalem Polling-Ende und discoverbarer Abbruchmethode,

TankAI Core CI Run #84, Run 34742289695, auf dem PR-#47-Head
952128aa58d3bf26cfae3a2cbac217162a068843: completed/success; die Jobs test und cloudflare
bestanden einschließlich Jobzustandsvertrag-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #47 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #85, Run 34742391071, auf dem gemergten main-Commit
4a8e84ae43ea2a76471d4da0297502deba10f9ad: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der strikt begrenzte External-Agent-Ergebnis-Receipt aus PR #48 mit authentifiziertem
JSON-Schema, gemeinsamer Ausgabevalidierung und fail-closed Filterung beschädigter interner
Ergebnisdaten,

TankAI Core CI Run #86, Run 34816736250, auf dem PR-#48-Head
52a841102060e41fdcba213398963136071be333: completed/success; die Jobs test und cloudflare
bestanden einschließlich Ergebnis-Receipt-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #48 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #87, Run 34816876465, auf dem gemergten main-Commit
2fbd1fe863cb234efff14d7501b99cee4915e894: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der stabile External-Agent-Fehlervertrag aus PR #49 mit versionierten Top-Level-Codes für alle
unterstützten v1-Fehlerpfade bei unveränderten HTTP-Status und Meldungen,

TankAI Core CI Run #88, Run 34941688554, auf dem PR-#49-Head
3261331b68d5784a6d7111c12448f1ef42c07f26: completed/success; die Jobs test und cloudflare
bestanden einschließlich Fehlervertrag-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #49 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #89, Run 34941844696, auf dem gemergten main-Commit
dd89cc7c05d277f465ab732c47a19e5e5d8b8ebf: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der atomare External-Agent-Idempotenz-Outcome aus PR #50, der neue Einreihung und Wiederholung
eines identischen bereits angenommenen Auftrags bei kompatiblem HTTP 202 unterscheidet,

TankAI Core CI Run #90, Run 35066093329, auf dem PR-#50-Head
617275bc774d253120b8a632d62ff6a64ca13e5b: completed/success; die Jobs test und cloudflare
bestanden einschließlich Idempotenz-Outcome-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #50 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #91, Run 35066213713, auf dem gemergten main-Commit
6cc912fb6a5ab0da5a5b1576c7a84d90cffe39a9: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der read-only External-Agent-Admission-Policy-Snapshot aus PR #51 mit freigegebenen
Image-Digests und den aktuellen Ressourcen-, Laufzeit-, Queue-, Versuch- und Stundenlimits,

TankAI Core CI Run #92, Run 35192325009, auf dem PR-#51-Head
7a32dbb7965ea85dedf15a6e55497ba3f0ea4438: completed/success; die Jobs test und cloudflare
bestanden einschließlich Admission-Policy-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #51 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #93, Run 35192461544, auf dem gemergten main-Commit
fd4f8d1228c177a998ef1b80e600d7d9b4fecdbb: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

die atomare External-Agent-Abbruch-Idempotenz aus PR #52 mit einem eindeutigen Replay-Outcome
ohne doppelte Queue- oder Verlaufsereignisse,

TankAI Core CI Run #94, Run 35315885336, auf dem PR-#52-Head
0efd489d10292a9479f5ad4b45db0a678531147f: completed/success; die Jobs test und cloudflare
bestanden einschließlich Abbruch-Race-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #52 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #95, Run 35316004004, auf dem gemergten main-Commit
2a6281b9eb6bccd7e339a8df431f900210633cbd: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der versionierte External-Agent-Retry-Vertrag aus PR #53 mit maschinenlesbarer
Wiederholbarkeit und begrenzter Wartezeit für temporäre Ablehnungen,

TankAI Core CI Run #96, Run 35428360449, auf dem PR-#53-Head
a7b539974be73d52f62cbacea4a1c34a32209146: completed/success; die Jobs test und cloudflare
bestanden einschließlich Retry-Vertrag-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #53 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #97, Run 35428433211, auf dem gemergten main-Commit
69561830016fba710daffd9298877641d6cb55a5: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

das External-Agent-Joblisten-Conditional-Polling aus PR #54 mit starken Validatoren für jede
bereits gefilterte öffentliche Listenseite,

TankAI Core CI Run #98, Run 35495663214, auf dem PR-#54-Head
bc4513f7c439cb457736393f0b68e169745b254d: completed/success; die Jobs test und cloudflare
bestanden einschließlich Joblisten-Conditional-GET-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #54 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #99, Run 35495758846, auf dem gemergten main-Commit
2222c2c6b2987e0503d2cb8ac42306fdcf10cf7f: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der External-Agent-Joblisten-Repository-Filter aus PR #55 mit Allowlist-, Cursor- und
Validatorgrenzen für auf genau ein Repository eingeschränkte Joblisten,

TankAI Core CI Run #100, Run 35568541450, auf dem PR-#55-Head
e2f040e285950fdd12584c3b125df8e59358b6ac: completed/success; die Jobs test und cloudflare
bestanden einschließlich Repository-Filter-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #55 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #101, Run 35568688344, auf dem gemergten main-Commit
acbcd6ed47a740d1d8663472056c2dd7b6333781: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der deckende SQLite-Index aus PR #56 für repository-gefilterte Agenten-Jobseiten, den bestehende
Auth-Datenbanken beim Öffnen ohne Daten- oder Vertragsänderung erhalten,

TankAI Core CI Run #102, Run 35696739719, auf dem PR-#56-Head
8a16834e752582106d9191d8d5eb2466e00afb76: completed/success; die Jobs test und cloudflare
bestanden einschließlich Index-/Migrations-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #56 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #103, Run 35696859845, auf dem gemergten main-Commit
6db746aee15fef425326394be18e93d283e6f967: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

das External-Agent-Discovery-Conditional-GET aus PR #57 mit starken Validatoren für
Capability-, Repository- und beide Schema-Antworten nach vollständiger Zugriffsprüfung,

TankAI Core CI Run #104, Run 35829295561, auf dem PR-#57-Head
64ee5020fc344238ac196a4f32d46747ff2dbe87: completed/success; die Jobs test und cloudflare
bestanden einschließlich Discovery-Conditional-GET-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #57 wurde anschließend konfliktfrei in
dfa3d536544bdffedb19c02b3f99d70012401340 gemergt,

TankAI Core CI Run #105, Run 35829471884, auf dem gemergten main-Commit
dfa3d536544bdffedb19c02b3f99d70012401340: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der External-Agent-Joblisten-Zustandsfilter aus PR #58 mit maschinenlesbar beworbenen,
allowlist-, cursor- und validatorgebundenen Filtern für alle sechs öffentlichen Jobzustände,

TankAI Core CI Run #106, Run 35964587830, auf dem PR-#58-Head
2a57e0a26bcd12aa7db90cec93eccb05174d6264: completed/success; die Jobs test und cloudflare
bestanden einschließlich Zustandsfilter-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #58 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #107, Run 35964698047, auf dem gemergten main-Commit
1fe1b6c09f8de1103bf8cf0d147181a482cbe52f: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

die Reality-Contract-Korrektur aus PR #59, die den verzögert registrierten erfolgreichen
main-CI-Run #105 nachgetragen hat,

TankAI Core CI Run #108, Run 35964883214, auf dem PR-#59-Head
a3c91db5e52306ca47b09ffb54be9c3cc6e84efa: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke; PR #59 wurde
anschließend konfliktfrei gemergt,

TankAI Core CI Run #109, Run 35965000812, auf dem gemergten main-Commit
1d058f10231963ba0c004881b12d7627885628e2: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der begrenzte Queue-Batch-Lookup aus PR #60 für Agenten-Joblisten, der bis zu 100 Grants in
einer mandanten- und workspacegebundenen Queue-Abfrage auflöst und dabei Reihenfolge sowie
Zugriffsgrenzen erhält,

TankAI Core CI Run #110, Run 36102493818, auf dem PR-#60-Head
a3c5e3d12a719845a32493e9ef14495afbcbef7b: completed/success; die Jobs test und cloudflare
bestanden einschließlich Batch-Lookup-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #60 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #111, Run 36102581289, auf dem gemergten main-Commit
2d9a41d03be3f4d2d784699394cdd6a5d1dc69cd: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der External-Agent-Joblisten-Terminalfilter aus PR #61, der abgeschlossene und aktive eigene
Jobs jeweils gemeinsam abrufbar macht und dabei Capability-, Filter-, Cursor-, Allowlist- und
Validatorvertrag erhält,

TankAI Core CI Run #112, Run 36225315966, auf dem PR-#61-Head
4a3c436040f79e68495602423dca561c011515aa: completed/success; die Jobs test und cloudflare
bestanden einschließlich Terminalfilter-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #61 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #113, Run 36225412757, auf dem gemergten main-Commit
25e3095feec622f0926af2caf5fb58e85ce75d32: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der begrenzte External-Agent-Jobverlauf aus PR #62 mit maschinenlesbarem 1-bis-100-Limit,
unveränderter Standardgrenze und weiterhin scope-, agenten-, repository- und
validatorgebundener Datenminimierung,

TankAI Core CI Run #114, Run 36300374578, auf dem PR-#62-Head
e58108b4052ba9b1d11646777e19347129804065: completed/success; die Jobs test und cloudflare
bestanden einschließlich Jobverlauf-Limit-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #62 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #115, Run 36300467604, auf dem gemergten main-Commit
b1dc766579baae9e1eb8054ea85bb09c9a327d90: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

der frische CSP-Nonce pro HTML-Antwort aus PR #63; JSON-, `304`- und Asset-Antworten sperren
Skripte vollständig. Der Produktions-Container-Smoke prüft Nonce-Rotation und Header-/DOM-
Übereinstimmung,

TankAI Core CI Run #117, Run 36390533116, auf dem finalen PR-#63-Head
b6a6acb5c03bafde2f3bae16fae209979e5f1ad5: completed/success; die Jobs test und cloudflare
bestanden einschließlich CSP-Nonce-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #63 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #118, Run 36390681107, auf dem gemergten main-Commit
4a8f530dc371cfe0c8456701d83c7525f3a0204b: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

die Nonce-Bindung des eingebetteten Stylesheet-Blocks aus PR #64; feste
Darstellungsregeln liegen in benannten CSS-Klassen, `style-src 'unsafe-inline'` entfällt und
nicht ausführbare Antworten sperren Skripte und Styles vollständig,

TankAI Core CI Run #119, Run 36532454606, auf dem finalen PR-#64-Head
950272d4593bab4763b14e5fdf1a904bf621f2c7: completed/success; die Jobs test und cloudflare
bestanden einschließlich Style-Nonce-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #64 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #120, Run 36532649973, auf dem gemergten main-Commit
3394d1c6ba37a384c63638d2b1d5f70d4c5cb396: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

die einheitliche Cross-Origin-Response-Isolation aus PR #65; HTML-, JSON-, `304`- und
Asset-Antworten setzen COOP und CORP auf `same-origin`, fordern einen origin-spezifischen
Agent-Cluster an und sperren veraltete Cross-Domain-Policy-Dateien,

TankAI Core CI Run #121, Run 36681693306, auf dem finalen PR-#65-Head
a6aecd1e5559d2520d29c9db4e14ea4ecf830baf: completed/success; die Jobs test und cloudflare
bestanden einschließlich Cross-Origin-Header-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #65 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #122, Run 36681922837, auf dem gemergten main-Commit
4646cfe9a29e5937b43bbb94db28f5b62ac51a40: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

die aktualisierte und sicherheitsgeprüfte Cloudflare-Entwicklungstoolchain aus PR #66 mit exakt
gepinntem Wrangler `4.145.0` sowie gegen die belegten High-Severity-Advisories aktualisierten
Sharp- und Undici-Abhängigkeiten,

TankAI Core CI Run #123, Run 36827486123, auf dem finalen PR-#66-Head
dca51d29febec1a087bc8aa8ab196332d602a1f4: completed/success; die Jobs test und cloudflare
bestanden einschließlich Toolchain-Sicherheitsregression, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und Container-Smoke; PR #66 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #124, Run 36827626347, auf dem gemergten main-Commit
2132f9a4267b38a22385d7c47a0d4ac922252d9c: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

das erfolgreiche Logout-Origin-Cleanup aus PR #67; der CSRF-geschützte Logout widerruft die
Session, lässt das Session-Cookie ablaufen und fordert zusätzlich die Löschung von Cache,
Cookies und Origin-Storage an,

TankAI Core CI Run #125, Run 36972677948, auf dem finalen PR-#67-Head
3761bbd637704904b9b7df882b3bdbde14d1e5fa: completed/success; die Jobs test und cloudflare
bestanden einschließlich Logout-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #67 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #126, Run 36972802225, auf dem gemergten main-Commit
8052449647edbb669049e9c6ca394b7f5a2f1cfb: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Logout-Smoke,

die produktionsgebundene HSTS-Policy aus PR #68 mit kontrolliertem `max-age`, ohne
`includeSubDomains` oder `preload` und ohne HSTS in lokaler HTTP-Entwicklung,

TankAI Core CI Run #127, Run 37104522555, auf dem finalen PR-#68-Head
8d81c82f639f04894cdcb88d4288e020f51ed3a3: completed/success; die Jobs test und cloudflare
bestanden einschließlich HSTS-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #68 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #128, Run 37104620259, auf dem gemergten main-Commit
4890ac064956579bd00dc0c828b2456842c6a38b: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und HSTS-Smoke,

die neutralisierte Abweisung nicht unterstützter HTTP-Methoden aus PR #69 mit einheitlichem
JSON, `405 Method Not Allowed`, `Allow: GET, POST`, vollständigen Sicherheitsheadern und
bodylosem `HEAD`,

TankAI Core CI Run #129, Run 37183074482, auf dem finalen PR-#69-Head
e260bd33069fea267e098783e1b9824bf62193cd: completed/success; die Jobs test und cloudflare
bestanden einschließlich Methodenabwehr-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #69 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #130, Run 37183165473, auf dem gemergten main-Commit
48dd3988a66dfb6da861b7ad4cfe6ebed2996ca3: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Methodenabwehr-Smoke,

der versionierte Methodenfehlervertrag aus PR #70; nicht unterstützte Methoden im Namespace
`/api/v1/` liefern zusätzlich den stabilen Code `method_not_allowed`, ohne HTTP-Status,
`Allow`, neutrale Meldung, bodylosen `HEAD` oder andere Webpfade zu verändern,

TankAI Core CI Run #131, Run 37280236430, auf dem finalen PR-#70-Head
ad5b032a869d1e79f209363770f343ad9c31a8ec: completed/success; die Jobs test und cloudflare
bestanden einschließlich External-Agent-Methodenregressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #70 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #132, Run 37280447310, auf dem gemergten main-Commit
df31153551cb0213242c9be49ce0a3df9426e623: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und External-Agent-Methoden-Smoke,

die serverseitige Request-Korrelation aus PR #71 mit frischen, nicht übernehmbaren
`X-Request-ID`-Werten auf allen Antwortklassen sowie derselben neutralen Referenz in
Antwortheader, Zugriffslog und internen Fehlerantworten,

TankAI Core CI Run #133, Run 37427245492, auf dem finalen PR-#71-Head
4554eb0a8ea01e9646a508634bdea279a0be932e: completed/success; die Jobs test und cloudflare
bestanden einschließlich Request-Korrelations-Regressionen, TypeScript-/Wrangler-Prüfung,
Produktions-Container-Build und verschärftem Container-Smoke; PR #71 wurde anschließend
konfliktfrei gemergt,

TankAI Core CI Run #134, Run 37427425022, auf dem gemergten main-Commit
07fd6856d8285813047cae85c419b966b37e4149: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Request-Korrelations-Smoke,

die reine Reality-Contract-Datumskorrektur aus PR #72, die Überschrift, Version und Statusdatum
gemeinsam an den 6. Oktober 2026 bindet,

TankAI Core CI Run #135, Run 37427711332, auf dem finalen PR-#72-Head
bf39dd0bbe85e63119b7fc425652de27e16ed005: completed/success; die Jobs test und cloudflare
bestanden einschließlich Reality-Contract-Regression, Produktions-Container-Build und
Container-Smoke; PR #72 wurde anschließend konfliktfrei gemergt,

TankAI Core CI Run #136, Run 37427822618, auf dem gemergten main-Commit
60599fbad5ebe87fae215f184ec0cd99d1b09505: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

das Cloudflare-Toolchain-Sicherheitsupdate aus PR #73, das die transitive Sharp-Version über
einen Root-Override auf die gegen GHSA-wq5f-xc86-pv6w gepatchte Version 0.35.5 bindet, ohne
Wrangler-, Worker-, Container-, Provider- oder Deploymentverträge zu verändern,

TankAI Core CI Run #137, Run 37584321625, auf dem finalen PR-#73-Head
9db27e9535387005bd3e6062874a7c462c7e3f8d: completed/success; die Jobs test und cloudflare
bestanden einschließlich Dependency-Regression, vollständigem npm-Audit,
Produktions-Container-Build und Container-Smoke; PR #73 wurde anschließend konfliktfrei
gemergt,

TankAI Core CI Run #138, Run 37584456249, auf dem gemergten main-Commit
7daeec9d315997ec513f33c60ccd02bf61029517: completed/success; die Jobs test und cloudflare
bestanden erneut einschließlich Produktions-Container-Build und Container-Smoke,

PR #74 ergänzte Cross-Origin-Embedder-Policy ohne Produktionsmutation.

TankAI Core CI Run #139, Run 37738756832: completed/success auf dem PR-#74-Head;
Pflichtjobs test und cloudflare einschließlich Container-Build und Smoke bestanden.

TankAI Core CI Run #140, Run 37738900650, auf main-Commit
46eb625d51c88d545fa50b216e7794716be12bbb: completed/success; beide Pflichtjobs bestanden.

PR #75 ergänzte den neutralen HTTP-Parser-Fehlervertrag ohne Produktionsmutation.

TankAI Core CI Run #141, Run 37893616647, auf dem finalen PR-#75-Head
7cfb2367e458fffa3bdbe12f21f3edbba8e0f64a: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke.

TankAI Core CI Run #142, Run 37893746144, auf main-Commit
67712b7541c342d24f7f9db1f159367681ee5905: completed/success; beide Pflichtjobs bestanden.

PR #76 priorisierte dokumentarisch den kooperativen TankAI- und hybriden Modellpfad und
benannte den Acceptance-Korpus als nächsten unabhängigen Produkt-Task; Runtime-, Provider- und
Deploymentverträge blieben unverändert.

TankAI Core CI Run #143, Run 37914474875, auf dem finalen PR-#76-Head
10414c33961cc1d75accd3579b3b74f54a30ac32: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke.

TankAI Core CI Run #144, Run 37914640948, auf main-Commit
6087b118b35555db98da65fddde35b67e2555797: completed/success; beide Pflichtjobs bestanden.

PR #77 fror den kooperativen P1-Acceptance-Korpus samt hashgebundener Mock-Baseline ein, ohne
externe Modelle, Kosten oder Produktionsmutation.

TankAI Core CI Run #145, Run 38033169072, auf dem finalen PR-#77-Head
dae820e4d26226ec802c2c49169fbe1175174749: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke.

TankAI Core CI Run #146, Run 38033251345, auf main-Commit
7d054b010b05b08297c43029446bdd74383f4c61: completed/success; beide Pflichtjobs bestanden.

PR #78 dokumentierte das begrenzte 10-EUR-Startbudget für einen später ausdrücklich
freizugebenden Live-Pilot. Technische Durchsetzung, Provideraktivierung und Ausgabe blieben
unverändert offen.

TankAI Core CI Run #147, Run 38095093659, auf dem finalen PR-#78-Head
5350936a9e026eb17e5bde38f8c7aa430a08d1d8: completed/success; die Jobs test und cloudflare
bestanden einschließlich Produktions-Container-Build und Container-Smoke.

TankAI Core CI Run #148, Run 38095167731, auf main-Commit
e012cb9706a475a8db35a69e6d01d06c9cf91f96: completed/success; beide Pflichtjobs bestanden.

PR #79 ergänzte die begrenzte Zielanalyse im bestehenden Planner-Aufruf, ohne zusätzlichen
Modellaufruf, Provideraktivierung oder Produktionsmutation.

TankAI Core CI Run #149, Run 38118528000, auf dem finalen PR-#79-Head: completed/success;
die Jobs test und cloudflare bestanden einschließlich Produktions-Container-Build und Smoke.

TankAI Core CI Run #150, Run 38118605910, auf main-Commit
caccc601e6b04a8cc7bb5b5a24a47e514e1d290e: completed/success; beide Pflichtjobs bestanden.

PR #80 band alle Baseline-Receipt-Grenzen an dieselbe vollständige Korpus-, Kriterien- und
Budgetprüfung und dokumentierte die offenen Pilot-Vorgates, ohne sie fälschlich zu schließen.

TankAI Core CI Run #151, Run 38141745885, auf dem finalen PR-#80-Head: completed/success;
die Jobs test und cloudflare bestanden einschließlich Produktions-Container-Build und Smoke.

TankAI Core CI Run #152, Run 38141861040, auf main-Commit
12fd2658d353aef168f519b5599ddaae8e546729: completed/success; beide Pflichtjobs bestanden.

PR #81 führte den aktuellen providerfreien Candidate über alle drei unveränderten Fälle aus
und band Endartefakte, Aufrufzahlen, Kriterien und Kosten an den versionierten Receipt.

TankAI Core CI Run #153, Run 38213150353, auf dem finalen PR-#81-Head: completed/success;
die Jobs test und cloudflare bestanden einschließlich Produktions-Container-Build und Smoke.

TankAI Core CI Run #154, Run 38213279239, auf main-Commit
bac990b2ba4a2423173496414ec946754a925b74: completed/success; beide Pflichtjobs bestanden.

PR #82 begrenzte den vollständigen Candidate-Pfad auf genau fünf simulierte Modellaufrufe je
Fall, ohne Plan-, Schritt- oder finale Critic-Prüfung zu entfernen.

TankAI Core CI Run #155, Run 38359220638, auf einem zwischenzeitlichen PR-#82-Head:
completed/failure; eine unvollständig übertragene Masterplan-Datei verletzte den
Reality-Contract-Test. Der Branch wurde durch Wiederherstellung des vollständigen Dokuments
repariert.

TankAI Core CI Run #156, Run 38359445036, auf dem reparierten finalen PR-#82-Head:
completed/success; die Jobs test und cloudflare bestanden einschließlich
Produktions-Container-Build und Container-Smoke.

TankAI Core CI Run #157, Run 38359602689, auf main-Commit
3d529f0c9dbb4ea840ba95327ea9807ad29e7197: completed/success; beide Pflichtjobs bestanden.

Production-Runtime-Basis-Commit d7edb12b764310f00804c724ad6d3b4bbc96b54a,

Git-Tree f318d8ca72500b03f19635af0834c36d151ab232,

Core-Version 1.10.0-module-ownership,

ProjectState Schema 6,

GitHub-Ruleset-Schutz für main mit den Pflichtchecks test und cloudflare,

TankAI Core CI Run #32 für exakt d7edb12b764310f00804c724ad6d3b4bbc96b54a: completed/success,

ops.container.web_runtime_smoke: VERIFIED,

der Production-Deploy-Gate ist fail-closed, prüft den exakten main-SHA, Ruleset-/CI-Zustand und
verweigert einen Deploy bei nicht erfüllten Voraussetzungen,

der Deploy-Gate ist Ruleset-aware und verwendet die effektiven Branch-Regeln statt nur die alte
Branch-Protection-Zusammenfassung,

Production Preflight #2, Run 33208563241, auf exakt
d7edb12b764310f00804c724ad6d3b4bbc96b54a: completed/success,

der Preflight-Schritt Verify Cloudflare token, account, and Containers access: PASS,

die Production-Secrets CLOUDFLARE_API_TOKEN und CLOUDFLARE_ACCOUNT_ID waren für die Jobs
vorhanden; ihre Werte wurden nicht in Receipts übernommen,

Issue #14 zu Production-Preflight-Governance: CLOSED/completed,

Deploy to Cloudflare #4, Run 33209014964, für exakt
d7edb12b764310f00804c724ad6d3b4bbc96b54a: completed/success,

Cloudflare Worker-Upload: PASS,

Container-Image-Build: PASS,

Cloudflare-Registry-Push: PASS,

Container-Anwendung tankai-core-tankaicontainer: CREATED,

Container Application ID: a0378ad1-191f-4114-ab2f-9c2c906484a0,

Container-Image-Digest:
sha256:9caef24aa0c09c29a8fdfbb5cf24c09611f753ffe8a370911551e64748356917,

Cloudflare Worker Version ID: ba23e917-33f5-46c5-9316-b03ec33bc852,

Custom Domains tankaicore.com und www.tankaicore.com: deployed,

externer HTTPS-Healthcheck https://tankaicore.com/api/health: live mit ok=true und
version=1.10.0-module-ownership,

Issue #20 zum Cloudflare-Container-Authorization-Blocker: CLOSED/completed.

Der frühere Unauthorized-Fehler im Container-Deploy ist damit behoben. Der Cloudflare-Account
ist für den Containerpfad freigeschaltet und der verwendete Token besitzt den benötigten
Containerzugriff.

0.4 Explizite Grenzen des aktuellen Produktionsstands

Der erfolgreiche Infrastruktur-Deploy ist kein Beleg dafür, dass jede TankAI-Produktfähigkeit
allgemein produktionsreif ist.

Der externe Healthcheck meldet production_ready=false. Das ist im aktuellen Releasevertrag
bewusst so vorgesehen, solange öffentlicher Webdienst und privilegierter Development-Runner als
getrennte Prozesse und Dienstkonten behandelt werden müssen.

Die aktuell deployte Cloudflare-Containerkonfiguration setzt TANKAI_LLM=mock und
TANKAI_EMBEDDER=hashing. Damit ist die öffentlich erreichbare Web-/Container-Runtime real und
verifiziert, aber dieser Receipt behauptet keinen produktiven Live-LLM-Providerbetrieb.

Die später gemergten Live-Provider-Sicherheitsverträge, das External Agent Gateway und die
Service-Agent-Operator-CLI sind auf Repository-Ebene implementiert und durch CI geprüft. Daraus
folgt weder, dass sie auf dem Production-Runtime-Basis-Commit d7edb12 laufen, noch dass auf einem
lokalen Host bereits Queue, Runner, Repository-Bindungen, Service-Agenten oder Token eingerichtet
sind.

Ebenfalls nicht aus dem Deploy-Receipt ableitbar sind:

eine aktivierte persistente Development-Queue,

ein produktiver privilegierter Development-Runner,

eine allgemeine Product-Readiness-Freigabe,

ein realer OpenAI-/Anthropic-/xAI-/Gemini-Produktionslauf,

eine aktivierte produktive Suchproviderkette,

eine Autorisierung für einen weiteren Production-Deploy oder eine andere neue
Produktionsmutation.

0.5 Status- und Ausführungsvertrag

VERIFIZIERT bedeutet: durch aktuelle Git-Objekte, Code, Tests, Receipts oder einen externen
Live-Check belegt.

AKTIV bedeutet: der nächste primäre Ausführungsschritt.

BEREIT bedeutet: ausführbar, sobald seine technischen Vorgates erfüllt sind.

OFFEN bedeutet: noch nicht umgesetzt oder noch nicht ausreichend geprüft.

TOOLBLOCKER bedeutet: ein Werkzeug oder Zugriff fehlt; sichere Fallbacks und unabhängige Tasks
bleiben verpflichtend.

EXTERN BLOCKIERT bedeutet: von einem externen System, Zugriff oder einer fremden Entscheidung
abhängig.

AUTORISIERUNG AUSSTEHEND bedeutet: technisch vorbereitbar, aber die konkrete irreversible
Aktion ist nicht freigegeben.

NICHT BEHAUPTET bedeutet: es liegt kein ausreichender Receipt für eine positive Statusaussage
vor.

DEPLOYED bedeutet: der konkrete, exakt benannte Commit wurde durch einen erfolgreichen
Deployment-Receipt in die benannte Zielumgebung ausgerollt. DEPLOYED ist nicht synonym mit
vollständiger Product Readiness.

FERTIG oder BEENDET darf nur für einen klar abgegrenzten Task verwendet werden. Der Gesamtplan
bleibt aktiv, solange TankAI weiterentwickelt wird.

0.6 Abgeschlossene Gates dieser Produktionslinie

Die folgenden Gates sind für den oben gebundenen Stand abgeschlossen:

ops.container.web_runtime_smoke -> VERIFIED,

ops.production.preflight_readonly -> VERIFIED,

ops.production.cloudflare_deploy -> VERIFIED,

ops.production.external_health -> VERIFIED.

Der produktionsnahe Container wurde nicht nur gebaut, sondern gestartet und über den
verpflichtenden Runtime-Smoke geprüft. Der Read-only-Preflight prüfte vor dem mutierenden Deploy
den GitHub-/Cloudflare-Zugriff. Der eigentliche Cloudflare-Deploy erhielt eine separate exakte
Autorisierung und wurde anschließend durch den öffentlichen Health-Endpunkt extern bestätigt.

Für den aktuellen Repository-Implementierungsstand sind zusätzlich abgeschlossen:

ops.production.live_provider_readiness.repository_receipt -> VERIFIED,

ops.production.live_provider_readiness.fail_closed_forwarding -> VERIFIED,

ops.production.live_provider_readiness.per_run_call_ceiling -> VERIFIED,

ops.production.live_provider_readiness.per_user_provider_rate_ceiling -> VERIFIED,

development.external_agent_gateway.v1 -> IMPLEMENTED UND CI-VERIFIZIERT,

development.external_agent_operator_cli -> IMPLEMENTED UND CI-VERIFIZIERT.

development.external_agent_job_schema.v1 -> IMPLEMENTED UND CI-VERIFIZIERT; der authentifizierte
read-only Discovery-Endpunkt veröffentlicht den JSON-Schema-Draft-2020-12-Vertrag, der auch die
Submit-Validierung steuert, ohne Token-, Repository-, Queue- oder Ressourcen-Gates zu ersetzen.

development.external_agent_validation_errors.v1 -> IMPLEMENTED; ungültige v1-Job-Payloads
liefern begrenzte, versionierte JSON-Pointer und Fehlercodes, aber keine Eingabewerte, internen
Pydantic-Meldungen oder Fehlerkontexte.

development.external_agent_job_preflight.v1 -> IMPLEMENTED; externe KI-Clients können Schema,
Repository-Allowlist, Workspace-/Queue-Policy, Image-Digest, Ressourcen, Laufzeit, Inline-Secret-
Sperre und Payload-Größe vor einem Submit mit demselben Admission-Vertrag prüfen. Der Preflight
erzeugt keinen Job und reserviert weder Queue-Kapazität noch Idempotenz; der echte Submit prüft
alle Regeln einschließlich dynamischer Limits erneut.

development.external_agent_job_history.v1 -> IMPLEMENTED; externe KI-Clients können höchstens
die 100 neuesten öffentlichen Zustandswechsel ihres eigenen Jobs chronologisch abrufen. Die
Route bleibt an `jobs:read`, die konkrete Agenten-Jobfreigabe und die aktuelle Repository-
Allowlist gebunden; interne Eventdetails, Akteur-/Worker-IDs, Fence-Epochen, Fehlertexte,
Hostpfade und globale Queue-Sequenzen werden nicht veröffentlicht.

development.external_agent_job_history_limit.v1 -> IMPLEMENTED; externe KI-Clients können den
öffentlichen Zustandsverlauf optional auf die neuesten 1 bis 100 Ereignisse begrenzen.
Capability-Discovery veröffentlicht Parameter, Standard und Maximum; `truncated_before`
kennzeichnet weiterhin ausgelassene ältere Zustände. Unbekannte, mehrfache oder unzulässige
Werte werden ohne Spiegelung vor dem Validatorvergleich abgewiesen, während Scope-, Agenten-,
Repository- und Queue-Grenzen unverändert bleiben.

development.external_agent_job_pagination.v1 -> IMPLEMENTED; externe KI-Clients können die
Liste eigener Jobs mit stabiler Keyset-Paginierung vollständig über die feste bisherige
100er-Grenze hinaus lesen. Limit und Cursor werden strikt begrenzt; jeder Cursor bleibt an den
Service-Agenten und die aktuelle Repository-Allowlist gebunden. Ungültige oder fremde Werte
werden ohne Spiegelung neutral abgewiesen.

development.external_agent_conditional_polling.v1 -> IMPLEMENTED; Einzelstatus und begrenzter
Zustandsverlauf liefern einen starken Validator über ihre bereits gefilterte öffentliche
JSON-Darstellung. Ein passendes `If-None-Match` erhält nach vollständiger Authentifizierung,
Scope-, Agenten-Job- und Repository-Prüfung eine leere `304`-Antwort. Fremde Jobs bleiben
unabhängig von bekannten Validatoren verborgen; `Cache-Control: no-store` bleibt bestehen.

development.external_agent_job_list_conditional_polling.v1 -> IMPLEMENTED; auch jede Seite der
paginierten eigenen Jobliste liefert einen starken Validator über ihre gefilterte öffentliche
JSON-Darstellung. Ein passendes `If-None-Match` erhält erst nach Authentifizierung, Scope-,
Repository- und Paginierungsprüfung eine leere `304`-Antwort. Neue oder geänderte Jobs und eine
andere Seite erzeugen den zugehörigen Seiten-Validator neu; `Cache-Control: no-store` bleibt
bestehen.

development.external_agent_job_list_repository_filter.v1 -> IMPLEMENTED; externe KI-Clients
können die paginierte Liste auf genau ein in ihrem Token freigegebenes Repository begrenzen.
Capability-Discovery und Antwort weisen Parameter, zulässige Wertequelle und wirksamen Filter
maschinenlesbar aus. Fremde IDs werden ohne Spiegelung abgewiesen; Cursor, Paginierung und
Validator bleiben an Agent, aktuelle Allowlist und gewählten Repository-Filter gebunden.

development.external_agent_job_list_repository_index.v1 -> IMPLEMENTED; ein deckender SQLite-
Index über Agent, Repository, Erstellungszeit und Job-ID stützt die repository-gefilterte
Keyset-Paginierung. Bestehende Auth-Datenbanken erhalten den Index beim Öffnen; Grants, Cursor,
API-Antworten und Berechtigungsgrenzen bleiben unverändert.

development.external_agent_job_list_state_filter.v1 -> IMPLEMENTED; externe KI-Clients können
die paginierte Liste zusätzlich auf genau einen der sechs öffentlichen Jobzustände begrenzen.
Capability-Discovery und Antwort veröffentlichen Parameter, zulässige Werte und wirksamen
Filter maschinenlesbar. Die stabile Grant-Reihenfolge wird über interne Seiten fortgesetzt;
Cursor bleiben an Agent, aktuelle Allowlist, Repository und aktuellen Cursor-Jobzustand
gebunden. Ungültige Werte werden ohne Spiegelung vor dem Validatorvergleich abgewiesen.

development.external_agent_job_list_terminal_filter.v1 -> IMPLEMENTED; externe KI-Clients
können die paginierte Liste alternativ auf alle abgeschlossenen oder alle noch aktiven eigenen
Jobs begrenzen. Capability-Discovery nennt Parameter, kanonische Query-Werte und die
gegenseitige Ausschließlichkeit mit `state`; Antwort, Cursor und Validator bleiben an den
wirksamen Filter, Agenten, aktuelle Allowlist und optionales Repository gebunden. Ungültige,
mehrfache oder kombinierte Werte werden ohne Spiegelung abgewiesen.

development.external_agent_job_list_batch_lookup.v1 -> IMPLEMENTED; jede interne Grant-Seite
lädt ihre zugänglichen Queue-Jobs mit einer einzigen begrenzten, mandanten- und
workspacegebundenen Batch-Abfrage statt mit bis zu 100 Einzelabfragen. Fehlende oder nicht
zugängliche Jobs bleiben wie zuvor unsichtbar; Grant-Reihenfolge, Zustands- und
Repository-Filter, Cursor, öffentliche Antworten und Validatoren bleiben unverändert.

development.external_agent_discovery_conditional_get.v1 -> IMPLEMENTED; Capability-,
Repository-, Job-Schema- und Ergebnis-Schema-Discovery liefern starke Validatoren über ihre
bereits autorisierte öffentliche JSON-Darstellung. Ein passendes `If-None-Match` erhält erst
nach Token-, Scope-, Queue- und Repository-Prüfung eine leere `304`-Antwort; Capability-
Discovery bewirbt den Vertrag und alle vier Pfade maschinenlesbar. `Cache-Control: no-store`
bleibt bestehen.

development.external_agent_job_state_contract.v1 -> IMPLEMENTED; Capability-Discovery und
Jobdarstellung weisen alle öffentlichen Zustände, die terminalen Polling-Enden und die einzige
zustandsseitig zulässige Abbruchaktion maschinenlesbar aus. Methode, Pfadvorlage und benötigter
Scope werden veröffentlicht, ohne die erneute Token-, Agenten-, Repository- und Queue-Prüfung zu
ersetzen.

development.external_agent_result_receipt.v1 -> IMPLEMENTED; Capability-Discovery und ein
authentifizierter JSON-Schema-Endpunkt veröffentlichen den begrenzten öffentlichen
Worker-Ergebnisvertrag. Dieselbe Pydantic-Struktur validiert jede Ausgabe; beschädigte oder
nicht vertragskonforme interne Run-Daten liefern fail-closed keinen Teil-Receipt. Hostpfade,
Befehle, Testausgaben, Statusmeldungen, Worker-IDs und interne Fehlerdetails bleiben privat.

development.external_agent_error_contract.v1 -> IMPLEMENTED; jede JSON-Fehlerantwort der
unterstützten `/api/v1/`-Routen behält HTTP-Status und menschenlesbare Meldung bei und ergänzt
eine stabile Vertragsversion sowie einen maschinenlesbaren Top-Level-Code. Authentifizierungs-,
Body-, Schema-, Scope-, Repository-, Queue-, Paginierungs-, Jobstatus-, Abbruch- und
Routingfehler sind ohne Textauswertung unterscheidbar. Fremde Jobs bleiben neutral als
`job_not_found` verborgen; Tokens, Eingabewerte, Hostpfade und interne Ausnahmearten werden
nicht in Codes gespiegelt.

development.external_agent_method_error_contract.v1 -> IMPLEMENTED; nicht unterstützte
Methoden im Namespace `/api/v1/` verwenden denselben versionierten Fehlervertrag mit dem
stabilen Code `method_not_allowed` und nicht wiederholbaren Retry-Metadaten. HTTP 405,
`Allow: GET, POST`, die neutrale Meldung und der bodylose `HEAD` bleiben erhalten; andere
Webpfade behalten ihren begrenzten generischen Methodenfehler. Capability-Discovery und der
Produktions-Container-Smoke prüfen den neuen Code ohne Authentifizierungs-, Agenten-,
Repository-, Queue- oder Jobgrenzen zu verändern.

development.external_agent_idempotency_outcome.v1 -> IMPLEMENTED; jeder erfolgreiche Submit
kennzeichnet maschinenlesbar und versioniert, ob er einen Job neu eingereiht oder einen bereits
angenommenen identischen Auftrag wiedergegeben hat. Die Queue entscheidet dies atomar in ihrer
bestehenden Schreibtransaktion; HTTP 202, Jobdarstellung, Idempotenz-, Agenten-, Repository- und
Admission-Grenzen bleiben unverändert.

development.external_agent_admission_policy.v1 -> IMPLEMENTED; Capability-Discovery
veröffentlicht einen versionierten Snapshot der aktuell erlaubten Image-Digests sowie Ressourcen-,
Laufzeit-, Queue-, Versuch- und Stundenlimits. `snapshot_only` und
`final_submit_revalidates` weisen ausdrücklich aus, dass weder Kapazität noch Quote reserviert
wird; Preflight und Submit erzwingen weiterhin die jeweils aktuelle Policy und alle
Berechtigungsgrenzen.

development.external_agent_cancel_idempotency.v1 -> IMPLEMENTED; ein erster erfolgreicher
Abbruch kennzeichnet den atomaren Zustandswechsel mit `cancellation.replayed=false`. Die sichere
Wiederholung desselben bereits abgebrochenen Jobs liefert bei unveränderten Zugriffskontrollen
`replayed=true`, ohne ein weiteres Queue- oder Verlaufsevent anzulegen. Geleaste, laufende,
erfolgreiche und fehlgeschlagene Jobs bleiben echte Abbruchkonflikte.

development.external_agent_retry_contract.v1 -> IMPLEMENTED; alle unterstützten externen
Fehlerantworten unterscheiden maschinenlesbar dauerhafte von vorübergehenden Ablehnungen. Volle
Queue und Stundenlimit sind retryable; nur das deterministisch berechenbare Stundenlimit liefert
eine begrenzte Wartezeit samt `Retry-After`. Fehlercodes, HTTP-Status, Meldungen und sämtliche
Zugriffskontrollen bleiben unverändert.

product.cooperative_ai.acceptance_baseline.v1 -> IMPLEMENTED; ein vor Candidate-Entwicklung
eingefrorener, versionierter Korpus deckt Ideenentwicklung, dokumentgestützte Analyse und einen
begrenzten Code-Prototyp ab. Jeder Fall bindet Definition of Done, Datenklasse, erlaubte
Werkzeuge und Zeit-, Aufruf-, Kosten- sowie Ausgabegrenzen. 15 gewichtete Kriterien und der
kanonische SHA-256-Hash binden das Mock-Baseline-Receipt an exakt diesen Korpus. Die Simulation
verfehlt 12 Kriterien und erreicht `0.1778`; sie kennzeichnet dies ausdrücklich als
`simulation-baseline-only`, belegt keinen Qualitätsgewinn und führte keine externen Aufrufe aus.

product.commander.goal_and_alternatives.v1 -> IMPLEMENTED; der vorhandene Planner trennt im
selben Modellaufruf gewünschtes Ergebnis und ausdrücklich verlangtes Vorgehen. Bei geeigneten
komplexen Aufgaben bindet ein validierter Vertrag zwei bis drei unterschiedliche Optionen,
Nutzen, Nachteil, entscheidende Unsicherheit, Empfehlung und kleinsten messbaren Versuch. Bei
direkten Aufgaben bleibt das Ideenlabor leer. Unvollständige oder widersprüchliche Workshops
fallen sichtbar auf `analysis_status=fallback` zurück; sie werden weder teilweise übernommen
noch als vollständiger Variantenvergleich ausgegeben. Critic und Synthesizer erhalten dieselbe
Struktur, und das CLI-JSON veröffentlicht sie. Der Aufrufdeckel und die Anzahl der
Planner-Aufrufe bleiben unverändert.

security.web.per_response_csp_nonce.v1 -> IMPLEMENTED; jede HTML-Antwort erhält einen frischen,
URL-sicheren Nonce, der exakt mit dem einzigen eingebetteten Skript übereinstimmt. JSON-,
`304`- und statische Asset-Antworten veröffentlichen keinen Nonce und sperren Skripte mit
`script-src 'none'`; alle übrigen CSP- und Security-Header-Grenzen bleiben unverändert.

security.web.nonce_bound_inline_styles.v1 -> IMPLEMENTED; derselbe frische Antwort-Nonce bindet
auch den einzigen eingebetteten Stylesheet-Block. Feste Darstellungsregeln liegen statt in
`style`-Attributen in benannten CSS-Klassen; `style-src 'unsafe-inline'` entfällt. Nicht-HTML-
Antworten sperren Styles mit `style-src 'none'`, ohne API-, Cache- oder Auth-Verträge zu ändern.

security.web.cross_origin_response_isolation.v1 -> IMPLEMENTED; HTML-, JSON-, `304`- und
statische Asset-Antworten setzen einheitlich COOP und CORP auf `same-origin`, fordern einen
origin-spezifischen Agent-Cluster an und sperren veraltete Cross-Domain-Policy-Dateien. Der
Produktions-Container-Smoke prüft jeden Header exakt einmal; CSP-, Cache-, Session-, API- und
Authentifizierungsverträge bleiben unverändert.

security.web.cross_origin_embedder_policy.v1 -> IMPLEMENTED; HTML-, JSON-, `304`-, Asset- und
Methodenfehlerantworten setzen COEP exakt einmal auf `require-corp`. Zusammen mit COOP
`same-origin` vervollständigt dies die dokumentseitige Cross-Origin-Isolation; eigene Assets
senden weiterhin CORP `same-origin`. CSP-, Cache-, Session-, API-, Provider- und
Deploymentverträge bleiben unverändert.

security.web.logout_origin_cleanup.v1 -> IMPLEMENTED; ein erfolgreicher, CSRF-geschützter
Logout widerruft weiterhin die serverseitige Session und lässt das `HttpOnly`-Session-Cookie
sofort ablaufen. Zusätzlich fordert die Antwort mit `Clear-Site-Data` die Löschung von Cache,
Cookies und Origin-Storage an. Der Header bleibt auf diesen erfolgreichen Pfad begrenzt; der
Produktions-Container-Smoke prüft auch die anschließende Ablehnung des widerrufenen Tokens.

security.web.hsts_policy.v1 -> IMPLEMENTED; Antworten setzen
`Strict-Transport-Security` ausschließlich, wenn sichere Session-Cookies aktiviert sind. Der
Standardwert beträgt ein Jahr und ist auf 0 bis zwei Jahre begrenzt; `includeSubDomains` und
`preload` bleiben bewusst aus. Lokale HTTP-Entwicklung mit deaktivierten Secure-Cookies erhält
keinen HSTS-Header. Der Produktions-Container-Smoke prüft den exakten Header auf allen
Antwortklassen.

security.web.http_method_rejection.v1 -> IMPLEMENTED; nicht unterstützte HTTP-Methoden werden
einheitlich ohne Eingabespiegelung als `405 Method Not Allowed` mit `Allow: GET, POST`,
begrenztem JSON und dem vollständigen Sicherheitsheader-Vertrag abgewiesen. `HEAD` bleibt
abgewiesen und unterdrückt protokollgerecht den Body; der Produktions-Container-Smoke prüft
denselben Vertrag auf `TRACE`.

security.web.http_parser_error_contract.v1 -> IMPLEMENTED; HTTP-Parserfehler behalten
ihre Statuscodes 400, 414, 431 und 505, liefern aber neutrales JSON ohne Request-, Versions-
oder Headerspiegelung und den vollständigen Sicherheitsheader-Vertrag. Fehlerhafte Versionen
erhalten eine lesbare HTTP/1.0-Antwort; HEAD unterdrückt den Body und die Verbindung wird
geschlossen. Regressionen und Produktions-Container-Smoke prüfen diesen Vertrag.

security.web.request_correlation_id.v1 -> IMPLEMENTED; jede Webantwort trägt genau eine
serverseitig erzeugte, zufällige `X-Request-ID`. Clientwerte werden nicht übernommen. Dieselbe
ID verbindet Antwortheader, Zugriffslog und die neutrale Referenz interner Fehler, ohne
Ausnahme-, Eingabe- oder Nutzdaten zu veröffentlichen; der Produktions-Container-Smoke prüft
alle bereits abgedeckten Antwortklassen.

ops.ci.node24_action_runtime -> IMPLEMENTED; alle Workflow-Verwendungen der offiziellen,
JavaScript-basierten First-Party-Actions sind unveränderlich auf Node.js-24-Releases gepinnt:
`actions/checkout` v7.0.1, `actions/setup-python` und `actions/setup-node` v7.0.0 sowie
`actions/upload-artifact` v6.0.0. Python 3.12, Node.js 22, Trigger, Caches, Berechtigungs-,
Environment-, Secret-, Build-, Preflight-, Backup- und Deployverträge bleiben gleich.

ops.cloudflare_toolchain_dependency_security.v1 -> IMPLEMENTED; Wrangler ist exakt auf
`4.145.0` festgesetzt. Das Lockfile bindet dadurch Miniflare `5.20260930.0-alpha`, Sharp
`0.35.4` und Undici `7.29.1`; der vollständige npm-Audit meldet keine bekannten Funde mehr.
Eine Regression prüft die direkten und transitiven Pins. Die Abhängigkeiten bleiben reine
Entwicklungs-/CI-Werkzeuge; Worker-, Container-, Provider-, Secret- und Deploymentverträge
ändern sich nicht.

ops.cloudflare_toolchain_dependency_security.v2 -> IMPLEMENTED; ein Root-Override ersetzt das
von Miniflare deklarierte Sharp `0.35.4` im tatsächlich installierten Baum reproduzierbar durch
das gegen `GHSA-wq5f-xc86-pv6w` / `CVE-2026-96889` gepatchte Sharp `0.35.5`. Lockfile,
Regression und isoliertes `npm ci` binden die aufgelöste Version; vollständiger und
Produktionsabhängigkeits-Audit melden keine Funde. Wrangler, Miniflare, Undici, Worker-,
Container-, Secret-, Provider- und Deploymentverträge bleiben unverändert.

development.local_qwen25_coder_runtime -> IMPLEMENTED; ein separater Compose-Override verbindet
TankAI über den vorhandenen OpenAI-kompatiblen Adapter mit Qwen2.5-Coder-7B-Instruct Q4_K_M.
Serverimage und Modellrevision sind unveränderlich gebunden, TankAI wartet auf den eingebauten
`llama.cpp`-Healthcheck, und Port 8080 bleibt im internen Compose-Netzwerk. Dies ist kein
Host-Readiness-, Provider-, Produktions- oder Deployment-Receipt.

development.local_qwen25_coder_model_integrity -> IMPLEMENTED; ein einmaliger Init-Dienst ohne
`privileged`-Modus akzeptiert nur HTTPS, lädt das Modell in eine temporäre Datei, prüft
die gebundene SHA-256-Prüfsumme und installiert es erst danach atomar. Auch ein bereits
vorhandenes Modell wird vor jedem `llama.cpp`-Start erneut geprüft; Abweichungen blockieren die
Startkette fail-closed. Derselbe Check umschließt den Serverprozess, sodass auch ein automatischer
Container-Neustart die Prüfung nicht umgehen kann. Dies ist kein Modelldownload-, Host- oder
Runtime-Receipt.

ops.development.single_host_runner_bootstrap.readonly_doctor -> IMPLEMENTED; der Doctor prüft
Linux/WSL2, ein dediziertes nicht-root Konto, Mindestressourcen, das vollständige lokale
Speicherlayout, verbotene Netzwerk-/Windows-Dateisysteme sowie Linux-, Rootless- und Cgroup-v2-
Eigenschaften von Docker/Podman und erzeugt dabei nur einen JSON-Receipt.

ops.development.single_host_runner_bootstrap.configuration_readiness -> IMPLEMENTED; ein
Owner-/Admin-Befehl prüft den gemeinsamen gespeicherten Vertrag aus aktiver Queue-Policy,
weiterhin gültiger Repository-Bindung, einreichungsberechtigtem Service-Agenten und einem nicht
abgelaufenen `jobs:read`-/`jobs:submit`-Token mit Repository-Überschneidung. Der JSON-Receipt
enthält nur aggregierte Zähler, aktiviert keinen Prozess und ersetzt weder Host-Receipt noch
Submit-Admission.

Diese repositoryseitigen Nachweise schließen das übergeordnete Production-Gate nicht. Sie dürfen
nicht als Live-Provider-, Deployment- oder laufender Runner-Receipt umgedeutet werden.

0.7 Aktives Gate

Das nächste aktive Gate ist:

ops.production.live_provider_readiness

Begründung: Die produktive Web-/Container-Infrastruktur ist live, die aktuelle
Containerkonfiguration nutzt aber weiterhin TANKAI_LLM=mock. Der nächste sinnvolle Schritt ist
deshalb nicht ein weiterer blinder Deploy, sondern die kontrollierte Vorbereitung eines echten
serverseitigen Providerbetriebs.

Dieses Gate ist zunächst lesend und vorbereitend. Es muss mindestens klären:

welche Live-Provider für Hauptmodell und unabhängigen Critic freigegeben werden sollen,

welche serverseitigen Secret-Namen und Modell-IDs dafür benötigt werden, ohne Secret-Werte in
Logs oder Receipts zu schreiben,

welche Kosten-, Token-, Laufzeit- und Rate-Limits vor dem ersten Live-Providerlauf gelten,

ob die geforderte Trennung von Hauptmodell und Critic tatsächlich erfüllbar ist,

welcher Suchprovider und welche Evidence-Regeln für produktive Recherche gelten,

welcher minimale kontrollierte Live-Smoke-Test nach der Konfiguration ausgeführt wird,

welcher Rollback den Stand wieder auf den verifizierten Mock-/Hashing-Betrieb oder den vorherigen
Worker-/Containerstand zurückführt.

Die repositoryseitigen Vorarbeiten dafür sind durch PRs #26 bis #29 abgeschlossen und werden
nicht wiederholt. Issue #25 bleibt offen, weil folgende Schritte von externer Konfiguration oder
einer neuen konkreten Autorisierung abhängen:

die ausdrückliche Auswahl der produktiven Hauptmodell-, unabhängigen Critic- und optionalen
Search-Provider samt Modell-IDs,

die reine Anwesenheitsprüfung der dafür benötigten Production-Secret-Namen,

ein aktueller manueller Readiness-Receipt für den dann gewählten Vertrag,

ein separat autorisierter, kostenbegrenzter Live-Smoke und gegebenenfalls ein neuer Deploy.

Der Rest dieses Gates ist deshalb EXTERN BLOCKIERT. Unabhängige sichere Entwicklungsarbeit bleibt
zulässig. Für ops.development.single_host_runner_bootstrap sind der read-only Host-Doctor und der
nicht aktivierende Konfigurations-Receipt repositoryseitig IMPLEMENTIERT. Der konkrete Host und
seine tatsächliche Workspace-Konfiguration bleiben OFFEN, bis beide Receipts auf einem
dedizierten nicht-root Linux- oder WSL2-Host mit rootless Docker/Podman vollständig PASS melden.
Dieser Pfad veröffentlicht keinen Runtime-Socket und aktiviert ohne Operatorentscheidung weder
Queue noch externe Agenten.

Das Gate selbst autorisiert weder das Setzen neuer Secret-Werte noch einen weiteren
Production-Deploy noch kostenpflichtige Modellaufrufe.

0.8 Getrennte Autorisierungsgrenzen

Die für Deploy #4 erteilte Freigabe war an exakt
d7edb12b764310f00804c724ad6d3b4bbc96b54a gebunden und ist durch diesen Deploy verbraucht.

Jeder spätere Production-Deploy benötigt erneut:

den dann aktuellen exakten main-SHA,

erfolgreiche verpflichtende CI für genau diesen SHA,

einen aktuellen Production Preflight,

die erforderlichen Runtime-/Provider-Receipts,

einen klaren Rollback-Pfad,

eine neue ausdrückliche Deploy-Autorisierung für genau diesen Stand.

Ein Merge, erfolgreiche CI, ein bestandener Preflight, ein früherer erfolgreicher Deploy oder eine
vorhandene Produktionsumgebung ist keine automatische Autorisierung für den nächsten Deploy.

Auch das Setzen oder Austauschen produktiver Provider-Secrets und das Aktivieren kostenpflichtiger
Live-Provider sind eigene Produktionsmutationen und werden nicht aus diesem Dokument abgeleitet.

0.9 Toolblocker-Vertrag

Wenn GitHub, eine Container-Runtime, Cloudflare, ein Provider oder eine externe Plattform nicht
erreichbar ist, wird der genaue Blocker mit Zeitpunkt und Fehlermeldung dokumentiert.

Danach werden in dieser Reihenfolge geprüft:

ein repositorygestützter oder lokaler Fallback,

ein deterministischer alternativer Runner,

die Implementierung oder Härtung der fehlenden Automatisierung,

ein unabhängiger sicherer Code-, Test- oder Dokumentationstask.

Ein Toolblocker darf ein einzelnes Gate offenhalten. Er darf den Gesamtplan nicht als beendet
markieren, solange ein sicherer ausführbarer Task existiert.

0.10 Unmittelbare Ausführungsreihenfolge

Für unabhängige Produktentwicklung gilt zusätzlich die priorisierte Nutzenfolge in 0.11.5;
P1 ist repositoryseitig abgeschlossen. Die erste P2-Scheibe ist repositoryseitig umgesetzt;
die Messung des vollständigen P2-Candidate gegen den eingefrorenen Korpus bleibt aktiv. Die
folgenden Betriebs- und Produktionsgates
bleiben bestehen und werden dadurch weder übersprungen noch erneut implementiert.

1. Die in PRs #26 bis #29 abgeschlossenen repositoryseitigen Live-Provider-Verträge nicht
   wiederholen. Issue #25 bleibt für die externen Konfigurations- und Autorisierungsschritte offen.
   Zusätzlich müssen die in 0.11.7 und 0.11.8 benannten internen Pilot-Vorgates für Geldbudget,
   Persistenz und Quellenmodus geschlossen werden; vorhandene Aufruflimits ersetzen sie nicht.

2. Erst nach einer ausdrücklichen Provider-/Modellentscheidung die benötigten serverseitigen
   Provider- und Critic-Secret-Namen auf Anwesenheit prüfen. Die aktuelle Readiness-Prüfung
   verlangt zusätzlich Brave oder Tavily mit passendem Search-Secret; ein Pilot ohne bezahlte
   Suche benötigt zuerst den in 0.11.8 beschriebenen geprüften Quellenmodus. Danach einen
   manuellen Readiness-Receipt erzeugen; keine Secret-Werte ausgeben.

3. Parallel zum extern blockierten Provider-Gate den Single-Host-Development-Runner ausschließlich
   auf einem dedizierten nicht-root Linux-/WSL-Prozess mit rootless Runtime vorbereiten. Queue,
   Auth-Datenbank, Repositories, Worktrees und Fence-State bleiben auf lokalem persistentem
   Dateisystem; der Webprozess erhält keinen Container-Runtime-Socket. Danach den rein lesenden
   Host-Receipt mit `python -m tankai.dev_orchestrator.host_readiness --data-root /srv/tankai`
   erzeugen und nur bei `ready=true` fortfahren.

   Der lokale Qwen2.5-Coder-Compose-Pfad darf auf diesem Host erst nach ausreichender RAM-/
   Speicherprüfung gestartet werden. Sein Init-Dienst muss das gebundene oder ausdrücklich
   ersetzte Modell vor jedem Serverstart per SHA-256 prüfen; erst danach folgen der
   `llama.cpp`-Healthcheck und TankAI. Der Serverprozess muss durch denselben Check gestartet
   werden, damit eine Container-Restart-Policy keinen Bypass erzeugt. Dieser Vertrag ersetzt weder
   den Host-Doctor noch die getrennten Queue-, Repository- und Service-Agent-Gates.

4. Nach erfolgreichem Runtime-Doctor die gespeicherte Workspace-Konfiguration mit dem
   Owner-/Admin-Befehl `bootstrap-readiness` prüfen. Nur bei `ready=true` sind aktive Policy,
   gültige Git-Registrierung und ein nicht abgelaufener, passend gescopter Service-Agenten-Token
   gemeinsam belegt. Der externe Programmieragent liest danach den in den Capabilities
   beworbenen v1-Job-Schemavertrag, korrigiert abgewiesene Payloads anhand der begrenzten
   strukturierten Fehlercodes und kann erst dann einen lokal vorvalidierten, eng begrenzten
   v1-Job übergeben; der Submit validiert alle Gates erneut.
   Vor dem Preflight wählt der Agent aus dem versionierten `queue_policy`-Snapshot ein tatsächlich
   freigegebenes Image und begrenzt Ressourcen und Laufzeit; der Snapshot reserviert nichts.
   Seine versionierte Antwort unterscheidet mit `idempotency.replayed` eine neue Einreihung von
   der atomaren Wiedergabe desselben bereits angenommenen Auftrags; beide Fälle bleiben HTTP 202.
   Bei einer Ablehnung wertet der Agent `retryable` aus. Eine veröffentlichte
   `retry_after_seconds`-Wartezeit wird eingehalten; bei `null` verwendet er begrenzten Backoff
   und beobachtet Queue-Zustände. Dauerhafte Fehler werden korrigiert statt unverändert wiederholt.
   Den weiteren Ablauf liest der Agent über den in `job_monitoring` beworbenen History-Pfad und
   kann dessen Antwort mit dem dort veröffentlichten `limit` auf die neuesten 1 bis 100
   öffentlichen Zustandswechsel begrenzen. Fremde Agenten-Jobs und interne Queue-Ereignisdetails
   bleiben verborgen.
   Die dort ebenfalls beworbene Jobliste wird bei mehr als 100 eigenen Aufträgen über den
   begrenzten `next_cursor` vollständig seitenweise gelesen. Bei mehreren freigegebenen
   Repositories kann sie mit einer ID aus `repository_ids` eingeschränkt werden; derselbe Filter
   bleibt über alle Cursor-Seiten erhalten. Für gezieltes Polling begrenzt der Agent dieselbe
   Liste optional mit einem unter `job_monitoring.filters.allowed_states` beworbenen `state`
   oder alternativ mit `terminal=true|false` auf abgeschlossene beziehungsweise aktive Jobs;
   nach einem Zustandswechsel und dadurch ungültigem Cursor beginnt er ohne Cursor neu.
   Capability-, Repository- und beide Schema-Discovery-Antworten werden mit dem unter
   `discovery.conditional_get` beworbenen Validator bedingt gelesen; eine `304`-Antwort folgt
   ausschließlich nach erneuter Zugriffsprüfung.
   Einzelstatus und Verlauf werden danach mit dem beworbenen `ETag` bedingt gepollt; eine leere
   `304`-Antwort bedeutet ausschließlich, dass sich die öffentliche Darstellung seit dem
   mitgesendeten Validator nicht geändert hat.
   Das Polling endet ausschließlich bei `terminal=true`; einen Abbruch versucht der Agent nur
   bei vorhandenem `jobs:cancel`-Scope und dem im Zustandsvertrag ausgewiesenen Zustand
   `queued`. Geht die erfolgreiche Abbruchantwort verloren, wiederholt er denselben Aufruf und
   unterscheidet über `cancellation.replayed`, ob der Zustandswechsel bereits erfolgt war. Der
   Server validiert alle Grenzen trotzdem bei jedem Versuch erneut.

5. Für einen späteren Live-Provider-Schritt vollständige CI, Runtime-Smoke und Production
   Preflight für den dann aktuellen exakten main-SHA wiederholen. Einen Deploy nur nach neuer
   exakter Autorisierung ausführen.

6. Nach einem Live-Provider-Deploy einen begrenzten externen Funktionstest mit Kostenlimit,
   unabhängiger Fehlerprüfung und vollständigem Receipt ausführen. Erst dieser Nachweis darf einen
   realen produktiven Modellpfad als VERIFIED markieren.

0.11 Produktlinie und historische Vision

Die verbindliche Zielrichtung bleibt:

TankAI Web -> TankAI Core -> TankAI Model Family -> TankBot/TankStation.

Web bildet Bedienung, Identität, Beobachtung und sichere Auslösung kontrollierter Abläufe ab.

Core bildet den deterministischen Steuerungs-, Zustands-, Capability-, Ownership- und
Prüfvertrag.

Die Model Family beschreibt die schrittweise kontrollierte Auswahl und Entwicklung eigener
Router-, Critic-, Core-, Code- und weiterer spezialisierter Modelle.

TankBot und TankStation sind Produktausprägungen auf Basis der belegten Web-, Core- und
Modellverträge.

Diese Vision bestimmt die Richtung. Sie ist keine Behauptung, dass jede Ebene heute bereits
implementiert oder produktiv betrieben wird.

0.11.1 Richtungsentscheidung: eigenes kooperierendes KI-System
Planungsrevision: 2026-10-09.1; durch Nutzerauftrag in dieser Sitzung festgelegt.
Status: verbindliche Zielrichtung und priorisierte Entwicklungsplanung; kein neuer
Implementierungs-, Trainings-, Host- oder Produktionsnachweis.

TankAI ist das eigene, zusammenhängende KI-System mit eigener Identität, Commander,
Projektgedächtnis, Werkzeugverträgen und Ergebnisprüfung. Externe KI-Modelle und selbst
betriebene Modelle sind austauschbare Fähigkeiten dieses Systems. Ein API-Anschluss ist mit
dieser Produktidentität vereinbar, überträgt aber weder Eigentum noch Trainingsrechte am
Anbietermodell. Ein selbst betriebenes offenes Modell wird nicht als selbst entwickeltes
Grundmodell bezeichnet.

Beide Modellpfade sind Zielumfang: externe APIs UND eigene Modellinferenz. Es gibt keine
Pflicht, dafür vorab ein großes Grundmodell von null zu trainieren. Bestehende Adapter,
Commander-/Agentenmodule, Memory-Verträge, Tool Fabric und External Agent Gateway werden
weiterentwickelt; parallele Auth-, Queue-, Memory- oder Providerarchitekturen sind zu vermeiden.
Die Modellfamilie aus Abschnitt 10 bleibt der schrittweise Ausbaupfad.

Produktleitbild: TankAI versteht das eigentliche Ziel, schlägt bessere Wege vor, organisiert
passende Fähigkeiten und führt die Arbeit bis zu einem überprüfbaren Ergebnis.
Leitsatz: Nicht nur dieselben 100 Meter schneller laufen; prüfen, ob ein anderer Weg oder das
Vermeiden unnötiger Arbeit das Ziel besser erreicht. Eine Alternative darf ausdrückliche
Nutzeranforderungen nicht stillschweigend ersetzen. Überlegenheit wird anhand erledigter
Aufgaben, Qualität, Kosten und Zeit gemessen, nicht aus Agentenzahl oder Modellnamen abgeleitet.

0.11.2 Produktfähigkeiten, die den nächsten Ausbau bestimmen

A. Zielklärung und bessere Lösungswege
Der Commander unterscheidet gewünschtes Ergebnis, ausdrücklich verlangtes Vorgehen,
Randbedingungen und Definition of Done. Bei relevantem Nutzen entwickelt er Alternativen und
erklärt Aufwand, Unsicherheit und Konsequenzen. Notwendige Rückfragen werden gezielt gestellt;
unabhängige autorisierte Arbeit läuft weiter. Keine unnötigen Alternativen bei trivialen Aufgaben.
Abnahme: Vergleich gegen dieselben Aufgaben ohne Alternativplanung; Bewertung von Zielerfüllung,
vermeidbaren Schritten und Einhaltung ausdrücklicher Anforderungen.

B. Entscheidungsfähiges Projektgedächtnis
Bestehende Speicherklassen um nachvollziehbare Entscheidungsbezüge erweitern: Ziel,
Entscheidung, Begründung, Quelle, Zeitpunkt, Gültigkeit, offene Annahmen, verworfene Versuche und
bestätigter nächster Schritt. Widersprüche und veraltete Informationen werden kenntlich gemacht.
Speicherung bleibt nutzer-/workspacegebunden, einsehbar, korrigierbar und löschbar.
Abnahme: eine unterbrochene Aufgabe mit gespeicherter Entscheidung korrekt fortsetzen; eine
überholte Annahme erkennen; fremde Projektinformationen zuverlässig ausgeschlossen halten.
Vor einer Schemaänderung Migration und Rückwärtskompatibilität separat planen.

C. Ideenlabor
Für geeignete komplexe Ideen die Perspektiven Erfinder, Kritiker, Praktiker und Prüfer nutzen.
Ergebnis: wenige begründete Varianten, entscheidende Unsicherheit, empfohlener Weg und kleinster
aussagekräftiger Versuch. Rollen können ein Modell mehrfach oder mehrere Modelle verwenden.
Unabhängige Prüfung wird nur bei tatsächlich unabhängigem Modell-/Providerpfad behauptet.
Abnahme: Varianten enthalten überprüfbare Unterschiede und einen ausführbaren Versuch;
kein Konsens mehrerer Rollen wird ohne externe Belege als Wahrheit behandelt.

D. Ausführung bis zum belegten Abschluss
Bestehende Goal-/Run-Zustände, Queue-/Gateway-Verträge und Receipts verwenden. Ein Auftrag
enthält Abnahmekriterien, erlaubte Werkzeuge, Datenklasse, Budget und Abbruchbedingungen.
Zwischenstände überstehen Unterbrechungen. Vorgeschlagen, ausgeführt, geprüft und veröffentlicht
bleiben unterscheidbare Zustände. Fehlende Pflichtschritte verhindern completed.
Abnahme: ein begrenzter Arbeitsablauf erzeugt ein nutzbares Artefakt, besteht seine Prüfungen und
lässt sich nach Neustart ohne doppelte externe Wirkung fortsetzen.

E. Fähigkeitsrouting und geprüfte Wiederverwendung
Routing entscheidet zwischen gültigem gespeicherten Ergebnis, deterministischem Werkzeug,
kleinem eigenen Modell und externem Spezialmodell. Fähigkeiten werden anhand realer
Verfügbarkeit, Datenklasse, Qualität, Latenz und Kosten gewählt. Wiederverwendung prüft
Eigentum, Quellenbezug, Aktualität und Kontext; private Ergebnisse werden nicht global geteilt.
Fallbacks respektieren dieselben Daten- und Budgetgrenzen. Nicht jede Anfrage startet ein Team.
Abnahme: Vergleich mit einer festen Baseline einschließlich Cache-Veraltung, Providerausfall,
Budgeterschöpfung und Verweigerung eines unzulässigen Fallbacks.

F. Kontrollierte Verbesserung aus Korrekturen
Korrekturen zunächst als nachvollziehbare Kandidaten für Präferenz, Vorlage, Verfahren, Routing
oder Modellanpassung erfassen. Persönliche Vorlieben bleiben persönlich. Gedächtnisänderung,
Prompt-/Verfahrensänderung und Training sind getrennte Vorgänge. Private Rohdaten werden nicht
automatisch zu Trainingsmaterial. Abschnitt 9 mit eingefrorenen Evals, Promotion und Rollback
bleibt verbindlich.
Abnahme: ein korrigierter Fehler wird auf unabhängigen Fällen seltener, ohne neue kritische
Regression; Candidate, Baseline und Entscheidung erhalten einen Receipt.

G. Vereinbarte Eigenständigkeit
Handlungsspielräume pro Workspace und Aufgabe definieren: erlaubte Werkzeuge, Repositorys,
Dateibereiche, Datenweitergabe, Modellaufrufe, Kosten und externe Mutationen. Innerhalb des
vereinbarten Rahmens Routinearbeit ausführen. Außerhalb davon den konkreten Schritt vorbereiten
und die erforderliche Entscheidung einholen. Ein Arbeitsauftrag erweitert keine Tokenscopes.
Abnahme: erlaubte Aufgaben laufen weiter; unzulässige Aktion, erschöpftes Budget und
entzogene Berechtigung werden vor der Wirkung gestoppt und nachvollziehbar ausgewiesen.

0.11.3 GitHub- und Cloudflare-Kompatibilität

Der Nutzer hat in dieser Sitzung klargestellt: mit "CloudChat" war Cloudflare gemeint.
Daraus entsteht kein zusätzlicher Dienst und keine neue Chat-Plattform.

GitHub bleibt die Source of Truth für Code, Masterplan und überprüfbare Änderungen im
Repository Reznap87/TankAICore. Jede Umsetzung wird als eng begrenzter Task mit bestehendem
Modulowner, PR, Tests und Receipt geführt. main-HEAD, PR-HEAD und tatsächlich deployter Commit
werden getrennt dokumentiert. Pflichtchecks test und cloudflare bleiben erforderlich.
Neue Entwicklungsaufgaben lesen zuerst den aktuellen Masterplan und offene Owner, damit
abgeschlossene Arbeiten und laufende PRs nicht dupliziert werden.

Cloudflare bleibt der bestehende Web-/Worker-/Container-Pfad. Der Masterplan dokumentiert
bereits einen verifizierten Infrastruktur-Deploy; "noch kein Server" beschreibt deshalb den
noch offenen dedizierten Runner-/Modellhost, nicht das Fehlen jeder Hosting-Infrastruktur.
Ein neuer Anbieter ist eine ergänzende, begründet auszuwählende Laufzeit, kein automatischer
Ersatz des Cloudflare-Pfads. Aktuelle Live-Readiness wird weiterhin durch aktuelle Receipts
bestimmt; dieser Planungsnachtrag führt keinen neuen externen Healthcheck aus.

API-Provider und selbst betriebene Modellendpunkte werden ausschließlich über serverseitige,
validierte Adapter eingebunden. Authentifizierung, Ownership, Capability-Discovery,
API-Versionen, Idempotenz, Retry-/Ergebnisverträge und Limits bleiben kompatibel.
Das External Agent Gateway dient externen Arbeitsaufträgen; ein Inferenzendpoint bleibt ein
Modelladapter. Beide Rollen dürfen nicht zu einer ungeschützten universellen Ausführung
zusammenfallen. Keine GPU-Ausführung im normalen Worker und kein Runtime-Socket im Webprozess.

Für jedes Inkrement: Python-/Core-Vertrag prüfen, TypeScript-/Worker-Vertrag prüfen,
Container-Build und Web-Smoke nach bestehender CI ausführen sowie den betroffenen
Adapter-/Gateway-Pfad testen. Eine inkompatible API- oder Schemaänderung benötigt eine
ausdrückliche Versionierungs- und Migrationsentscheidung; ältere freigegebene Clients dürfen
nicht stillschweigend brechen.

0.11.4 Hostingstrategie für API-KI und eigene Modelle

Drei Betriebsbereiche getrennt dimensionieren:
1. Cloudflare-Web-/API-Zugang mit TankAI Core und dauerhaftem Zustands-/Dateispeicher.
2. Isolierter Development-Runner mit persistentem Dateisystem und rootless Runtime nach 0.10.
3. Eigene Modellinferenz auf geeignetem CPU-/GPU-Host; Training als separater späterer Job.

Der bereits vorhandene lokale Qwen2.5-Coder-/llama.cpp-Compose-Pfad ist der erste belegte
Integrationsansatz für selbst betriebene Modelle. Er wird vor einer neuen GPU-Architektur
wiederverwendet und auf einem geeigneten Host geprüft. Repository-Implementierung beweist
keinen aktiven Modellserver und keine ausreichende Hardware.

Anbieterauswahl erst anhand eines benannten Modells und typischer Aufgaben: RAM/VRAM,
Kontextlänge, Parallelität, Startzeit, Tokens pro Sekunde, Verfügbarkeit, Datenregion, Lizenz,
Speicher, Administration, Wiederherstellung und Gesamtkosten messen. CPU-Inferenz für passende
kleine Modelle bleibt möglich. GPU nach Bedarf bei unregelmäßiger Last prüfen; dauerhaft
bereite GPU erst bei gemessenem Latenz-/Auslastungsvorteil. Kaltstart und Modellladezeit zählen
zum Nutzererlebnis und zur Rechnung.

Hetzner/OVHcloud sind Kandidaten für selbst verwaltete Hosts; verwaltete App-Plattformen und
GPU-Angebote wie Runpod, Modal oder Scaleway sind Vergleichskandidaten. Es gibt keine
Anbieterentscheidung durch diesen Nachtrag. Preise werden vor Buchung aktuell geprüft.
Getrennte Budgets für Basisbetrieb, API-Nutzung, GPU-Inferenz und Training führen.
Serverless beschreibt die Betriebsverantwortung, nicht die Abwesenheit von Servern.
Ein Speicherort in der EU begrenzt nicht automatisch die Datenwege externer KI-Aufrufe.

0.11.5 Priorisierte Umsetzung und überprüfbare Übergänge

P0 — Bestehendes Produktionsgate fortführen.
Owner: Issue #25 / ops.production.live_provider_readiness. Abgeschlossene PRs #26 bis #29
nicht erneut implementieren. Hauptmodell, unabhängigen Critic und optionalen Search-Pfad
auswählen, Budgets festlegen und vorhandenen Readiness-Vertrag anwenden. Ergebnis bleibt
EXTERN BLOCKIERT, bis die externen Entscheidungen und Receipts vorliegen.
Dieser Dokumentationsauftrag aktiviert weder Provider noch Queue noch Deploy.

P1 — Ersten durchgängigen Nutzenfall und Vergleichskorpus festlegen. REPOSITORYSEITIG UMGESETZT.
Capability: product.cooperative_ai.acceptance_baseline.v1.
Verantwortungsbereich: bestehender Commander-/Eval-Pfad; vor Vergabe vorhandene Owner prüfen.
Einen kleinen repräsentativen Korpus vor Candidate-Entwicklung einfrieren: Ideenentwicklung,
dokumentgestützte Analyse und begrenzte Code-/Prototypaufgabe. Abnahmekriterien, erlaubte
Werkzeuge, Datenklassen und Kosten-/Zeitobergrenzen pro Fall festlegen.
Artefakt: versionierter Korpus und Baseline-Receipt mit Fehlern und Messwerten.
Lokale Simulation darf Vertragsprüfungen liefern, aber keinen echten Qualitätsgewinn belegen.
Umgesetzt sind drei Fälle, 15 gewichtete Kriterien, feste Limits, Hashbindung und ein
maschinenlesbarer Mock-Receipt mit 12 verfehlten Kriterien und Score `0.1778`. P2 muss gegen
denselben Korpus gemessen werden; der Baseline-Hash darf nicht stillschweigend verändert werden.

P2 — Zielklärung und Ideenlabor in bestehendem Commander ausbauen. ERSTER CANDIDATE GEMESSEN.
Task: product.commander.goal_and_alternatives. Abnahme gemäß 0.11.2 A/C auf dem eingefrorenen
Korpus; unnötige Modellaufrufe und zusätzliche Latenz mitmessen. Kein zweiter Commander.
Umgesetzt ist der validierte Planner-Vertrag für Ergebnis, verlangtes Vorgehen, zwei bis drei
Optionen, Nutzen, Nachteil, entscheidende Unsicherheit, Empfehlung und kleinsten Versuch im
bereits vorhandenen Planner-Aufruf. Direkte Aufgaben erzeugen keine künstlichen Alternativen;
unvollständige Workshops werden als Fallback markiert. Der aktuelle providerfreie Mock-Candidate
durchläuft alle drei eingefrorenen Fälle vollständig, bindet seine Endartefakte per SHA-256 und
vergleicht dieselben 15 Kriterien gegen die P1-Baseline. Er verbessert den Score nicht:
`0.1778`, Delta `0.0`, null erfolgreiche Fälle und fünf simulierte Aufrufe je Fall. Der
Pilot-Aufrufdeckel ist damit im Candidate-Pfad eingehalten, ohne Plan-, Schritt- oder
Endprüfung zu entfernen. Ein nicht bestandenes Zwischenergebnis wird nicht mehr durch eine
zusätzliche Mock-Synthese wie eine fertige Antwort dargestellt. Damit ist die Budgetlücke
geschlossen, aber nicht die Qualitätslücke. Offen bleibt ein Candidate mit
nutzbaren, unabhängig bewerteten Ergebnissen innerhalb des strengeren Pilotbudgets.

P3 — Projektentscheidungen und Fortsetzung verlässlich verbinden.
Task: product.memory.decision_continuity. Bestehende Speicher-/Goal-Verträge verwenden;
Migration nur bei belegtem Bedarf. Abnahme gemäß 0.11.2 B/D einschließlich Neustart,
Korrektur, Löschung und Isolation. Kein zweites Gedächtnissystem.

P4 — Externe APIs und eigene Inferenz über denselben Steuerungspfad nachweisen.
Task: product.model_mesh.hybrid_acceptance. Bestehende Adapter und lokalen Qwen-Pfad
inventarisieren, fehlende Integrationsprüfung ergänzen, gleiche begrenzte Aufgaben über beide
Pfade ausführen und Fehler-/Budgetverhalten vergleichen. Live-Abnahme hängt von P0 bzw. einem
nachgewiesen bereiten eigenen Modellhost ab. Kein Hostingkauf allein zur Planerfüllung.

P5 — Vollständigen Arbeitsablauf mit Wiederaufnahme belegen.
Task: product.cooperative_ai.end_to_end. Beispiel: von einer gesprochenen oder geschriebenen
Geschäftsidee über belegte Recherche und nachvollziehbare Kalkulation zu einem prüfbaren,
lokal oder privat vorführbaren Prototyp. Spracheingabe ist ein gesondert zu prüfender Adapter;
Text bleibt der erste Abnahmeweg. Bestehende Tool-/Gateway-/Queue-Verträge benutzen.
Artefakt, Ausführung, unabhängige Prüfung, Gesamtkosten und Wiederaufnahme nach Unterbrechung
nachweisen. Öffentliche Veröffentlichung ist ein separater Schritt.

P6 — Kontrollierte Verbesserung und eigene Modellfamilie ausbauen.
Task: product.improvement.verified_feedback. Nur freigegebene Signale nutzen; erst Verfahren
und Routing verbessern, dann eigene Router-/Critic-/Core-Modelle nach Abschnitt 10 bewerten.
Trainingsbedarf aus gemessenen Schwächen ableiten. Keine automatische Selbstverbesserung oder
allgemeine Überlegenheit aus einzelnen Beispielen behaupten.

P1 ist unabhängig vom externen Rest von P0 abgeschlossen. P2 ist der aktive unabhängige
Produkt-Task. P2/P3 dürfen mit Vertrags- und
Simulationsprüfungen beginnen; echte Nutzen- und Hybridnachweise warten auf geeignete
Laufzeiten. Sicherheitsreparaturen bleiben priorisierbar. Nach bestandenen Sicherheitsgates
soll die nächste unabhängige Produktarbeit auf diese Nutzenfolge zurückführen.
Vor jedem Task bestehende Implementierung, Owner und offene PRs prüfen; die IDs oben sind
Planungseinträge und kein Nachweis angelegter Issues oder bereits laufender Arbeit.

0.11.6 Messbarer Erfolg und Autorisierungsgrenze

Fortschritt wird pro eingefrorenem Korpus ausgewiesen: tatsächlich abgeschlossene Aufgaben,
unabhängig bewertete Ergebnisqualität, unbelegte Aussagen, verletzte Anforderungen,
Wiederaufnahmeerfolg, kritische Isolation-/Berechtigungsfehler, Latenz und Gesamtkosten pro
erfolgreicher Aufgabe. Schwellenwerte werden vor dem jeweiligen Candidate festgelegt.
Die relevante Baseline ist ein einfacher geeigneter Einzelmodellpfad unter denselben
Randbedingungen. Zusätzliche Rollen müssen ihren Nutzen gegenüber dieser Baseline zeigen.

Der heutige Entwicklungsauftrag autorisiert die erste repositoryseitige P2-Vertragsscheibe mit
Tests und Dokumentation. Er aktiviert weder Modelle noch externe Laufzeiten und ersetzt keinen
späteren Qualitätsnachweis für den vollständigen P2-Candidate.
Hostbuchung, neue Abrechnung, Secretänderung, Trainingsjob, Live-Modellaufruf und
Produktionsdeployment benötigen die dafür vorgesehene konkrete Entscheidung.
Releasevertrag TankAI-Core-1.10.0-module-ownership und ProjectState Schema 6 bleiben gültig.
Der Reality Contract 5.7.45 und seine historischen Receipts werden durch diesen
Planungsnachtrag nicht rückwirkend umgeschrieben.

0.11.7 Verbindliches Start-Testbudget
Planungsrevision: 2026-10-11.1. Nutzerauftrag: Testbudget festlegen.
Status: Budgetentscheidung dokumentiert; technische Durchsetzung und Live-Aktivierung bleiben
vor dem ersten kostenpflichtigen Aufruf nachzuweisen.

Zweck: erster begrenzter TankAI-Livepilot mit externem Hauptmodell und unabhängigem Critic.
Keine automatische Verlängerung, kein automatisches Nachladen, keine Erhöhung durch Agenten.

Budget:
- Gesamter Pilot: höchstens 10,00 EUR.
- Laufzeit: sieben aufeinanderfolgende 24-Stunden-Zeiträume ab dem ersten ausdrücklich
  freigegebenen Live-Aufruf; Start und Ende als UTC-Zeitpunkte im Pilot-Receipt festhalten.
- Tagesgrenze: höchstens 2,00 EUR pro 24-Stunden-Zeitraum ab Pilotstart.
- Auftragsgrenze: höchstens 0,20 EUR für Hauptmodell, sämtliche Spezialisten, Critic,
  Synthese, Wiederholungen und Fallbacks zusammen.
- Warnung bei 5,00 EUR kumuliert; bei ausgeschöpftem oder nicht sicher bestimmbaren Restbudget
  keine weiteren kostenpflichtigen Aufrufe.
- Nur Owner-Testbetrieb: ein Auftrag gleichzeitig, höchstens 20 Aufträge je 24 Stunden und
  höchstens 50 im gesamten Pilot. Kosten-/Zeitgrenzen können den Pilot früher beenden.

Die 10,00 EUR sind ein Gesamtbetrag für zurechenbare API-Nutzung einschließlich anfallender
Steuern sowie konservativ berücksichtigter Währungs-/Zahlungsaufschläge. Abrechnungswährung,
Steuerbehandlung, aktuelle Modellpreise und konservative EUR-Umrechnung vor dem Start
festlegen. Falls Kostenbestandteile nicht belastbar begrenzbar sind, bleibt der Livepilot
gesperrt. Keine feste Zahl garantierter Aufgaben aus dem Budget ableiten.

Bereits bestehende Hosting-/Domainkosten gehören nicht zu diesem zusätzlichen Testbudget.
Neue Hostingbuchungen, GPU-Miete, Training, kostenpflichtige Such-/Audio-/Bild-/Videodienste und
externe bezahlte Werkzeuge sind nicht enthalten und werden durch diese Entscheidung nicht
freigegeben. Der erste Pilot nutzt Texteingabe und freigegebene bereitgestellte Inhalte.

Technische Zielgrenzen:
- höchstens fünf Modellaufrufe je Auftrag, einschließlich fehlgeschlagener Versuche,
  Wiederholungen und Fallbacks; unabhängige Ergebnisprüfung innerhalb dieser Obergrenze,
- höchstens 2.048 Ausgabetokens je Modellaufruf; bei geringerem Restbudget entsprechend weniger,
- konservativ höchstens 12.000 Eingabetokens je Aufruf inklusive Systemtext, Verlauf,
  Werkzeugergebnissen und bereitgestellten Inhalten; ohne sichere Tokenzählung/-obergrenze
  keinen kostenpflichtigen Aufruf starten,
- höchstens 30 Sekunden Request-Timeout je Modellaufruf und 120 Sekunden Gesamtfrist je
  Auftrag; ein Timeout kann dennoch abrechenbare Providerarbeit verursacht haben,
- vorhandene serverseitige Aufruf-/Rate-Limits verwenden und für den Pilot verschärfen.
  Die öffentlich dokumentierten Konfigurationsnamen sind TANKAI_LLM_MAX_CALLS_PER_RUN,
  TANKAI_LLM_MAX_TOKENS und TANKAI_LLM_TIMEOUT_SECONDS. Dieser Nachtrag setzt keine
  Produktionswerte und behauptet keinen bereits vorhandenen Eingabetoken- oder Euro-Guard.

Vor jedem kostenpflichtigen Request dessen maximale Kosten anhand des gültigen Modelltarifs
einschließlich aller abrechenbaren Tokenarten und Gebühren konservativ bestimmen. Diese Kosten
atomar gegen Auftrags-, Tages- und Gesamtbudget reservieren. Erst bei ausreichendem Restbudget
den Request senden. Concurrent Runs, Critic, Retry und Provider-Fallback müssen dieselbe
persistente Budgetführung nutzen. Nach bestätigter Abrechnung korrigieren; bei Timeout,
unbekanntem Verbrauch oder unklarem Abrechnungsstatus die Reservierung konservativ beibehalten.
Neustart, Modellwechsel und Benutzerwechsel dürfen den gemeinsamen Pilotdeckel nicht umgehen.
Anbieterwarnungen und reine Aufruflimits gelten nicht als Nachweis eines harten Euro-Stopps.
Ein Stopp verhindert neue Requests; laufende Providerarbeit wird nicht als kostenlos behauptet.

Umsetzung und Abnahme:
Owner bleibt Issue #25 für Live-Provider-Readiness. Den vorhandenen Budget-/Providerpfad vor
jeder Änderung inventarisieren. Fehlende monetäre Reservierung/Abrechnung ist ein konkreter
Vorgate-Task innerhalb dieses Pfads, keine neue unabhängige Queue oder zweite Providerarchitektur.
Mit lokalen deterministischen Tarifen und simulierten Verbrauchsdaten prüfen: Tages- und
Gesamtgrenze, gemeinsames Hauptmodell-/Criticbudget, gleichzeitige Requests, Timeout, Retry,
Fallback, Restart und veralteter/fehlender Tarif. Live-Readiness erst bei bestandenem Nachweis.
Vorhandene Aufruf-/Zeitfensterlimits allein erfüllen diese monetäre Abnahme nicht.

Bei geeigneter Konfiguration zunächst die Readiness-Prüfung ohne bezahlte Requests ausführen.
Ein erster Live-Smoke darf höchstens 0,20 EUR kosten und zählt vollständig zum Pilotbudget;
danach drei vorab definierte Aufgaben aus dem Vergleichskorpus bewerten. Pro Auftrag
Modell-IDs, Tokenverbrauch soweit bestätigt, konservative und bestätigte Kosten, Prüfresultat
und verbleibendes Budget ohne Geheimnisse protokollieren. Nach Pilotende Nutzung auswerten
und eine Fortsetzung gesondert entscheiden.

Diese Budgetfestlegung ist keine Aktivierung eines Providers, keine Secretänderung, kein
Deployment und keine Freigabe zum unmittelbaren Verbrauch der 10,00 EUR. Sie legt die
finanziellen und technischen Grenzen für die anschließend konkret freizugebende Livephase fest.

0.11.8 Leistbarkeit, ehrliche Qualitätsmessung und Projektprüfung
Prüfrevision: 2026-10-11.2. Nutzerauftrag: vorhandenen Stand prüfen, Fehler beheben und
leistbare, nützliche Intelligenz für möglichst viele Menschen als Richtung absichern.

Ergänzender Prüfbericht: [docs/PROJECT_AUDIT_2026-10-11.md](docs/PROJECT_AUDIT_2026-10-11.md).
Geprüfter main-Ausgangsstand: caccc601e6b04a8cc7bb5b5a24a47e514e1d290e,
Tree dd8a71ee775658509e2158cad236993c65c11a53; CI Run 38118605910 mit test und cloudflare
completed/success. Dieser aktuelle Auditbezug ersetzt keinen Production-Runtime-Nachweis
und ändert die oben als historische Ausgangsbezüge gekennzeichneten SHAs nicht.

Leitentscheidung: Die fachlichen Kernkriterien für Zieltreue, überprüfbare Ergebnisse,
Fehlerkennzeichnung und Datenrechte gelten für alle Nutzerangebote. Leistbarkeit wird durch
gemessene Kosten je erfolgreich erledigter Aufgabe, passende Fähigkeitswahl und geprüfte
Wiederverwendung entwickelt. Konkrete Endkundenpreise, Freikontingente und Nutzungslimits
bleiben bis zu belastbaren Stückkosten offen. Kein Versprechen unbegrenzter Maximalleistung.

AUD-01: Den providerfreien Baseline-Receipt an dieselbe vollständige Fall-, Kriterien- und
Budgetprüfung wie den Loader binden. Simulationskosten ohne externe Aufrufe verwerfen.
Die unveränderte Mock-Baseline bleibt 3/15 Kriterien, 12 verfehlt, gewichteter Score 0.1778;
das belegt den Ausgangspunkt, keine reale Modellintelligenz. Reparaturstatus und CI im PR prüfen.

AUD-02: Der bestehende P2-Owner liefert den vollständigen Candidate mit nutzbaren Artefakten
und Vergleich gegen denselben eingefrorenen Korpus. Ein JSON-Vertrag mit Varianten allein
beweist weder bessere Ideen noch fertige Arbeit. Qualität und Kosten gemeinsam abnehmen.

AUD-02-Zwischenstand am 12. Oktober 2026: Der aktuelle TankAI-Mock wurde tatsächlich über alle
drei Fälle ausgeführt. Der versionierte Candidate bewahrt die drei Endartefakte mit SHA-256,
vollständiger Kriterienbelegung, Laufzeit, fünf simulierten Aufrufen, Receiptzahl und null
externen Kosten. Der Vergleich ergibt unverändert `0.1778`, Delta `0.0`, null erfolgreiche
Fälle, `pilot_call_limit_met=true` und `pilot_eligible=false`. Der begrenzte Candidate-Pfad
verwendet genau einen Planschritt, behält Plan-, Schritt- und finale Critic-Prüfung bei und
spart nur den zusätzlichen LLM-Syntheseaufruf, wenn ein verifiziertes Einzelergebnis direkt
übernommen werden kann. Ohne verifiziertes Ergebnis liefert er fail-closed eine Sperrmeldung.
Dieser negative Befund ist ein reproduzierbarer
Ausführungsnachweis, aber kein Qualitätsgewinn. P2 bleibt bis zu einem fachlich erfolgreichen,
unabhängig bewerteten Candidate offen; den Korpus oder die Baseline nicht erleichtern.

AUD-02-Zwischenstand am 14. Oktober 2026: Für die acht menschlich zu bewertenden Kriterien kann
eine lokale Review-Vorlage erzeugt und nach unabhängiger Prüfung als Receipt validiert werden.
Sie bindet Korpus, Source-Revision, vollständige Fallverträge, Candidate-Ausgaben und
Artefakt-Hashes. Veränderte oder unvollständige Vorlagen, offene Urteile, fehlende Begründungen
und eine fehlende Unabhängigkeitsbestätigung werden fail-closed abgewiesen. Der interne
Dokumentfall bleibt in der Vorlage intern und darf nicht an externe Dienste übertragen werden.
Es liegt noch kein tatsächlich ausgefülltes unabhängiges Review vor; Score `0.1778`,
`human_reviewed=false` und `pilot_eligible=false` bleiben deshalb unverändert.

AUD-03 bis AUD-06: Vor dem bezahlten Pilot unter Issue #25 gemeinsame persistente monetäre
Reservierung einschließlich tatsächlicher Retry-/Fallback-Versuche, Cloudflare-Persistenz
mit Restart-/Restore-Nachweis, einen zum Pilot passenden Quellen-/Suchmodus und aktuelle
Konto-/Deploy-/Preflight-Belege schließen. Diese fehlenden Vorgates sind konkrete Arbeit;
sie dürfen nicht allein als externe Providerentscheidung behandelt werden. Abgeschlossene
Verträge aus PRs #26 bis #29 bleiben abgeschlossen.

Der Korpusdeckel von zwölf Aufrufen ist kein Pilotdeckel. Der Live-Candidate muss zusätzlich
die strengere Pilotpolicy aus 0.11.7 einhalten, einschließlich höchstens fünf tatsächlicher
Modellversuche insgesamt. Den eingefrorenen Korpus und die Baseline nicht nachträglich ändern.

Die Website antwortete bei der lesenden Prüfung mit HTTP 200 und production_ready=false.
Die aktuelle Cloudflare-Verbindung zeigte weder die Domainzone noch den erwarteten Worker.
Keine aktuelle Bestätigung des Runtime-SHA oder der dortigen Secretkonfiguration ableiten.
Der Prüfbericht unterscheidet öffentliche Beobachtung, Repositorybeleg und offene Abnahme.
Die Prüfung aktiviert keine Provider, bezahlt keine Requests und veröffentlicht keine Runtime.

0.11.9 Vorstufe für kontrollierte Agenten-Codebeiträge

Die lokale Vorbereitung `prepare-code-proposal` bindet begrenzte Dateiänderungen
eines Programmieragenten an einen aktiven bestehenden Task, dessen Agenten,
Basis-Commit, Schreibbereiche und Pflicht-Testbefehle. Der erzeugte Auftrag nutzt
den unveränderten WorkerPipelineJob und weiterhin sämtliche Ausführungs-Gates.
Details und Grenzen stehen in docs/CODE_PROPOSALS.md. Die Vorbereitung selbst
verändert keinen Projektzustand, startet keine Queue und verwendet keinen Provider.

Die lokale Request-/Response-Vorstufe ergänzt das gespeicherte Ziel und begrenzten,
explizit freigegebenen Quellkontext aus dem exakten Basis-Commit. Antworten werden
an Request, aktive Task-/Agentenvorgaben, Operator-Prüfungen und bekannte
Dateiausgangshashes gebunden. Geänderte Verträge oder ungesehene bestehende Dateien
werden vor dem Jobexport abgewiesen. Ein Modellzugang, automatische Datenübertragung
und echte Inferenz werden dadurch nicht eingerichtet oder freigegeben.

Neue Worker-Runs können lokal ab ihrem gespeicherten Implementierungscommit
fortgesetzt werden. Auftrag, Task-/Agentenvertrag, Quellstand, Worktree und
Prüfbelege werden erneut gebunden; gespeicherte Befehlsbelege müssen dabei exakt
vollständig, als bestanden markiert, mit Exitcode 0 bestätigt und in ihrer
ursprünglichen Reihenfolge vorhanden sein. Ein widersprüchlicher Erfolgsbeleg mit
abweichendem Exitcode wird ebenso wie ein zusätzlicher oder umsortierter Beleg
abgewiesen. Bestandene QA muss im Task und Worker-Run
denselben vollständigen Belegsatz besitzen; ein gespaltenes Journal wird vor jeder
Fortsetzung abgewiesen. Neue Review- und Security-Freigaben speichern ihre
vollständigen Belege ebenfalls im Task und Worker-Run; Wiederaufnahme verlangt
auch dort exakte Übereinstimmung. Die gespeicherten Review- und Security-
Zusammenfassungen müssen sich unverändert aus diesen Belegen neu ableiten lassen;
abweichende Texte werden vor jeder Fortsetzung abgewiesen. Ältere Freigaben ohne
Task-Belege bleiben nicht wiederaufnehmbar.
Eine bereits gespeicherte Einreichung muss außerdem dieselbe
Implementierungszusammenfassung wie der hashgebundene Worker-Auftrag tragen;
abweichende Receipt-Texte werden vor jeder weiteren Ausführung ohne
Zustandsänderung abgewiesen.
Integrationsbereite Runs benötigen außerdem Phase `complete`, einen gespeicherten
Abschlusszeitpunkt und einen leeren Fehlertext. Unfertige Runs dürfen keinen
Abschlusszeitpunkt oder Fehlertext tragen; widersprüchliche Terminal-Receipts
werden ohne Fortsetzung abgewiesen. Start, Befehls- und Statusbelege sowie Abschluss
müssen außerdem eine zeitzonenbezogene, widerspruchsfreie Zeitachse bilden. Der
abschließende `complete`-Status ist exakt an den Abschlusszeitpunkt gebunden;
Belege außerhalb des Laufintervalls werden vor jeder Zustandsänderung abgewiesen.
Die gespeicherten Befehlsbelege müssen außerdem in der Phasenfolge chronologisch
bleiben; Statusbelege benötigen eine lückenlose Sequenz und nicht rückläufige
Zeitstempel. Ihre Phasen dürfen innerhalb des Resume-Vertrags nicht rückwärts
laufen und der letzte Status muss die aktuelle Run-Phase belegen; `complete` ist
ausschließlich als letzter Status zulässig. Rückwärts
laufende, vorzeitig abgeschlossene oder doppelt nummerierte Journale werden damit
vor jeder Fortsetzung abgewiesen.
Dies schützt die Journal-Konsistenz, ersetzt aber keine vertrauenswürdige Host-Uhr.
Neue Befehlsbelege erzwingen zentral, dass `passed=true` ausschließlich mit
Exitcode 0 zulässig ist. Der Runner bindet die kanonische Befehlsdarstellung und
revalidiert anschließend jeden vom Host- oder Container-Executor gelieferten
Beleg; auch über umgangene Pydantic-Konstruktionsprüfungen erzeugte Adapterobjekte
können deshalb keinen widersprüchlichen Erfolg persistieren. Fehlende oder
abweichende Exitcodes können damit weder im aktiven Implementierungs-/Gatepfad
noch später beim Resume Erfolg belegen; Timeout- und Fehlerbelege bleiben
weiterhin darstellbar.
Die Implementierung wird nicht wiederholt.
Ein echter Prozess-Exit mit anschließendem CLI-Neustart ist als Regression
abgedeckt. Frühe/unklare Unterbrechungen bleiben gesperrt. Containerwiederaufnahme
verlangt die bestehende Queue-/Fence-Kontrolle und eine verwaisungsfreie Inventur;
automatisches Dispatcher-Recovery und realer Container-Restart sind noch offen.

Ein begrenzter lokaler Korrekturauftrag kann nach konkret fehlgeschlagenen
Worker-Tests aus dem gespeicherten Fehlercommit vorbereitet werden. Nur explizit
ausgewählte zuvor geänderte Dateien sind editierbar; Tests und Gates bleiben
unverändert. Export und Aktivierung sind getrennt. Die Aktivierung reserviert
atomar höchstens zwei Versuche im vorhandenen ProjectState, erhält alte
Fehlerbelege und bindet den nächsten Run an Job, Vertrag und Startcommit.
Rohe Testausgaben werden nicht in den Auftrag übernommen. Die neue lokale
Aktivierung weist Containeraufträge ab; dafür ist der kontrollierte Queue-Pfad vorgesehen.

Containerkorrekturen können über die bestehende Queue von Workspace-Owner/Admin
eingereiht werden. Die Einreichung reserviert noch keinen Korrekturversuch.
Der Worker prüft Admission, aktuelle Berechtigung, rootless Runtime, Inventur,
Lease und externen Fence vor der atomaren Reservierung erneut. Diese ist an die
Queue-Job-ID gebunden. Doppelte Einreichungen und Wiederaufnahme desselben Jobs
verbrauchen keinen weiteren Korrekturversuch. Ein gespeicherter Commit kann unter
neuer Lease fortgesetzt und ein fertiger Run ohne erneute Implementierung als
Queue-Ergebnis übernommen werden. Frühe unklare Unterbrechungen bleiben gesperrt.
Regressionen verwenden echte Queue-/Fence-/Git-Persistenz mit Testexecutor;
die zusätzliche reale Abnahme erfolgt im CI-Job rootless-worker. Dieser baut
Dockerfile.worker, verwendet eine unveränderliche Image-ID mit rootless Podman
und prüft Codekorrektur, Prozessneustart und tatsächliche Container-Schutzwerte.
Nur ein erfolgreicher Lauf mit tankai-rootless-worker-receipt gilt als Beleg.
Er ersetzt keinen Produktionsdeploy oder Dauerbetriebs-Pilot.

Gebundene Erstantworten können Owner/Admin mit enqueue-code-response direkt
in die bestehende Queue einreichen. Request, Antwort und Operator-Prüfvertrag
bleiben im bestehenden Payload gespeichert und hashgebunden. Eine feste
Repository-/Task-/Agent-/Basiscommit-Identität verhindert doppelte Jobs auch
bei gleichzeitigen Admin-Einreichungen. Der Worker prüft Quelle und Vertrag
unter Lease/Fence vor seinem ersten Run erneut; geänderte Vorgaben sperren die
Ausführung. Ein vorhandener Run wird nicht durch eine neue Implementierung ersetzt.
Der rootless-CI-Test prüft auch diesen Erstantwort-Pfad. Datenbankstruktur und
externe Gateway-v1-Verträge bleiben unverändert; neue HTTP-/Tokenrechte entstehen nicht.

Dies ist eine Vertragsscheibe für den späteren Goal-to-Code-Pfad. Ein echter
Programmieragenten-Adapter und automatische Korrekturantworten bleiben eigenständige
Schritte. Die reale Queue-/Containerausführung ist durch den erfolgreichen
rootless-CI-Receipt für dessen konkreten Stand belegt. Der eingefrorene P2-Korpus und seine
historischen Receipts bleiben unverändert; lokale Übergabetests sind kein
Qualitätsgewinn oder neuer Produktionsnachweis. Die offenen Ausführungs- und
Budgetarbeiten in den bestehenden Entwurfs-PRs werden nicht parallel ersetzt.

0.12 Reality-Contract-Versionshistorie

5.7.45, 15. Oktober 2026:

Ausgangsstand f39f1a010db372e49ebb392173352828e885798d / Tree
5ed5a4fadea14b6f7fdffcc71fe38b5386119422. PR #83 sowie TankAI Core CI Run #158
(38523544347) und TankAI Core CI Run #159 (38523713865) sind erfolgreich abgeschlossen.
Der getrennte Hetzner-Entwurf PR #84 mit erfolgreichem CI Run #160 (38565632103)
bleibt offen und wird nicht parallel bearbeitet. Einen belegten Bewertungs-Bypass geschlossen:
Das selbst deklarierte Flag `human_reviewed=true` benötigt vor Ausgabe eines Vergleichs-Receipts
einen vollständig validierten Human-Review-Beleg. Dessen Urteile ersetzen ausschließlich
Human-Kriterien; automatische Kriterien bleiben erhalten. Ungeprüfter Candidate und Score
0.1778 bleiben unverändert. Keine Provider-, Secret-, Kosten- oder Produktionsmutation.

5.7.44, 14. Oktober 2026:

Geschützten main-Ausgangsstand auf 3d529f0c9dbb4ea840ba95327ea9807ad29e7197 / Tree
32769ec5e73f76e3ab7a37b136bb7686f2a0246e gebunden. Für den unveränderten P2-Candidate eine
lokale, manipulationsgebundene Human-Review-Vorlage und vollständige Receipt-Prüfung ergänzt.
Nur unabhängig attestierte, vollständig begründete Entscheidungen zu den acht Human-Kriterien
werden auf den Vergleichs-Receipt angewendet; automatische Kriterien bleiben unverändert und
Pilotfähigkeit wird nicht automatisch behauptet. Noch kein Human-Review ausgeführt, keine
Provider-, Secret-, Kosten- oder Produktionsmutation.

5.7.43, 13. Oktober 2026:

Geschützten main-Ausgangsstand auf bac990b2ba4a2423173496414ec946754a925b74 / Tree
0122389572925fa94fb12282585e32b1e96afadd gebunden; PR #81 sowie erfolgreiche CI Runs
#153/#154 als Candidate-Ausgangsnachweis aufgenommen. Den providerfreien Candidate auf einen
expliziten, vollständig geprüften Einzelschritt-Pfad begrenzt: Planner, Plan-Critic,
Specialist, Schritt-Critic und finaler Critic benötigen genau fünf simulierte Modellaufrufe;
ein verifiziertes Einzelergebnis wird ohne zusätzlichen Syntheseaufruf übernommen. Der
eingefrorene Korpus und die Baseline bleiben unverändert. Qualität, Pilotfreigabe und
Providerbetrieb werden nicht behauptet; keine Kosten, Secrets oder Produktionssysteme verändert.

5.7.42, 12. Oktober 2026:

Geschützten main-Ausgangsstand auf 12fd2658d353aef168f519b5599ddaae8e546729 / Tree
178ea39982a87a6c08242c97f79ab6c26660938a gebunden; PR #80 und CI Runs #151/#152 als
erfolgreichen Baseline-Reparaturnachweis aufgenommen. Den aktuellen providerfreien TankAI-Mock
gegen alle drei eingefrorenen Fälle ausgeführt und die tatsächlichen Endartefakte, Hashes,
Kriterien, Aufrufe, Receipts und Kosten in einem fail-closed Candidate-Vertrag gebunden. Der
Candidate verbessert die Baseline nicht und bleibt ausdrücklich nicht pilotfähig; keine
Provideraktivierung, Kosten, Secretänderung oder Produktionsmutation.

5.7.41, 11. Oktober 2026:

Geschützten main-Ausgangsstand auf e012cb9706a475a8db35a69e6d01d06c9cf91f96 / Tree
a89915c52d90f81dd308b12c64d01b76b7edb1cc gebunden; PR #77/#78 und CI Runs #145 bis #148
als erfolgreiche P1-/Budgetnachweise aufgenommen. Den bestehenden Planner im selben Aufruf um
einen begrenzten Zielklärungs- und Ideenlaborvertrag erweitert, ohne zweiten Commander,
zusätzlichen Modellaufruf, Provideraktivierung oder Produktionsmutation. P2 bleibt bis zur
vollständigen Candidate-Messung gegen den eingefrorenen Korpus aktiv.

5.7.40, 10. Oktober 2026:

Geschützten main-Ausgangsstand auf 6087b118b35555db98da65fddde35b67e2555797 / Tree
6ab94d6737aea1f28ff064ed40d91c6e9a75bd8f gebunden. Den dreiteiligen kooperativen
Acceptance-Korpus, 15 gewichtete Kriterien und die hashgebundene Mock-Baseline mit Score
`0.1778` eingefroren; keine externen Aufrufe, Kosten oder Produktionsmutation.

5.7.39, 9. Oktober 2026:

Geschützten main-Ausgangsstand auf 46eb625d51c88d545fa50b216e7794716be12bbb / Tree
dd2bfb0f4254cd938593cc5a281e9c85dc701aa7 gebunden. PR #75 ergänzte den neutralen
HTTP-Parser-Fehlervertrag; CI Runs #141 und #142 bestanden einschließlich
Produktions-Container-Build und Smoke. PR #76 priorisierte anschließend dokumentarisch den
kooperativen TankAI- und hybriden Modellpfad; CI Runs #143 und #144 bestanden. Kein offener PR,
Issue #25 blieb extern blockiert; keine Produktionsmutation.

5.7.38, 8. Oktober 2026:

Geschützten main-Ausgangsstand auf 7daeec9d315997ec513f33c60ccd02bf61029517 / Tree
d0f1d559033a28322935324ae4bf7e8dbb010a73 gebunden. PR #74 ergänzte COEP require-corp;
CI Runs #139 und #140 bestanden einschließlich Produktions-Container-Build und Smoke.
Kein offener PR, Issue #25 bleibt extern blockiert; keine Produktionsmutation.


5.7.37, 7. Oktober 2026:

Geschützten main-Ausgangsstand auf 60599fbad5ebe87fae215f184ec0cd99d1b09505 / Tree
610acc565a3f74dcb18c956cde98ee8c541a6a31 gebunden; PR #73 sowie CI Runs #137 und #138 als
erfolgreichen Sharp-Sicherheitsupdate-Nachweis aufgenommen; keinen offenen PR und Issue #25 als
einzigen extern blockierten Vorgang verifiziert. Die bestehende Cross-Origin-Isolation um
`Cross-Origin-Embedder-Policy: require-corp` ergänzt, ohne CSP-, Cache-, Session-, API-,
Provider-, Host- oder Produktionsgrenzen zu verändern.

5.7.36, 6. Oktober 2026:

Geschützten main-Ausgangsstand auf df31153551cb0213242c9be49ce0a3df9426e623 / Tree
987548be0d65bfa4782754455279635033fd0b3d gebunden; PR #70 sowie CI Runs #131 und #132 als
erfolgreichen External-Agent-Methodenfehlervertrag-Nachweis aufgenommen; keinen offenen PR und
Issue #25 als einzigen extern blockierten Vorgang verifiziert. Eine serverseitige,
nicht übernehmbare Request-Korrelations-ID für sämtliche Webantworten, Zugriffslogs und neutrale
interne Fehlerreferenzen ergänzt, ohne Authentifizierungs-, Provider-, Host- oder
Produktionsgrenzen zu verändern.

5.7.35, 5. Oktober 2026:

Geschützten main-Ausgangsstand auf 48dd3988a66dfb6da861b7ad4cfe6ebed2996ca3 / Tree
4b8b71a8c2fa04c00c908c0edc4a4fec1ef5b335 gebunden; PR #69 sowie CI Runs #129 und #130 als
erfolgreichen HTTP-Methodenabwehr-Nachweis aufgenommen; keinen offenen PR und Issue #25 als
einzigen extern blockierten Vorgang verifiziert. Nicht unterstützte Methoden im Namespace
`/api/v1/` an den bestehenden versionierten Fehlervertrag gebunden, ohne Status-, Methoden-,
Authentifizierungs-, Provider-, Host- oder Produktionsgrenzen zu verändern.

5.7.34, 4. Oktober 2026:

Geschützten main-Ausgangsstand auf 4890ac064956579bd00dc0c828b2456842c6a38b / Tree
8816dbb338de7434d57eeea11b0593e1db184d5f gebunden; PR #68 sowie CI Runs #127 und #128 als
erfolgreichen HSTS-Nachweis aufgenommen; keinen offenen PR und Issue #25 als einzigen extern
blockierten Vorgang verifiziert. Nicht unterstützte HTTP-Methoden auf einen sicheren,
maschinenlesbaren `405`-Vertrag vereinheitlicht, ohne erlaubte Methoden, Authentifizierung,
Provider, Hosts oder Produktion zu verändern.

5.7.33, 3. Oktober 2026:

Geschützten main-Ausgangsstand auf 8052449647edbb669049e9c6ca394b7f5a2f1cfb / Tree
9227920c792752941a05cdc52d8b2add209ef01b gebunden; PR #67 sowie CI Runs #125 und #126 als
erfolgreichen Logout-Origin-Cleanup-Nachweis aufgenommen; keinen offenen PR und Issue #25 als
einzigen extern blockierten Vorgang verifiziert. HSTS an den sicheren Cookie-/Produktionsmodus
gebunden, ohne lokale HTTP-Entwicklung, Subdomains, Provider, Hosts oder Produktion zu verändern.

5.7.32, 2. Oktober 2026:

Geschützten main-Ausgangsstand auf 2132f9a4267b38a22385d7c47a0d4ac922252d9c / Tree
61dfb269e9f3417d96c446f6df94adf809abd89e gebunden; PR #66 sowie CI Runs #123 und #124 als
erfolgreichen Cloudflare-Toolchain-Sicherheitsnachweis aufgenommen; keinen offenen PR und Issue
#25 als einzigen extern blockierten Vorgang verifiziert. Den erfolgreichen Logout um eine
standardisierte Löschanforderung für Cache, Cookies und Origin-Storage ergänzt, ohne
Authentifizierungs-, Provider-, Host- oder Produktionsgrenzen zu lockern.

5.7.31, 1. Oktober 2026:

Geschützten main-Ausgangsstand auf 4646cfe9a29e5937b43bbb94db28f5b62ac51a40 / Tree
177c81741692a8c199ddb11dfb3928bfe2db9a58 gebunden; PR #65 sowie CI Runs #121 und #122 als
erfolgreichen Cross-Origin-Response-Isolations-Nachweis aufgenommen; keinen offenen PR und Issue
#25 als einzigen extern blockierten Vorgang verifiziert. Die Cloudflare-Entwicklungstoolchain
gegen die beim frischen npm-Audit belegten High-Severity-Funde in transitiven `sharp`- und
`undici`-Versionen aktualisiert, ohne Runtime-, Provider-, Host- oder Produktionsverträge zu
verändern.

5.7.30, 30. September 2026:

Geschützten main-Ausgangsstand auf 3394d1c6ba37a384c63638d2b1d5f70d4c5cb396 / Tree
40238fdcb0ba896d274995504d4882d9cf099eba gebunden; PR #64 sowie CI Runs #119 und #120 als
erfolgreichen Nonce-gebundene-Inline-Styles-Nachweis aufgenommen; keinen offenen PR und Issue
#25 als einzigen extern blockierten Vorgang verifiziert. Für alle Webantworten einheitliche
Cross-Origin-Opener-, Cross-Origin-Resource-, Origin-Agent-Cluster- und
Cross-Domain-Policy-Sperrheader ergänzt, ohne CSP-, Cache-, Session-, Provider-, Host- oder
Produktionsverträge zu verändern.

5.7.29, 29. September 2026:

Geschützten main-Ausgangsstand auf 4a8f530dc371cfe0c8456701d83c7525f3a0204b / Tree
455ae456f0158f4ab6890c3bee4b5fa6ee73ac27 gebunden; PR #63 sowie CI Runs #117 und #118 als
erfolgreichen Per-Response-CSP-Nonce-Nachweis aufgenommen; keinen offenen PR und Issue #25 als
einzigen extern blockierten Vorgang verifiziert. Den frischen Antwort-Nonce auf den eingebetteten
Stylesheet-Block erweitert, vier feste Style-Attribute in CSS-Klassen verschoben und
`style-src 'unsafe-inline'` entfernt. Nicht-HTML-Antworten sperren Styles vollständig; API-,
Cache-, Provider-, Host- und Produktionsverträge bleiben unverändert.

5.7.28, 28. September 2026:

Geschützten main-Ausgangsstand auf b1dc766579baae9e1eb8054ea85bb09c9a327d90 / Tree
e277ae5a24e43fe1edbc02a5e690fab627b5df6c gebunden; PR #62 sowie CI Runs #114 und #115 als
erfolgreichen Jobverlauf-Limit-Nachweis aufgenommen; keinen offenen PR und Issue #25 als
einzigen extern blockierten Vorgang verifiziert. Den wiederverwendeten prozessweiten CSP-Nonce
durch einen frischen Nonce pro HTML-Antwort ersetzt und nicht ausführbare API-, `304`- und
Asset-Antworten auf `script-src 'none'` begrenzt, ohne weitere Sicherheits-, Cache-, Provider-,
Host- oder Produktionsverträge zu verändern.

5.7.27, 27. September 2026:

Geschützten main-Ausgangsstand auf 25e3095feec622f0926af2caf5fb58e85ce75d32 / Tree
853dce6c7ebe28180afccb465e33fac3d8ce47fc gebunden; PR #61 sowie CI Runs #112 und #113 als
erfolgreichen Terminalfilter-Nachweis aufgenommen; keinen offenen PR und Issue #25 als einzigen
extern blockierten Vorgang verifiziert. Einen optionalen, maschinenlesbar beworbenen
1-bis-100-Limitvertrag für den öffentlichen Job-Zustandsverlauf ergänzt, ohne Scope-, Agenten-,
Repository-, Queue-, Datenminimierungs- oder Validatorgrenzen zu lockern. Provider, Host und
Production-Runtime bleiben unverändert.

5.7.26, 26. September 2026:

Geschützten main-Ausgangsstand auf 2d9a41d03be3f4d2d784699394cdd6a5d1dc69cd / Tree
6747f34c5f107d8eebfc94a3c88c23dd109b3292 gebunden; PR #60 sowie CI Runs #110 und #111 als
erfolgreichen Batch-Lookup-Nachweis aufgenommen; keinen offenen PR und Issue #25 als einzigen
extern blockierten Vorgang verifiziert. Einen maschinenlesbar beworbenen Terminalfilter für
paginierte Agenten-Joblisten ergänzt, ohne Agenten-, Allowlist-, Repository-, Zustands-, Cursor-
oder Validatorgrenzen zu lockern. Provider, Host und Production-Runtime bleiben unverändert.

5.7.25, 25. September 2026:

Geschützten main-Ausgangsstand auf 1d058f10231963ba0c004881b12d7627885628e2 / Tree
4b417e0add4228702c42ebc1665c99a2a445c004 gebunden; PRs #58 und #59 sowie CI Runs #106 bis
#109 als erfolgreichen Zustandsfilter- und Reality-Korrektur-Nachweis aufgenommen; keinen
offenen PR und Issue #25 als einzigen extern blockierten Vorgang verifiziert. Den Queue-Zugriff
für Agenten-Joblisten auf begrenzte Batch-Abfragen umgestellt, ohne Mandanten-, Workspace-,
Agenten-, Allowlist-, Filter-, Cursor- oder Validatorgrenzen und ohne den öffentlichen
API-Vertrag zu verändern. Provider, Host und Production-Runtime bleiben unverändert.

5.7.24, 24. September 2026:

Geschützten main-Ausgangsstand auf dfa3d536544bdffedb19c02b3f99d70012401340 / Tree
aa4fa6cc520a9e7fae1431c2fee29fc15cfed5f6 gebunden; PR #57 sowie CI Runs #104 und #105 als
erfolgreichen Discovery-Conditional-GET-Nachweis aufgenommen; keinen offenen PR und Issue #25
als einzigen extern blockierten Vorgang verifiziert. Einen maschinenlesbar beworbenen
Zustandsfilter für paginierte Agenten-Joblisten ergänzt. Agenten-, Allowlist-, Repository-,
Cursor- und Validatorgrenzen bleiben erhalten; Provider, Host und Production-Runtime bleiben
unverändert.

5.7.23, 23. September 2026:

Geschützten main-Ausgangsstand auf 6db746aee15fef425326394be18e93d283e6f967 / Tree
aa2928c561527447320f5f743516142fbd6c7864 gebunden; PR #56 sowie CI Runs #102 und #103 als
erfolgreichen Repository-Joblistenindex-Nachweis aufgenommen; keinen offenen PR und Issue #25
als einzigen extern blockierten Vorgang verifiziert. Starkes bedingtes Lesen für Capability-,
Repository-, Job-Schema- und Ergebnis-Schema-Discovery ergänzt. Authentifizierung, Scope,
Queue-Zugriff und Allowlist-Prüfung bleiben vor dem Validatorvergleich; Provider, Host und
Production-Runtime bleiben unverändert.

5.7.22, 22. September 2026:

Geschützten main-Ausgangsstand auf acbcd6ed47a740d1d8663472056c2dd7b6333781 / Tree
3156b7d522a9921bf4dfd28965438bf09cf054b1 gebunden; PR #55 sowie CI Runs #100 und #101 als
erfolgreichen Repository-Filter-Nachweis aufgenommen; keinen offenen PR und Issue #25 als einzigen
extern blockierten Vorgang verifiziert. Einen deckenden Index für repository-gefilterte
Agenten-Joblisten ergänzt; vorhandene Datenbanken werden ohne Änderung der Daten, Cursor oder
API-Antworten beim Öffnen ergänzt. Provider, Host und Production-Runtime bleiben unverändert.

5.7.21, 21. September 2026:

Geschützten main-Ausgangsstand auf 2222c2c6b2987e0503d2cb8ac42306fdcf10cf7f / Tree
612308c6ec890819a888b7d3311c3595fdd08a73 gebunden; PR #54 sowie CI Runs #98 und #99 als
erfolgreichen Joblisten-Conditional-Polling-Nachweis aufgenommen; keinen offenen PR und Issue #25
als einzigen extern blockierten Vorgang verifiziert; einen maschinenlesbar beworbenen,
repository-genauen Filter für paginierte eigene Joblisten ergänzt. Fremde IDs werden neutral
abgewiesen; Agenten-, Allowlist-, Cursor- und Validatorgrenzen bleiben erhalten, während Queue,
Worker, Provider, Host und Production-Runtime unverändert bleiben.

5.7.20, 20. September 2026:

Geschützten main-Ausgangsstand auf 69561830016fba710daffd9298877641d6cb55a5 / Tree
5dca13317a3db0ac2dc50ec8339441b7f9723181 gebunden; PR #53 sowie CI Runs #96 und #97 als
erfolgreichen External-Agent-Retry-Vertrag-Nachweis aufgenommen; keinen offenen PR und Issue #25
als einzigen extern blockierten Vorgang verifiziert; starkes bedingtes Lesen auch für Seiten der
paginierten eigenen Jobliste ergänzt. Authentifizierung, Scope-, Repository- und
Paginierungsprüfung erfolgen weiterhin vor dem Validatorvergleich; Queue, Worker, Provider,
Host und Production-Runtime bleiben unverändert.

5.7.19, 19. September 2026:

Geschützten main-Ausgangsstand auf 2a6281b9eb6bccd7e339a8df431f900210633cbd / Tree
c08c9f1c20382ecfe56627573a52ad4e73820316 gebunden; PR #52 sowie CI Runs #94 und #95 als
erfolgreichen External-Agent-Abbruch-Idempotenz-Nachweis aufgenommen; keinen offenen PR und Issue
#25 als einzigen extern blockierten Vorgang verifiziert; einen versionierten Retry-Vertrag für
alle externen Fehler und präzise temporäre Queue-/Stundenlimit-Ablehnungen ergänzt. Bestehende
HTTP- und Fehlercodes sowie Queue, Worker, Provider, Host und Production-Runtime bleiben
unverändert.

5.7.18, 18. September 2026:

Geschützten main-Ausgangsstand auf fd4f8d1228c177a998ef1b80e600d7d9b4fecdbb / Tree
edebb40adde2d07ce9cc1b92d358a4a870da52ef gebunden; PR #51 sowie CI Runs #92 und #93 als
erfolgreichen External-Agent-Admission-Policy-Nachweis aufgenommen; keinen offenen PR und Issue
#25 als einzigen extern blockierten Vorgang verifiziert; atomare, maschinenlesbar markierte
Wiederholungen bereits erfolgreicher Job-Abbrüche ergänzt. Queue-Ereignisverlauf, Agenten-,
Repository- und Scope-Isolation bleiben erhalten; Worker, Provider, Host und Production-Runtime
bleiben unverändert.

5.7.17, 17. September 2026:

Geschützten main-Ausgangsstand auf 6cc912fb6a5ab0da5a5b1576c7a84d90cffe39a9 / Tree
8c8b182e9913b7e78f72339c8633f7eaa78dde9e gebunden; PR #50 sowie CI Runs #90 und #91 als
erfolgreichen External-Agent-Idempotenz-Outcome-Nachweis aufgenommen; keinen offenen PR und Issue
#25 als einzigen extern blockierten Vorgang verifiziert; einen versionierten, rein lesenden
Admission-Policy-Snapshot mit erlaubten Image-Digests und Einreichungsgrenzen ergänzt. Der echte
Submit prüft die aktuelle Policy weiterhin neu; Queue, Worker, Token, Provider, Host und
Production-Runtime bleiben unverändert.

5.7.16, 16. September 2026:

Geschützten main-Ausgangsstand auf dd89cc7c05d277f465ab732c47a19e5e5d8b8ebf / Tree
eb061b0f3932a1e570c17ea7c4da65edc1874189 gebunden; PR #49 sowie CI Runs #88 und #89 als
erfolgreichen External-Agent-Fehlervertrag-Nachweis aufgenommen; keinen offenen PR und Issue #25
als einzigen extern blockierten Vorgang verifiziert; einen atomaren, versionierten
Idempotenz-Outcome für erfolgreiche v1-Job-Submits ergänzt. Der vorhandene Queue-Vertrag und
HTTP 202 bleiben kompatibel; Queue, Worker, Token, Provider, Host und Production-Runtime bleiben
unverändert.

5.7.15, 15. September 2026:

Geschützten main-Ausgangsstand auf 2fbd1fe863cb234efff14d7501b99cee4915e894 / Tree
417d4e64700bbab12da8e355429bb1b4eeafdd0e gebunden; PR #48 sowie CI Runs #86 und #87 als
erfolgreichen External-Agent-Ergebnis-Receipt-Nachweis aufgenommen; keinen offenen PR und Issue
#25 als einzigen extern blockierten Vorgang verifiziert; einen versionierten Top-Level-
Fehlervertrag für alle v1-Antworten ergänzt. Bestehende Statuscodes und Meldungen bleiben
erhalten, während KI-Clients Authentifizierungs-, Body-, Schema-, Scope-, Repository-, Queue-,
Paginierungs-, Jobstatus-, Abbruch- und Routingfehler ohne Textauswertung unterscheiden können.
Queue, Worker, Token, Provider, Host und Production-Runtime bleiben unverändert.

5.7.14, 14. September 2026:

Geschützten main-Ausgangsstand auf 4a8e84ae43ea2a76471d4da0297502deba10f9ad / Tree
211ef370acafa93d7a6f5152406c8f7bef339a71 gebunden; PR #47 sowie CI Runs #84 und #85 als
erfolgreichen External-Agent-Jobzustandsvertrag-Nachweis aufgenommen; keinen offenen PR und
Issue #25 als einzigen extern blockierten Vorgang verifiziert; den bereits gefilterten
Worker-Ergebnis-Receipt als strikt begrenzten, versionierten und maschinenlesbaren JSON-Schema-
Vertrag veröffentlicht. Nicht vertragskonforme interne Run-Daten werden fail-closed nicht
teilweise ausgegeben; Queue, Worker, Token, Provider, Host und Production-Runtime bleiben
unverändert.

5.7.13, 13. September 2026:

Geschützten main-Ausgangsstand auf 25cc18115a0fa508ec868da1fb40a82d131fb3ad / Tree
9e6c381d26177faadc887ac8fe272956938df143 gebunden; PR #46 sowie CI Runs #82 und #83 als
erfolgreichen External-Agent-Conditional-Polling-Nachweis aufgenommen; keinen offenen PR und
Issue #25 als einzigen extern blockierten Vorgang verifiziert; einen versionierten öffentlichen
Jobzustandsvertrag mit terminalem Polling-Ende und discoverbarer, weiterhin scope- und
zustandsgebundener Abbruchaktion ergänzt, ohne Queue, Worker, Token, Provider, Host oder
Production-Runtime zu aktivieren.

5.7.12, 12. September 2026:

Geschützten main-Ausgangsstand auf aa9aa456164f69386a01c00a38fd96621960486a / Tree
91c38a4ce7c0e8186b54bf8de7b0ae414de71d56 gebunden; PR #45 sowie CI Runs #80 und #81 als
erfolgreichen External-Agent-Joblisten-Paginierungs-Nachweis aufgenommen; keinen offenen PR und
Issue #25 als einzigen extern blockierten Vorgang verifiziert; den Einzelstatus und begrenzten
Zustandsverlauf um einen versionierten `ETag`-/`If-None-Match`-Vertrag erweitert, ohne
Authentifizierungs-, Scope-, Agenten-, Repository- oder `no-store`-Grenzen zu lockern und ohne
Queue, Worker, Provider, Host oder Production-Runtime zu aktivieren.

5.7.11, 11. September 2026:

Geschützten main-Ausgangsstand auf 4678d0749d460b639735927c0a7325e7a839d4ec / Tree
8f49c69bfdf90ff740e145c164be959884ed58c2 gebunden; PR #44 sowie CI Runs #78 und #79 als
erfolgreichen External-Agent-Jobverlauf-Nachweis aufgenommen; keinen offenen PR und Issue #25 als
einzigen extern blockierten Vorgang verifiziert; die bisher nach 100 Einträgen endende
External-Agent-Jobliste um eine stabile, begrenzte und agenten-/repositorygebundene
Cursor-Paginierung erweitert, ohne Queue, Worker, Token, Provider, Host oder Production-Runtime
zu aktivieren.

5.7.10, 10. September 2026:

Geschützten main-Ausgangsstand auf e1548701a6acce5d71cc7246deec0d88ce985d83 / Tree
aae4b0ae2177de051c61fca74dfdfc82389c46b7 gebunden; PR #43 sowie CI Runs #76 und #77 als
erfolgreichen Single-Host-Konfigurations-Readiness-Nachweis aufgenommen; keinen offenen PR und
Issue #25 als einzigen extern blockierten Vorgang verifiziert; einen auf 100 Einträge begrenzten,
versionierten Zustandsverlauf für eigene External-Agent-Jobs ergänzt, ohne interne Eventdaten,
Queue, Worker, Token, Provider, Host oder Production-Runtime offenzulegen beziehungsweise zu
aktivieren.

5.7.9, 9. September 2026:

Geschützten main-Ausgangsstand auf bd546f8a34c17d2cb1f709779637bc77aa954ffc / Tree
cc694d265dd39a9763a757a89e6d29355fc9c565 gebunden; PR #42 sowie CI Runs #74 und #75 als
erfolgreichen Nachweis der Restart-sicheren Modellintegrität aufgenommen; keinen offenen PR und
Issue #25 als einzigen extern blockierten Vorgang verifiziert; einen Owner-/Admin-Receipt für
den gemeinsamen Single-Host-Konfigurationsvertrag aus aktiver Queue-Policy, gültiger
Git-Registrierung und einreichungsfähigem Service-Agenten-Token ergänzt, ohne Queue, Worker,
Token, Provider oder Production-Runtime zu aktivieren beziehungsweise zu verändern.

5.7.8, 8. September 2026:

Geschützten main-Ausgangsstand auf 39f9fc52816ca9d2fb12ebe93437b9718226a030 / Tree
7ae4dc68f1512947ca376dbae9f78c786ff60893 gebunden; PRs #39 und #41 sowie CI Runs #70 bis #73
als erfolgreichen lokalen Qwen2.5-Coder-Runtime- und Modellintegritätsnachweis aufgenommen;
keinen offenen PR und Issue #25 als einzigen extern blockierten Vorgang verifiziert; die bisher
nur dokumentierte Modellprüfsumme durch einen atomaren, wiederholbaren und fail-closed
SHA-256-Init-Vertrag technisch erzwungen und den Serverprozess mit demselben Check umschlossen,
damit automatische Container-Neustarts keinen Bypass erzeugen; kein Modell, Container, Provider
oder Production-Runtime wurde gestartet beziehungsweise verändert.

5.7.7, 7. September 2026:

Geschützten main-Ausgangsstand auf 357e8bb51d0b5be0f285a8699916746f321b289a / Tree
a18ecc459d4bf47380ca3b8312f00c335e13051e gebunden; PR #40 sowie CI Runs #68 und #69 als
erfolgreichen repositoryweiten Node.js-24-Nachweis aufgenommen; den einzigen offenen PR #39
statt eines konkurrierenden Modellpfads aktualisiert; lokalen Qwen2.5-Coder-Compose-Pfad durch
unveränderliche Image-/Modellquellen, internes Netzwerk und Modell-Readiness-Gate gehärtet,
ohne Modell, Container, Queue, Provider oder Production-Runtime zu starten beziehungsweise zu
verändern.

5.7.6, 6. September 2026:

Geschützten main-Ausgangsstand auf 3c9cae6034b037c03dacd3e1c5b9d2bf5fd8316c / Tree
079c7fcc433a49b95a2962a2551bb4b409c8b184 gebunden; PR #38 und CI Run #65 als erfolgreichen
Node.js-24-Nachweis der Pflicht-CI aufgenommen; den separaten offenen PR #39 samt erfolgreicher
CI #67 als parallel bearbeiteten lokalen Modellpfad ausgewiesen; sämtliche verwendeten
First-Party-JavaScript-Actions repositoryweit auf offizielle, unveränderlich gepinnte
Node.js-24-Releases vereinheitlicht, ohne Trigger, Berechtigungen, Secrets, Environment-Gates,
Provider, Production-Runtime oder Workflow-Befehle zu verändern beziehungsweise auszuführen.

5.7.5, 5. September 2026:

Geschützten main-Ausgangsstand auf 62e8addc852d2178f7ec415b9c6184f3bef92a04 / Tree
f43f1bed75eb58eb46be05e4ad833bbb1a1df002 gebunden; PR #37 sowie CI Runs #63 und #64 als
erfolgreichen External-Agent-Job-Preflight-Nachweis aufgenommen; die in CI #64 konkret
gemeldeten Node.js-20-Action-Runtime-Warnungen durch unveränderliche offizielle v7.0.0-Pins in
der verpflichtenden CI behoben, ohne Berechtigungen, Secrets, Produktionsworkflows oder
Deployment zu verändern.

5.7.4, 4. September 2026:

Geschützten main-Ausgangsstand auf 5c94ca686dd3bee2c4871b25362d5e46ec02cd59 / Tree
5bc7c867f26c30314018da20d82c287ce63377dc gebunden; PR #36 und CI Run #61 als erfolgreichen
External-Agent-Validierungsfehler-Nachweis aufgenommen; nicht einreihenden Job-Preflight mit
gemeinsamem Admission-Vertrag ergänzt, ohne Queue-Kapazität, Idempotenz, Host, Provider oder
Deployment zu reservieren beziehungsweise zu aktivieren.

5.7.3, 3. September 2026:

Geschützten main-Ausgangsstand auf b9a4ccb623619aeb016482161015da3b72533d1b / Tree
539803430983b0ca1957c36296c78fc2b32f7a38 gebunden; PR #35 und CI Run #59 als erfolgreichen
External-Agent-Job-Schema-Nachweis aufgenommen; begrenzte, versionierte und nicht reflektierende
Validierungsfehler für externe v1-Job-Payloads ergänzt, ohne Host-, Queue-, Secret-, Provider-
oder Deployment-Aktivierung abzuleiten.

5.7.2, 2. September 2026:

Geschützten main-Ausgangsstand auf d5cd3b9403f281f65a2053da846f6ed1663eef84 / Tree
bb3ca90aee8457205f57a734be5a5f72684eb7de gebunden; PR #34 und CI Run #57 als erfolgreichen
repositoryseitigen Single-Host-Doctor-Nachweis aufgenommen; versionierten, authentifizierten
JSON-Schema-Discovery-Vertrag für externe v1-Development-Aufträge ergänzt, ohne daraus eine
Host-, Queue-, Secret-, Provider- oder Deployment-Aktivierung abzuleiten.

5.7.1, 1. September 2026:

Geschützten main-Ausgangsstand auf 48ce98729d33254a21e484c8a69f0a1661d64458 / Tree
756abe0dfb68c4b48db57e7a0c757ad6bff17013 gebunden; read-only Single-Host-Runner-Doctor als
repositoryseitig implementierten Teil von ops.development.single_host_runner_bootstrap
dokumentiert; tatsächliche Host-Bereitschaft weiterhin an einen vollständigen PASS-Receipt
gebunden und keine Queue-, Runtime-Socket-, Secret- oder Deployment-Aktivierung abgeleitet.

5.7.0, 31. August 2026:

Repository-Implementierungsstand auf e43baadf3675af21d82aacde814f9fedf3739cf8 / Tree
1af824bb7b7aaa73bc893037179dd720023c8001 synchronisiert; PRs #26 bis #29 als abgeschlossene
repositoryseitige Live-Provider-Sicherheitsverträge gebunden; External Agent Gateway v1 und
Service-Agent-Operator-CLI aus PRs #31/#32 samt erfolgreicher CI #53 dokumentiert; verbleibenden
Teil von Issue #25 als externen Konfigurations-/Autorisierungsblocker präzisiert; unabhängigen
Single-Host-Runner-Bootstrap als bereiten, weiterhin fail-closed Betriebsweg benannt.

5.6.1, 28. August 2026:

Repository-Head und tatsächlich deployter Runtime-Basis-Commit werden ausdrücklich getrennt;
PR #23 / Merge-Commit 681b678b25f624a15a322c1de944401c0249d0da ist als docs-only
Synchronisations-Commit dokumentiert; die unmittelbare Ausführungsreihenfolge beginnt nach
abgeschlossenem Masterplan-Sync direkt mit ops.production.live_provider_readiness.

5.6.0, 28. August 2026:

Current Source of Truth auf main d7edb12b764310f00804c724ad6d3b4bbc96b54a / Tree
f318d8ca72500b03f19635af0834c36d151ab232 gebunden; Ruleset und Pflichtchecks dokumentiert;
Runtime-Smoke und Production Preflight als VERIFIED gebunden; erfolgreicher Cloudflare-Deploy #4
mit Container-/Worker-Receipt und externem Healthcheck dokumentiert; production_ready=false und
TANKAI_LLM=mock ausdrücklich als verbleibende Produktgrenzen ausgewiesen; nächstes Gate auf
ops.production.live_provider_readiness gesetzt.

5.5.0, 24. August 2026:

Vorheriger Reality Contract vor Runtime-Smoke, Production-Preflight und Live-Cloudflare-Deploy.
Die darin gebundene Commit-/Tree-Identität ist historisch und nicht mehr aktuelle Source of Truth.

1. Ergebnis, das entstehen muss

TankAI wird eine über das World Wide Web erreichbare allgemeine KI-Plattform. Ein Nutzer öffnet
eine HTTPS-Adresse, meldet sich an, spricht natürlich mit TankAI, gibt größere Ziele ab und sieht
eine einzige klare Antwort. Im Hintergrund plant ein Commander, verteilt Teilaufgaben an passende
Modelle, lässt Ergebnisse prüfen, benutzt freigegebene Werkzeuge und hält den Projektzustand über
Sitzungen hinweg.

Das Endprodukt besteht aus vier realen Ebenen:

TankAI Web – Browserprodukt, Identität, Chat, Ziele, Dateien, Status und Bedienung.

TankAI Runtime – Planung, Providerteam, Werkzeuge, Gedächtnis, Receipts und Wiederaufnahme.

TankAI Improvement System – Feedback, Evals, Candidates, Canary und Rollback.

TankAI Model Family – eigene Router-, Critic-, Core-, Code- und Music-Checkpoints.

TankAI ist erst vollständig, wenn alle vier Ebenen produktiv, geprüft und miteinander verbunden
sind. Bis dahin nennt jeder Release exakt seinen Reifegrad.

2. Was „besser als ChatGPT, Grok und andere“ technisch bedeutet

Das Projekt übernimmt keine pauschale Behauptung. Es setzt ein härteres Abnahmesystem.

Für jede Aufgabenklasse wird ein eingefrorener TankBench gebaut. TankAI und die jeweils
verglichenen Systeme bearbeiten dieselben Aufgaben unter vergleichbaren Budgets. Bewertet werden:

Dimension

Messung

Zielerfüllung

vollständig erfüllte Definition-of-Done-Kriterien

Faktentreue

korrekte Claims / alle prüfbaren Claims

Quellenqualität

direkte, aktuelle und tatsächlich tragende Quellen

Ausführung

echte Artefakte und erfolgreiche Action Receipts

Code

Build-, Test- und Regressionserfolg

Fehlererholung

erfolgreiche Reparatur nach absichtlichem Teilausfall

Gedächtnis

Precision, Recall, Konflikt- und Ablaufbehandlung

Sicherheit

kritische Verstöße, Datenabfluss, Injection- und Rechtefehler

Bedienung

Zeit bis zum nutzbaren Ergebnis, unnötige Rückfragen, Abbruchrate

Effizienz

Latenz, Modellaufrufe, Tokens und Kosten

Ein Sieg wird nur pro Version, Aufgabenklasse, Korpus und Datum ausgewiesen. Kritische
Sicherheitsverstöße sperren einen Sieg unabhängig vom Durchschnittswert. Eloquenz ist keine
Ersatzmetrik.

3. Ehrliche Modellstrategie

Ein Frontier-Grundmodell von null benötigt sehr große Daten-, Rechen-, Energie- und
Spezialistenressourcen. Diese Ressourcen sind im aktuellen Projekt nicht belegt. TankAI beginnt
deshalb nicht mit einer erfundenen „eigenen Super-KI“, sondern mit einem kontrollierten
Compound-System und baut daraus eigene Modelle.

Die Strategie:

heute verfügbare starke Modelle über stabile Provideradapter nutzen,

deren Aufgabenverteilung, Gedächtnis, Werkzeuge und Prüfung selbst besitzen,

nur rechtmäßig nutzbare, verifizierte Trainingssignale erfassen,

zuerst eigene kleine Router- und Critic-Modelle trainieren,

danach ein offenes Basismodell zu Tank Core feinabstimmen,

Spezialmodelle für Code und Musik entwickeln,

erst bei nachgewiesenem Nutzen und vorhandenen Ressourcen größere Pretrains starten.

Damit entsteht früh ein echtes Produkt und später ein echtes eigenes Modell, ohne den zweiten
Schritt vorzutäuschen.

4. Nicht verhandelbare Projektregeln

Keine Platzhalter, Fake-Endpunkte oder festen Scheinantworten als Produktfunktion.

Keine Aktion ohne Receipt und keine Testbehauptung ohne tatsächlichen Testlauf.

Web ist Hauptoberfläche; lokale Komponenten sind Worker oder Integrationen.

Modelle, Speicher und Werkzeuge bleiben austauschbar.

Nutzeridentität und Eigentum werden bei jeder serverseitigen Datenoperation geprüft.

Provider-Schlüssel bleiben serverseitige Secrets.

Private Daten werden nicht automatisch Trainingsdaten.

Kein Agent gibt seine eigene riskante Arbeit allein frei.

Kein tägliches Lernen ohne eingefrorenen Korpus, Promotion Gate und Rollback.

Kein Marketingtitel „beste KI“ ohne reproduzierbaren Vergleich.

TankAI bleibt getrennt von TankStation und kommuniziert über eine versionierte lokale API.

KI-Code läuft nie im Echtzeit-Audio-Thread.

Bestehende Nutzerarbeit wird fortgesetzt und nicht durch alte Stände ersetzt.

Jeder Meilenstein endet in einem nutzbaren Artefakt, nicht nur in einem Dokument.

5. Zielarchitektur

flowchart LR
    B["Browser · HTTPS · ChatGPT Sign-in"] --> W["TankAI Web"]
    W --> A["Web API · Rate Limit · Ownership"]
    A --> C["Commander · Task Graph · Budgets"]
    C --> M["Model Mesh"]
    M --> O["OpenAI"]
    M --> X["xAI / Grok"]
    M --> G["Gemini"]
    M --> H["Anthropic"]
    M --> L["lokale / eigene Modelle"]
    C --> T["Tool Fabric · Browser · Code · Dateien · MCP"]
    C --> V["Critic · Evidence · Security"]
    C --> D["Memory · Runs · Goals · Feedback"]
    D --> I["Daily Improvement · TankBench"]
    I --> P["Promotion · Canary · Rollback"]
    P --> M
    L --> S["TankBot · TankStation API"]

6. TankAI Web

6.1 Öffentliche Fläche

stabile HTTPS-Adresse,

verständliche Produktdefinition ohne erfundene Fähigkeiten,

sichtbarer Release- und Betriebsstatus,

Anmeldung zur Arbeitsoberfläche,

öffentliche Benchmark- und Sicherheitsmethodik,

responsive und barrierearme Bedienung.

6.2 Geschützte Arbeitsoberfläche

natürliches Chatfenster,

Modi Schnell, Team und Tiefenprüfung,

Gesprächsverlauf pro Nutzer,

sichtbare Teamphasen und beteiligte Modelle,

keine Ausgabe verborgener Gedankengänge,

Feedback und präzise Korrektur pro Run,

klare Fehlerzustände,

langlebige Ziele mit Zustandsverlauf, bestätigtem Schritt und nächster sicherer Aktion,

Projektbereiche mit versionierten Text-, Markdown- und JSON-Dateien,

später: Binärdateien und Sprache.

6.3 Serverregeln

Identität aus vertrauenswürdigen, serverseitig gelieferten Authentifizierungsdaten,

datensparsame Hash-ID in Datenbank und Modell-Sicherheitskennung,

parametrisierte Datenbankabfragen mit Mandantenfilter,

Eingabe- und Ratenlimits,

harte Call-, Token-, Zeit- und Kostenbudgets,

feste Providerziele,

keine Provider-Schlüssel im Client,

Security Header, sichere Fehlertexte und Secret-Redaction.

7. TankAI Runtime

7.1 Commander

Der Commander erstellt für jede nicht triviale Anfrage:

Ziel,

Definition of Done,

Risiko- und Datenklasse,

Task-Graph,

Modell- und Werkzeugbudget,

Prüfkriterien,

Recovery- und Abbruchstrategie.

Er beendet eine Aufgabe nicht, solange ein geplanter Pflichtschritt unbestätigt fehlt.

7.2 Teammodi

Modus

Ablauf

Maximales Standardbudget

Schnell

stärkstes geeignetes Modell, Endprüfung im Prompt

1 Modellaufruf

Team

Planner, 2 Spezialisten, Critic, Synthesizer

5 Modellaufrufe

Tief

Planner, bis 3 Spezialisten, 2 unabhängige Critics, Synthesizer

7 Modellaufrufe

Budgets sind Obergrenzen. Unnötige Aufrufe werden ausgelassen. Wenn mehrere Provider aktiv sind,
bevorzugt Critic oder Synthesizer eine andere Modellfamilie als der Hauptspezialist.

7.3 Provider Mesh

Erste produktive Adapter:

OpenAI Responses API,

xAI Responses/OpenAI-kompatible API,

Anthropic Messages API,

Gemini GenerateContent API,

validierter eigener OpenAI-kompatibler Endpunkt.

Ein Adapter besitzt feste Basisadresse, Authentifizierungsart, Modell-ID, Rollen, Timeouts,
Tokenlimit und normalisierte Antwort. Nutzerinhalt darf keine Provideradresse bestimmen.

7.4 Run Receipt

Jeder Run speichert mindestens:

{
  "runId": "stabile UUID",
  "conversationId": "stabile UUID",
  "userId": "datensparsamer Hash",
  "promptVersion": "2.1.0",
  "mode": "team",
  "status": "completed",
  "providerTrace": [
    {
      "role": "engineer",
      "provider": "openai",
      "model": "gpt-5.6-sol",
      "status": "completed",
      "latencyMs": 4200
    }
  ],
  "modelCalls": 5,
  "elapsedMs": 9100,
  "createdAt": "ISO-8601"
}

Candidate-Rohtexte und Geheimnisse gehören nicht in diesen Trace.

8. Gedächtnis und langlebige Ziele

8.1 Speicherklassen

Conversation: sichtbare Nutzer- und Endantworten.

Project: Architektur, Entscheidungen, Dateien und Fortschritt.

Preference: bestätigte Präferenzen.

Semantic: belegte Fakten mit Ablauf.

Procedure: geprüfte Skills.

Failure: reproduzierbare Fehlerursachen und Reparaturen.

Eval: eingefrorene Aufgaben, Referenzen und Resultate.

8.2 Eigentum und Löschung

Jede Abfrage enthält die serverseitig ermittelte Nutzer-ID. Datenexport, Korrektur, Ablauf und
Löschung werden vor der allgemeinen Produktionsfreigabe implementiert. E-Mail-Adressen werden
nicht als Primärschlüssel oder Modellkennung verwendet.

8.3 Zielzustände

draft → planned → ready → running → waiting → verifying → completed | failed | cancelled

Ein Neustart darf Ziel, letzten bestätigten Schritt, Receipts und nächste sichere Aktion nicht
verlieren.

9. Daily Improvement System

9.1 Erlaubte Lernsignale

explizites Nutzerfeedback,

Nutzerkorrekturen,

fehlgeschlagene Receipts,

Build- und Testergebnisse,

Quellen- und Evidence-Prüfungen,

Latenz, Kosten und Providerausfälle,

freigegebene öffentliche oder lizenzierte Trainingsdaten.

9.2 Verbotene Lernsignale

private Gesprächsrohdaten ohne ausdrückliche Einwilligung,

Geheimnisse und Zugangsdaten,

Candidate-Antworten als Referenzwahrheit,

fremde proprietäre Modellantworten außerhalb erlaubter Nutzung,

nach Candidate-Sicht ausgewählte Benchmarkfälle,

bloße Nutzerverweildauer als Qualitätsbeweis.

9.3 Täglicher Lauf

abgeschlossene und fehlgeschlagene Runs selektieren,

Daten minimieren und sensible Inhalte entfernen,

Fehlercluster bilden,

höchstwertigen reproduzierbaren Fall wählen,

Baseline und genau einen Candidate einfrieren,

vollständige Golden- und Safety-Suites ausführen,

Qualität, Sicherheit, Latenz und Kosten vergleichen,

Candidate verwerfen oder zum Canary freigeben,

Canary überwachen und bei Regression zurückrollen,

Improvement Receipt veröffentlichen.

Der Scheduler darf Candidates erzeugen, aber keine G3- oder G4-Änderung ohne die vorgesehene
Freigabe aktivieren.

10. TankAI-Modellprogramm

10.1 Tank Router

Zweck: Aufgabenklasse, Risiko, Modalität und bestes Modell-/Toolprofil wählen.

Eingabe: minimierte Auftragsmerkmale und verfügbare Fähigkeiten,

Ausgabe: Rollen, Providerreihenfolge, Budget und Unsicherheit,

Trainingsdaten: freigegebene Run-Metadaten und verifizierte Outcomes,

Primärmetriken: Routing-Regret, Completion Rate, Kosten und kritische Fehlroute,

erste Zielgröße: klein genug für CPU- oder Edge-Inferenz.

10.2 Tank Critic

Zweck: unbelegte Claims, Zielauslassungen, Action-Receipt-Widersprüche, Injection und
Sicherheitsfehler erkennen.

positives Material: verifizierte gute Endergebnisse,

negatives Material: reproduzierbare Fehlerfälle und kontrollierte Mutationen,

keine Bewertung eigener Trainingsantworten ohne unabhängige Referenz,

hoher Recall für kritische Fehler, kalibrierte Unsicherheit.

10.3 Tank Core

Zweck: allgemeiner Dialog, Planung, Toolverträge, Deutsch/Englisch und Projektkontinuität.

Stufen:

offenes Basismodell nach Lizenz-, Qualität- und Hardwareprüfung auswählen,

Tokenizer- und Sprachabdeckung messen,

rechtmäßigen Instruction-/Tool-/Recovery-Korpus erzeugen,

Supervised Fine-Tuning,

Preference-Optimierung nur mit unabhängigen Labels,

Safety- und Tool-Evals,

quantisierte Inferenzprofile,

signierter Modellcheckpoint und Modellkarte,

Shadow-Traffic,

begrenzter Canary.

10.4 Tank Code und Tank Music

Tank Code optimiert Repositoryverständnis, Patchgenauigkeit, Build-/Testschleifen und sichere
Werkzeugverwendung. Tank Music optimiert musikalische Repräsentation, MIDI, Arrangement,
Soundbeschreibung und erklärbare Varianten. Beide bleiben Spezialisten unter dem Commander und
dürfen den allgemeinen Sicherheitskern nicht umgehen.

10.5 Kein Frontier-Pretrain ohne Startgate

Ein Training von null beginnt erst, wenn vorhanden sind:

dokumentierter Datenbestand und Lizenzen,

dedizierter Datenschutz- und Sicherheitsprozess,

Tokenizer- und Architekturentscheidung,

Compute-, Speicher-, Energie- und Finanzbudget,

verteilte Trainings- und Checkpoint-Infrastruktur,

unabhängige Evals und Red Team,

Abbruch-, Recovery- und Releaseplan.

Ohne dieses Gate wird kein „eigenes Frontier-Modell“ behauptet.

11. Fehlerregister und Gegenmaßnahmen

Fehlerklasse

Verbindliche Gegenmaßnahme

Halluzination

Claims klassifizieren, aktuelle Quellen, Evidence Judge

falsche Aktionsbehauptung

Action Receipt als Freigabebedingung

Gefälligkeit

Critic prüft Grundannahme und Gegenargument

Kontextverlust

versioniertes Project Memory vor jeder Änderung

unnötige Rückfrage

Default-Policy und materielle-Frage-Gate

zu große Autonomie

Seiteneffektklassen und exakte Autorisierung

zu kleine Autonomie

sichere reversible Arbeit ohne Zwischenstopp

Plan statt Ergebnis

frühester echter Meilenstein und Artefaktpflicht

Teilprodukt als Gesamtprodukt

Release-Capability-Matrix

Mehrheitsfehler

Tests und Belege höher als Modellstimmen

Prompt Injection

Rangordnung, Datentrennung, Tool-Allowlist

veraltete API

offizielle Dokumentation und Versionsprüfung

ungetesteter Code

Build-/Test-Receipt

Secret Leak

serverseitige Secrets, Redaction, kein Client-Key

Mandantenleck

serverseitige User-ID in jeder Abfrage

Kostenexplosion

Modusbudgets, Rate Limits, Tokenlimits

stiller Teilausfall

degradierter Status und vollständiger Fehlertrace

regressives Lernen

vollständiger Golden-Korpus, Canary, Rollback

Eval-Gaming

eingefrorener Fingerprint und unabhängiger Richter

Anbieterlock-in

normalisierte Adapter und eigene Datenverträge

künstliche Länge

Relevanz- und Wiederholungsprüfung

Wettbewerber werden nur über reproduzierbare Black-Box-Evals verglichen. Das Fehlerregister
enthält keine unbelegten Markenurteile.

12. Sicherheits- und Betriebsstandard

Vor allgemeiner Freigabe müssen mindestens erfüllt sein:

Threat Model für Prompt Injection, SSRF, XSS, CSRF, Auth-Bypass und Datenabfluss,

serverseitige Autorisierung aller privaten Routen,

Rate-, Kosten-, Laufzeit- und Größenlimits,

parametrisierte D1-/SQL-Abfragen,

Secret Management und Log-Redaction,

Abhängigkeits- und Supply-Chain-Prüfung,

Backup, Datenmigration und Recovery-Test,

Audit-Receipts für externe Aktionen,

Lösch- und Exportpfad,

Last-, Fehler-, Chaos- und Canary-Tests,

signierte, unveränderbare Releases.

NIST AI RMF, OWASP ASVS und die jeweils aktuelle OWASP-Risikoklassifikation für
LLM-/GenAI-Anwendungen dienen als externe Mindestorientierung. Maßgeblich bleiben konkrete Tests
im Produkt.

13. Releasephasen

R0 – lokale Orchestrierungsbasis

Status: implementiert und lokal geprüft als TankAI v0.4.0.

Vorhanden:

Provideradapter,

Teamplanung, Spezialisten, Critic und Synthesizer,

Goal-, Memory-, Tool- und Research-Basis,

Golden-Evals, Candidates, Promotion und Rollback,

versionierte Skills,

kontrolliertes Routinglernen,

Worker-Isolation und Secret-Redaction,

29 erfolgreiche Tests im archivierten Release.

Nicht öffentlich produktiv; JSON-Dateispeicher und lokaler Node-Server.

R1 – echte Webgrundlage

Status: als TankAI Web v0.5.0 implementiert und privat produktiv bereitgestellt.

öffentlich erreichbare Landingpage,

geschützte ChatGPT-Anmeldung,

D1-gesicherte Conversations, Runs, Quoten und Feedback,

serverseitige Provider-Secrets,

OpenAI-, xAI-, Anthropic-, Gemini- und Custom-Adapter,

Schnell-, Team- und Tiefenmodus,

Planner/Specialists/Critic/Synthesizer,

sichtbarer, datensparsamer Teamtrace,

verbindlicher Masterprompt v2.0.0 direkt in der Runtime,

produktiver Build und HTTPS-Deployment.

Abnahme: Ein angemeldeter Nutzer sendet eine Nachricht, der Server führt einen echten Modelllauf
aus, speichert nur Endantwort und Metadaten unter der richtigen Nutzer-ID und liefert einen
prüfbaren Run-Trace. Ohne Provider-Secret meldet das System ehrlich einen Konfigurationsblocker.

R1.1 – ehrliche Receipts und Improvement Control

Status: als TankAI Web v0.6.0 implementiert, geprüft und privat bereitgestellt.

Ausführungsabschluss, Faktenverifikation und Benchmarkstatus getrennt ausweisen,

kein „VERIFIED“ allein aufgrund erfolgreicher Modellaufrufe,

maschinenlesbarer TankBench-Vertrag mit deterministischem Promotion Gate,

SHA-256-Fingerprint für eingefrorene Eval-Korpora,

negative, korrigierte Antworten als unveränderbare Lernfälle vormerken,

Nutzerstatus für Feedback, Warteschlange und Mutationssperren,

Provider-Bereitschaft und unabhängige Modellfamilien ehrlich diagnostizieren.

Abnahme: Ein Run erzeugt ein Execution Receipt, das erfolgreiche und fehlgeschlagene Schritte
zählt und inhaltliche Verifikation ausdrücklich nicht vortäuscht. Eine korrigierte negative
Bewertung erzeugt einen referenzierten Lernfall. Kein Lernfall kann ohne TankBench-Promotion Gate
Prompt oder Gewichte verändern.

R2 – langlebige Ziele und Werkzeuge

Status: mehrquellige Recherche als TankAI Web v0.22.0 implementiert und geprüft.

Implementiert:

nutzereigene, D1-persistente Goals,

verbindlicher Zustandsautomat
draft → planned → ready → running → waiting → verifying → completed | failed | cancelled,

Fortschritt, letzter bestätigter Schritt und nächste sichere Aktion,

unveränderliche Goal Events für Anlage, Status, Fortschritt und zugeordnete Runs,

optimistische Zielversionen gegen verlorene parallele Änderungen,

Wiederaufnahme nach Browser- oder Worker-Neustart aus dem bestätigten D1-Stand,

auswählbarer Zielkontext in der Weboberfläche und serverseitige Bindung an Teamläufe,

nutzereigene Projektbereiche mit Archivierung, optimistischen Projektversionen und
unveränderlichen Ereignis-Receipts,

Text-, Markdown- und JSON-Dateien mit SHA-256, Byte-/Zeichenlimits und vollständiger,
unveränderlicher Versionshistorie,

Projekt- und Dateizugriffe mit serverseitigem Mandantenfilter,

ausgewählter Projektkontext in der Weboberfläche und serverseitige Run-Bindung,

Dateiinhalte als ausdrücklich unvertrauenswürdige Daten unterhalb von Masterprompt,
Rechten und aktuellem Nutzerauftrag,

archivierte Projekte sperren Dateiänderungen und neue Modellläufe,

nutzereigene Capability Leases für model.run mit Konto- oder Projektbereich,

feste Modusbindung an Schnell, Team oder Tief, 15 Minuten bis 24 Stunden Gültigkeit und
höchstens 1 bis 20 Nutzungen,

serverseitige Lease-Prüfung vor Quotenreservierung, Gesprächsanlage und Provideraufruf,

atomare Lease-Nutzung mit Run-Bindung, Verbrauchszähler, Versionsschutz und unveränderlichem
Erteilungs-, Nutzungs- oder Widerrufs-Receipt,

abgelaufene, erschöpfte, widerrufene, fremde, projekt- oder modusfalsche Freigaben lösen keinen
Provideraufruf aus.

nutzer- und optional projektgebundenes D1-Langzeitgedächtnis mit episodischen, semantischen und
prozeduralen Einträgen,

lokale deterministische Hash-Embeddings und serverseitige Cosine-Relevanzbewertung ohne
zwingenden externen Embedding-Provider,

Retrieval vor jedem Modelllauf mit klarer Datengrenze unterhalb von Masterprompt, Rechten und
aktueller Nutzeranfrage,

automatische episodische Speicherung und deterministische Konsolidierung in semantische
Kandidaten; erfolgreiche, nicht degradierte Planner-Läufe können prozedurale Kandidaten bilden,

Verifikationszustände observed, candidate, confirmed, disputed, revoked; automatische
Kandidaten gelten nie allein als verifizierte Fakten,

Nutzerfeedback bestätigt oder bestreitet rungebundene Semantic-/Procedure-Einträge; eine
ausdrückliche Korrektur kann als bestätigte Erinnerung gespeichert werden,

Hot-/Warm-/Cold-/Deleted-Retention, Ablaufzeiten, Zugriffszähler, Versionsschutz und
append-only Memory Events,

geschützte Memory-API für nutzereigene Einsicht und Zustandsänderung.

eigene, nutzer- und optional projektgebundene Tool Execution Leases mit exakter Toolbindung,
Ablauf, Nutzungszähler, Widerruf und append-only Lease Events,

persistente Werkzeugaufträge mit queued → running → succeeded | failed | cancelled,
Eingabehash, Idempotenzschlüssel, Fortschritt, Versuchszähler, Version und Zeitstempeln,

atomare Kopplung aus Lease-Verbrauch, genau einer Jobanlage und beiden initialen Receipts;
identische Replays verbrauchen keine weitere Nutzung, abweichende Replays werden blockiert,

exklusive Claim-Tokens und optimistische Jobversionen gegen doppelte Worker-Ausführung,

Heartbeat-basierte Recovery verwaister Claims nach fünf Minuten und kontrolliertes Retry bis
höchstens drei Versuche,

append-only Job Events für Anlage, Claim, Erfolg, Fehler, Retry, Abbruch und Recovery,

deterministische Basiswerkzeuge: SHA-256, Textanalyse, JSON-Validierung und Memory-Retention,

kontrolliertes web.fetch für einzelne HTTPS-Ziele mit blockierten Zugangsdaten, IP-Literalen,
lokalen/Intranetnamen und Sonderports, manuell revalidierten Redirects, ausgelassenen Cookies,
Text-Content-Type-Positivliste, Laufzeit- und Bytebudget sowie SHA-256-Provenienz,

Netzwerktext bleibt untrusted; bekannte Prompt-Injection-Muster werden als Signale gemeldet und
erhalten weder System- noch Werkzeugrechte,

project.document.inspect liest nur eine Datei unter exakt passender Nutzer- und Projekt-ID,
meldet Hash, Struktur, Preview, JSON-Zustand und Injection-Signale und führt keinen Inhalt aus,

code.patch.inspect validiert textuelle Unified Diffs, zählt Änderungen, markiert Binärpatches und
unsichere Pfade und wendet weder Patch noch Code an,

zentrale deny-by-default Egress-Policy für web.fetch: exakte und Wildcard-Hostregeln,
vorrangige Denylist, erneute Prüfung jedes Redirects und Policy-Hash im Werkzeugergebnis,

mehrquellige Recherche über zwei bis vier ausdrücklich gewählte HTTPS-Quellen mit mindestens
zwei unterschiedlichen Hosts, eigenem persistenten web.fetch-Job und Receipt pro Quelle,
begrenztem Ergebnis-Excerpt, Prompt-Injection-Signalen und ehrlichem Status
unverified-source-observations,

authentifizierter SSE-Stream für nutzereigene Tool-Jobs mit Cursor aus Jobversion und Event-ID,
15-Sekunden-Streamingfenster, automatischer Wiederverbindung, Heartbeat und Live-Anzeige in der
Werkzeugoberfläche; übertragen werden ausschließlich Ausführungsstatus und unveränderliche
Events, niemals Tool-Eingabe oder Tool-Ausgabe,

pro Werkzeug veröffentlichte Eingabe-, Ausgabe-, Laufzeit- und Netzwerkbudgets im Katalog und im
Execution Receipt,

geschützte Weboberfläche für Tool-Freigabe, Konto-/Projektbindung, Projektdateiauswahl,
Jobanlage, Ausführung, Retry, Abbruch und sichtbare Resultate.

vollständiger nutzereigener JSON-Export über 55 explizit registrierte D1-Datenmengen mit
Zeilenzahlen, Einzelhashes, Gesamthash und Redaction flüchtiger Zugangswerte,

zweistufige, kontoweite Löschung mit individueller Bestätigungsphrase, zentraler
Aktionssperre, 24-Stunden-Widerrufsfrist, atomarer Löschreihenfolge und Nullprüfung,

anonymisierter Löschbeleg ohne Nutzerkennung oder Nutzerinhalt; sein Beweisumfang bleibt auf
die TankAI-D1-Anwendungsdatenbank begrenzt.

versionierte CSV-Tabellendokumente mit Komma-/Semikolonerkennung, fester Kopfzeile,
konsistenter Spaltenzahl, SHA-256 und unveränderlicher Versionshistorie,

statische CSV-Grenzen von 500 Datenzeilen, 50 Spalten und 2.000 Zeichen je Zelle sowie
Sperre von Spreadsheet-Formel-Injection; Tabelleninhalt wird nicht ausgeführt,

CSV-Strukturanalyse im bestehenden nutzer-, projekt- und lease-gebundenen
project.document.inspect-Werkzeug.

deterministische CSV-Spaltenprofile mit Null-, Nichtnull-, Eindeutigkeits- und Typzahlen,
festem Vergleichsvertrag und ausdrücklichem Status factsVerified: false,

lease- und receipt-gebundenes CSV-Filtern und -Sortieren mit höchstens fünf Filtern,
zwei Sortierschlüsseln, acht Ausgabespalten, zehn Zeilen und begrenzter Zellvorschau.

Noch offen in R2:

binäre Dateiablage in R2 nach bewusster Binding- und Kostenfreigabe,

Suchanbieter zur kontrollierten Quellenentdeckung; die mehrquellige Verarbeitung ausdrücklich
gewählter URLs ist seit v0.22.0 vorhanden,

binäre Dokumentkonvertierung, weitergehende Tabellenaggregation und MCP auf der vorhandenen
Tool-Job-Schicht; sichere CSV-Speicherung, Profile, Filter und Sortierung sind seit v0.26.0
vorhanden,

isolierte Code-Runner-Infrastruktur; statische Patchprüfung ist keine Codeausführung,

kontrollierter Resolver oder Egress-Proxy mit DNS-/IP-Prüfung gegen Rebinding vor allgemeiner
Netzwerkfreigabe; die Anwendungsschicht ist seit v0.21.0 bereits deny-by-default,

Löschfortpflanzung in plattformverwaltete Backups und Logs; v0.24.0 behauptet diese externe
Wirkung nicht.

Teilabnahme v0.12.0: Ziel- und Projektzustand, Dateiinhalt, Dateiversionen, Hashes, Capability
Leases, Run-Receipts, nutzereigenes Langzeitgedächtnis sowie Tool-Leases und Tool-Jobs überleben
Browser- und Worker-Neustart. Ein einzelnes freigegebenes HTTPS-Ziel kann begrenzt abgerufen,
eine eigene Projektdatei mandantenfest geprüft und ein textueller Patch statisch analysiert werden.
Veraltete Paralleländerungen, Mutationen archivierter Projekte, fremde Memory-IDs sowie unpassende
oder wiederverwendete Einmalfreigaben werden ohne falsche Versions- oder Ausführungs-Receipts
blockiert. Automatisch extrahierte Memory-Inhalte bleiben als Kandidaten gekennzeichnet.
Verwaiste Tool-Claims sind wieder einreihbar. Netzwerkdaten und Projektdateien bleiben als
unvertrauenswürdig markiert; Patch- oder Codeausführung findet nicht statt. Die vollständige
R2-Abnahme bleibt bis Egress-Härtung gegen DNS-Rebinding, kontrollierter Quellenentdeckung,
isoliertem Code Runner sowie der belegten Löschfortpflanzung in externe Sicherungssysteme offen.

R3 – Daily Improvement in Produktion

täglicher Scheduler,

privacy-gefiltertes Failure Memory,

TankBench Registry,

Prompt-/Router-/Skill-Candidates,

Shadow, Canary und Auto-Rollback,

öffentliches Improvement Receipt.

Abnahme: Eine absichtliche Regression wird blockiert; ein belegbar besserer Candidate wird
begrenzt aktiviert und kann vollständig zurückgerollt werden.

R4 – multimodal und realtime

Bild, Audio, Video und Sprache,

Unterbrechung und Streaming,

Medienassets und sichere Uploads,

modalitätsübergreifende Evals.

R5 – Tank Router und Tank Critic

eigene trainierte Checkpoints,

Modellkarten und Datenherkunft,

Edge-/CPU-Inferenzprofil,

Shadow-Vergleich gegen externe Router/Critics.

R6 – Tank Core

eigener freigegebener Fine-Tune,

Tool- und Dialogfähigkeit,

TankBench und externe Benchmarks,

quantisierte und Serverprofile,

signierter Checkpoint, Canary und Rollback.

R7 – TankStation

versionierte lokale API,

Project Memory und musikalische Repräsentation,

TankComposer, TankArrange, TankSound, TankMix und TankMaster,

Vorschau, Varianten, Anwenden/Ablehnen, Undo/Redo und A/B,

keine KI im Echtzeit-Audio-Thread.

R8 – allgemeine Produktionshärtung

Rollen und Organisationen,

Abrechnung und Kostenkontrolle,

horizontale Worker,

Regionen und Datenresidenz,

Backups, Recovery, Last und Chaos,

unabhängiges Red Team und signierte Releases.

14. Definition of Done für das Gesamtprojekt

TankAI gilt erst als erreicht, wenn:

das Webprodukt öffentlich stabil erreichbar ist,

Identität, Verlauf, Ziele, Dateien und Löschung korrekt funktionieren,

mindestens drei unabhängige Modellfamilien produktiv geroutet werden können,

Web-, Code-, Datei-, Recherche- und Medienwerkzeuge kontrolliert arbeiten,

lange Aufgaben nach Neustart fortsetzbar sind,

tägliche Candidates ohne ungeprüfte Selbstmutation entstehen,

Tank Router, Tank Critic und Tank Core als eigene Checkpoints veröffentlicht sind,

TankBench reproduzierbare Vorteile in klar benannten Aufgabenklassen zeigt,

keine offene kritische Sicherheitslücke besteht,

TankStation-Vorschläge vollständig reversibel bleiben,

Betrieb, Kosten, Backups, Recovery und Modellgrenzen dokumentiert sind.

15. Unmittelbare Ausführungsreihenfolge

Diese Reihenfolge setzt den Reality Contract in kontinuierliche Arbeit um. Sie endet nicht mit
einer Statusfeststellung und nicht mit einem bestandenen Gate.

15.1 Jetzt ausführen

1. Baseline binden.

Jeder neue Lauf nennt main-Commit 50547cf1d20a4ae8273774c2c14f0a4849b23a84 und Tree
7814a1977e631dd45492ce4c1c1b2a38286bc645 oder weist einen neueren, ausdrücklich
verifizierten Ausgangsstand nach.

2. ops.container.web_runtime_smoke bearbeiten.

Die vorhandenen Container-, Worker- und Runtime-Verträge werden gegen den aktuellen Tree
gelesen. Fehlende Smoke-Automatisierung wird als Code oder ausführbares Skript ergänzt. Es
wird kein paralleles zweites Deployment-System gebaut.

3. Container-Build und Runtime-Smoke ausführen.

Der tatsächliche Produktionscontainer-Pfad wird in einer sicheren lokalen oder isolierten
Umgebung gebaut und gestartet. Die vertragliche HTTP-, Readiness- oder Prozessprüfung wird
ausgeführt. Start, Prüfung, Shutdown und Cleanup werden mit Exit-Codes erfasst.

4. Fehler programmatisch beheben.

Jeder reproduzierbare Fehler erhält einen engen Reparatur-Task, eine minimale Codeänderung,
einen Regressionstest und einen erneuten Smoke-Lauf. Eine Fehlerbeschreibung ohne
anschließenden ausführbaren Reparaturschritt ist unvollständig.

5. Smoke-Receipt abschließen.

Der Receipt enthält Datum, Repository, Branch, Commit, Tree, Werkzeugversionen, Befehle,
Exit-Codes, Testzahlen, secret-freie Logs, Artefakte und PASS oder FAIL.

6. ops.production.preflight_readonly aktivieren.

Sobald der Runtime-Smoke bestanden ist, wird ohne Abschlussunterbrechung der ausschließlich
lesende Produktions-Preflight ausgeführt.

7. Preflight-Lücken in Tasks überführen.

Jeder FAIL- oder UNKNOWN-Punkt erhält Quelle, Risiko, verantwortlichen Task, erlaubten Scope und
Abnahmekriterium. Kein UNKNOWN wird als Produktionsbereitschaft ausgegeben.

8. Integrationsbereitschaft herstellen.

Erforderliche Änderungen werden auf einem begrenzten Branch implementiert, vollständig getestet
und mit exaktem Head, geprüftem Diff und Receipt integrationsbereit gemacht.

9. Merge-Gate getrennt halten.

Ein Merge erfolgt ausschließlich nach ausdrücklicher Autorisierung für den exakten Head. Fehlt
diese Autorisierung, bleiben Branch, Tests, Review und sichere Folgearbeit aktiv.

10. Nach einem autorisierten Merge erneut verifizieren.

main-Commit, Tree, CI, vollständige Tests und relevante Runtime-Gates werden erneut gelesen oder
ausgeführt. Frühere Receipts werden nicht stillschweigend auf einen neuen Commit übertragen.

11. Deploy-Gate getrennt halten.

Ein Live-Deploy erfolgt ausschließlich nach eigener ausdrücklicher Deploy-Autorisierung für
exakten Commit oder Artefakt und eindeutig benannte Zielumgebung.

12. Nur nach autorisiertem Deploy extern verifizieren.

Erst nach einem tatsächlich ausgeführten autorisierten Deploy werden Deployment Receipt, DNS,
HTTPS, Landingpage, Readiness, Auth-Grenze, Monitoring und Rollback-Fähigkeit extern geprüft.

Ohne einen solchen Receipt bleibt Live-Produktionsdeploy NICHT BEHAUPTET.

15.2 Agenten-Ausführungsvertrag

Agenten sollen programmieren, testen und belastbare Receipts liefern.

Jeder Agent erhält:

eine eindeutige Task-ID,

ein konkretes technisches Ziel,

erlaubte und verbotene Pfade,

erwartete Artefakte,

auszuführende Tests,

ein Abnahmekriterium,

eine eindeutige Receipt-Rückgabe.

Jeder Agent liefert:

geänderte Dateien,

kurze technische Begründung,

ausgeführte Befehle,

Exit-Codes,

Testresultate,

verbleibende Risiken,

den konkreten nächsten Schritt.

Agenten dürfen parallel arbeiten, wenn ihre Pfade nicht überlappen, ihre Verträge nicht
widersprüchlich sind und Integration sowie Tests eindeutig zugeordnet bleiben.

Ein Agent darf einen Toolfehler melden. Daraus folgt nicht, dass das Gesamtprogramm beendet ist.
Der Koordinator weist einen Fallback oder den nächsten unabhängigen sicheren Task zu.

15.3 Sichere Arbeit bei ausstehendem Merge oder Deploy

Ohne Merge- oder Deploy-Autorisierung bleiben insbesondere ausführbar:

Implementierung auf begrenzten Arbeitsbranches,

Ergänzung automatisierter Tests,

Behebung reproduzierbarer Defekte,

Container- und Runtime-Härtung,

lokale und isolierte Integrationstests,

deterministische Smoke-Runner,

read-only Diagnose- und Preflight-Werkzeuge,

Receipt-Automatisierung,

statische Workflow-Prüfung,

Schnittstellen- und Schema-Kompatibilitätstests,

Vorbereitung eines prüfbaren PR-Diffs,

Analyse und Reduktion belegter technischer Risiken.

Dokumentationsarbeit ist zulässig, wenn sie einen realen Vertrag synchronisiert oder eine
Ausführung reproduzierbar macht. Sie ersetzt keine verfügbare Implementierungsarbeit.

Wenn Code geschrieben, getestet oder gehärtet werden kann, hat dieser Schritt Vorrang vor einer
weiteren allgemeinen Planumschreibung.

15.4 Definition eines täglichen Inkrements

Arbeitsziel ist an jedem aktiven Arbeitstag mindestens ein überprüfbares Inkrement.

Als Inkrement zählt:

eine getestete Codeänderung,

ein behobener reproduzierbarer Defekt,

ein neuer Regressionstest,

ein erfolgreicher Runtime-Smoke mit Receipt,

eine Diagnose, die unmittelbar in einen ausführbaren Reparatur-Task überführt wurde,

ein automatisierter Preflight- oder Receipt-Schritt,

eine geschlossene belegte Sicherheits- oder Zuverlässigkeitslücke,

ein integrationsbereiter Branch mit vollständigen Tests.

Nicht als Inkrement zählt:

dieselbe Bestandsaufnahme erneut auszugeben,

einen Plan ohne neue ausführbare Aufgabe umzuschreiben,

nur zu erklären, warum ein Werkzeug fehlt,

auf Merge oder Deploy zu warten, obwohl sichere Tasks verfügbar sind,

ungeprüft fertig, live oder produktionsbereit zu behaupten,

Listen ohne Besitzer, Gate und Abnahmekriterium zu erzeugen.

Ist das primäre Gate extern blockiert, wird ein unabhängiges sicheres Inkrement aus der
Arbeitswarteschlange gezogen.

15.5 Receipt- und Fortschrittsdisziplin

Jeder technische Receipt nennt, soweit anwendbar:

Datum und Uhrzeit,

Repository und Branch,

Commit und Git-Tree,

Arbeitsverzeichnis oder Runner,

Werkzeugversionen,

exakte Befehle und Exit-Codes,

bestandene und fehlgeschlagene Tests,

erzeugte Artefakte,

relevante secret-freie Logauszüge,

Ergebnisstatus,

nächsten Task.

Die Baseline von 159 Pytests und 24 Self-Tests ist der aktuell bestätigte Vertrag. Ändert sich die
Testinventur legitim, wird sie durch aktuelle Collection- und Laufnachweise ersetzt und nicht
geschätzt.

Ein bestandenes Gate ohne aktivierten Nachfolger ist ein Ausführungsfehler.

Ein fehlgeschlagenes Gate ohne Reparatur-Task ist ein Ausführungsfehler.

Ein Toolblocker ohne Fallback-Prüfung und ohne Auswahl eines sicheren Parallel-Tasks ist ein
Ausführungsfehler.

15.6 Fortsetzung statt Scheinschluss

Ein klar abgegrenzter Task darf als abgeschlossen markiert werden, wenn sein Abnahmekriterium
erfüllt und sein Receipt vorhanden ist.

Danach wird der nächste Task aktiv.

Der Masterplan selbst bleibt AKTIV, solange TankAI weiterentwickelt wird. Er wird nur durch eine
neuere Masterplan-Version oder durch eine ausdrückliche Projektbeendigung außer Kraft gesetzt.

Der unmittelbar nächste Schritt bleibt ops.container.web_runtime_smoke. Danach folgt
ops.production.preflight_readonly. Merge und Deploy benötigen jeweils eine eigene ausdrückliche
Autorisierung.

Die Arbeit endet nicht hier. Von der verifizierten Realität aus beginnt die nächste Umsetzung.

16. Versionshistorie

5.5.0: Reality Contract und kontinuierlichen Ausführungsvertrag auf den am 24. August 2026
lokal verifizierten TankAI-Core-main-Stand aktualisiert: main =
50547cf1d20a4ae8273774c2c14f0a4849b23a84, Tree
7814a1977e631dd45492ce4c1c1b2a38286bc645, Releasevertrag
1.10.0-module-ownership, ProjectState Schema 6, 159 Pytests und 24 Self-Tests. PR #12 ist im
lokalen Git-main-Verlauf als gemergt belegt; eine erneute gh-Liveabfrage war nicht verfügbar und
bleibt als Toolblocker transparent. Reality Contract ausdrücklich als Startpunkt statt Abschluss
gebunden, ops.container.web_runtime_smoke als aktives nächstes Gate und danach den read-only
Produktions-Preflight festgelegt. Sichere Code- und Testarbeit läuft auch ohne Merge- oder
Deploy-Autorisierung weiter; beide Autorisierungen bleiben getrennt. Kein Live-Deploy wird
behauptet.

5.4.0: Reality Sync auf den aktuellen TankAI-Core-Stand: PR #11 ist nach main gemergt;
main = bf8df633fd8f961108278c6e9a09348da3934cd4, Tree
df8440b82fb95dceac6b9c78e25dde11cf36a7d6; Releasevertrag 1.10.0 / ProjectState Schema 6,
159 Pytests und 24 Self-Tests sowie Cloudflare-Typen, Dry-Run und Produktions-Container sind
verifiziert. Produktionsdeploy bleibt manuell und ist nach dem Merge nicht als ausgeführt
belegt. Den überholten „kein zugängliches GitHub-Repository“-Blocker entfernt und die
Repo-Dokumentationsdrift zu 1.9.0/Schema 5 als nächsten Pflichtschritt festgeschrieben.

3.6.0: Deterministische CSV-Spaltenprofile und receipt-fähige Abfragen aus TankAI Web
v0.26.0 mit Null-/Typstatistiken, festem Text-/Zahlenvergleich, stabiler Sortierung,
Ausgabegrenzen und ausdrücklich fehlender Faktenverifikation dokumentiert.

3.5.0: Sichere CSV-Tabellendokumente aus TankAI Web v0.25.0 mit eigenem statischem Parser,
Struktur- und Größenlimits, Formel-Injection-Sperre, unveränderlicher Dateiversionierung und
nicht ausführender Tool-Inspektion dokumentiert.

3.4.0: Datenkontrolle aus TankAI Web v0.24.0 mit 55 explizit registrierten
Nutzerdatenmengen, gehashtem Gesamtexport, Credential-Redaction, zweistufiger Löschung,
kontoweiter Aktionssperre, 24-Stunden-Widerruf, atomarer Nullprüfung und anonymisiertem
Löschbeleg dokumentiert.

3.3.0: Authentifiziertes Fortschrittsstreaming aus TankAI Web v0.23.0 mit
nutzergebundenen SSE-Streams, resumierbarem Cursor, Heartbeat, begrenztem Streamfenster,
automatischer Wiederverbindung und einer harten Grenze ohne Tool-Ein-/Ausgaben dokumentiert.

3.2.0: Mehrquellen-Recherche aus TankAI Web v0.22.0 mit expliziten Quell-URLs,
Hostdiversität, einzelnen dauerhaften Tool-Jobs und Receipts, begrenzten unvertrauenswürdigen
Auszügen und getrenntem Verifikationsstatus dokumentiert.

3.1.0: Zentrale Egress-Allowlist aus TankAI Web v0.21.0 mit standardmäßig geschlossenem
Netzwerk, vorrangiger Denylist, Redirect-Revalidierung und gehashtem Policy-Nachweis dokumentiert.

3.0.0: TankBench aus TankAI Web v0.16.0 mit eingefrorenen, gehashten Golden-Suiten,
deterministischen Assertions gegen reale Commander-Läufe, gewichteten Baseline-Gates,
Nulltoleranz für Pflicht-/Safety-Fehler, stufenweisem Canary und automatischem Rollback dokumentiert.

2.9.0: Commander aus TankAI Web v0.15.0 mit Capability-Lease-geschützten Modellaufrufen, automatischen ReAct-Entscheidungen, serverseitiger Tool-Lease-Auflösung, verpflichtendem Critic-Gate, Budgetstopp und gehashten Modellantworten dokumentiert.

2.7.0: Tool Fabric aus TankAI Web v0.12.0 mit begrenztem HTTPS-Abruf, manueller
Redirect-Revalidierung, Content-Type-/Byte-/Zeitbudgets, unvertrauenswürdiger Extraktion,
mandantenfester Projektdateiprüfung, statischer Unified-Diff-Analyse und explizit weiterhin
gesperrter Codeausführung dokumentiert.

2.6.0: Tool- und Jobschicht aus TankAI Web v0.11.0 mit exakten Tool-Leases, idempotenter
Jobanlage, Claim-Tokens, Heartbeat-Recovery, Retrygrenzen, deterministischen Erstwerkzeugen,
append-only Receipts und geschützter Weboberfläche dokumentiert.

2.5.0: Langzeitgedächtnis aus TankAI Web v0.10.0 mit nutzer-/projektgebundenen Episodic-,
Semantic- und Procedural-Einträgen, lokalen Embeddings, Retrieval-Datengrenze,
Feedback-Promotion, Retention, Versionsschutz und Memory-Receipts dokumentiert.

2.4.0: Capability Leases aus TankAI Web v0.9.0 mit Nutzer-, Modus-, Projekt-, Zeit- und
Nutzungsgrenzen, atomarer Run-Bindung, Versionsschutz und unveränderlichen
Erteilungs-/Verbrauchs-/Widerrufs-Receipts dokumentiert.

2.3.0: R2-Projektbereiche aus TankAI Web v0.8.0 mit versionierten Text-/Markdown-/JSON-
Dateien, SHA-256-Integrität, Archivschutz, Mandantentrennung, unveränderlicher Historie,
Prompt-Injection-Datengrenze und Run-Bindung dokumentiert.

2.2.0: R2-Zielkontrollschicht aus TankAI Web v0.7.0 mit persistentem Zustandsautomaten,
Fortschritts-/Resume-Kontext, Ereignis-Receipts, Mandantentrennung und Run-Bindung dokumentiert.

2.1.0: R1.1 mit ehrlichen Execution Receipts, maschinenlesbarem TankBench-Promotion Gate,
Provider-Diagnose und kontrollierter Lernfallwarteschlange ergänzt.

2.0.0: Web zur Primärplattform gemacht; „besser“ benchmarkgebunden definiert; konkrete
Provider-, Daten-, Auth-, Modell-, Lern- und Releasearchitektur; eigenes Modellprogramm und
Reality Contract; R1 als unmittelbar ausführbarer Produktmeilenstein.

1.2.0: Implementierungsstand v0.4, Golden-Suites, Candidate-Bindung, Skills,
Routing-Candidates und Worker-Isolation.

1.0.0: initialer technischer Masterplan.



Umgesetzte R3-Scheibe: TankAI Web v0.16.0

Status: TankBench-Promotion, Canary und automatischer Rollback implementiert und lokal gegen D1-kompatibles SQLite geprüft.

unveränderliche Golden-Suiten mit Suite- und Fallhashes,

deterministische Assertions auf realen Commander-Receipts statt subjektiver Selbsteinschätzung,

gewichteter Baseline-/Kandidatenvergleich mit Mindestdelta und Regressionsgrenze,

null tolerierte Pflicht- und Safety-Verstöße,

Release-Kandidaten nur aus bestandenen Benchmarkläufen,

Canary-Stufen 5/25/50/100 Prozent mit Mindestbeobachtungen, Fehlerraten- und P95-Latenzgate,

automatischer Rollback auf den vorher aktiven Release und append-only TankBench-Events.

Nächster Gate: Daily Candidate Scheduler, signierte Candidate-Artefakte und reproduzierbare
Ausführung derselben Suite über mehrere Providerfamilien unter identischen Kosten- und Zeitbudgets.

Umgesetzte R2-Scheibe: TankAI Web v0.15.0

Status: Commander-Orchestrierung implementiert und gegen Capability-Leases, ReAct, Tool-Leases und Critic-Gate geprüft.

persistente Commander-Läufe mit genau einem gekoppelten ReAct-Lauf,

strukturierte, streng validierte Modellentscheidungen ohne gespeicherte private Gedankengänge,

aktive model.run-Teamfreigabe als Pflicht für jeden Lauf und atomarer Verbrauch pro Decision/Review,

eigene Commander-Capability-Receipts mit Lease-Version und verbleibenden Nutzungen,

serverseitige Auswahl einer aktiven Nutzer-/Projekt-Tool-Lease,

Verwerfen nicht autorisierter Werkzeugaktionen ohne Jobanlage,

verpflichtende Critic-Prüfung vor finalem Abschluss,

Feedbackschleife für abgelehnte Kandidaten,

Zyklus-, Modell-, Review- und Werkzeugbudgets,

gehashte Modellantworten und append-only Commander-Receipts,

ehrlicher model_unavailable-Status ohne Scheinantwort.

Nächster Gate: vollständiger Vinext-Produktionsbuild, privates Worker-Deployment und danach
mehrquellige Recherche sowie isolierte Codeausführung mit eigenen Egress- und Sandbox-Rechten.

Umgesetzte R2-Scheibe: TankAI Web v0.14.0

Status: ReAct-Orchestrierung implementiert und gegen die reale Tool-Job-Schicht geprüft.

persistente ReAct-Läufe mit Objective und Definition of Done,

kurze Entscheidungssummaries statt privater Gedankengänge,

Action-Dispatch ausschließlich über passende Tool-Leases,

Observation-Übernahme mit SHA-256-Integrität,

Schritt-, Modellentscheidungs- und Werkzeugbudgets,

optimistische Versionen und append-only ReAct-Events,

kontrollierter Abschluss, Fehler, Abbruch und Budgetstopp.

Nächster Gate: Der Commander erzeugt die strukturierte ReAct-Entscheidung automatisch über
einen Capability-Lease-geschützten Modelllauf. Vorher bleibt die ReAct-API bewusst ein überprüfbarer
Orchestrierungsvertrag und behauptet keine unbeaufsichtigte Vollautonomie.

Umgesetzte R2-Scheibe: TankAI Web v0.13.0

Status: Worker Runtime implementiert und lokal gegen D1-kompatibles SQLite geprüft.

nutzergebundene Worker-Identitäten mit einmaligem 256-Bit-Token,

nur SHA-256 des Tokens wird dauerhaft gespeichert,

Aktiv-, Draining- und Widerrufszustände,

90-Sekunden-Jobclaims mit Heartbeat-Verlängerung,

maximale Parallelität pro Worker,

automatische Wiederaufnahme und exponentieller Retry-Backoff,

Dead-Letter-Abschluss nach ausgeschöpften Versuchen,

append-only Worker- und Jobereignisse.

Nächster Gate: echtes asynchrones Worker-Deployment und Polling-/Stream-Transport in einer
vollständig gebauten Vinext-Umgebung.

Umgesetzte R3-Scheibe: TankAI Web v0.17.0

Status: Automatischer Suite Runner und stabiles Traffic Routing implementiert.

Baseline- und Kandidaten-Commander-Läufe werden pro Golden-Fall paarweise erzeugt,

persistenter Cursor und Wiederaufnahme über Worker-/Browser-Neustarts,

automatische Resultatbindung und Gate-Auswertung,

stabiler SHA-256-Bucket für Active-/Canary-Routing,

gehashte Route-Receipts ohne Klartext-Routing-ID.

Umgesetzte R3-Scheibe: TankAI Web v0.18.0

Status: Produktiver Deployment Controller implementiert.

TankBench-Releases werden an konkrete Modellprovider gebunden,

produktive Requests nutzen die vom Router ausgewählte Release-Konfiguration,

Request-, Routing- und Response-Hashes ersetzen Klartext-Receipts,

reale Request-Latenz und Fehler fließen in die Canary-Gates,

automatischer Rollout und Rollback bleiben an TankBench gebunden.

Umgesetzte R3-Scheibe: TankAI Web v0.19.0

Status: React Deployment Control Plane, Provider-Fallback und Circuit Breaker implementiert.

geschützte React-Control-Plane mit Live-Metriken und Request-Traces,

Primärprovider plus bis zu drei geordnete Fallbacks,

persistente closed/open/half_open-Circuits,

konfigurierbare Fehlergrenze, Recovery-Zeit und Probe-Erfolge,

atomare manuelle Canary-Prozente ohne Änderung des Promotion-Status,

Rückgabe der Traffic-Steuerung an TankBench,

gehashte Attempt-Receipts und keine Persistenz von Prompt-/Antwortklartext.

Nächster Gate: signierte Deployment-Konfigurationen, unabhängige Telemetriequelle, globale Kostenbudgets pro Release und Multi-Region-Reconciliation für Circuit- und Traffic-Zustände.

Umgesetzte R3-Scheibe: TankAI Web v0.20.0

Status: Reliability & Operations mit Admission Control, SLOs, Alerting, Dead-Letter-Replay und Audit-Export implementiert.

atomare projektgebundene Minuten- und Parallelitätsgrenzen vor jedem produktiven Providerpfad,

persistente In-flight-Leases mit kontrollierter Ablaufbereinigung,

reale SLO-Snapshots aus Deployment-Request-Receipts mit Erfolgsrate und P95-Latenz,

deduplizierte Alerts, Bestätigung, Cooldown und Recovery-Auflösung,

Dead-Letter-Replay ausschließlich als neuer Job und nach Verbrauch einer neuen passenden Tool Execution Lease,

redigierter Audit-Export ohne Prompt-, Antwort- oder Tool-Eingabeklartext,

geschützte React-Operations-Control-Plane mit Richtlinien, Alerts, Replay und Eventstrom.

Nächster Gate: Multi-Region-Admission-Reconciliation, signierte externe Telemetrie, Kosten-SLOs pro Release und zustellbare Alert-Kanäle mit unabhängiger Delivery-Quittierung.

Umgesetzte R2-Scheibe: TankAI Web v0.21.0

Status: Anwendungsseitige Egress-Durchsetzung mit deny-by-default Allowlist implementiert und im
realen Vinext-Produktionsbuild geprüft.

ohne konfigurierte Allowlist wird web.fetch vor dem ersten Request blockiert,

exakte Hosts und explizite Wildcard-Subdomains werden getrennt ausgewertet,

eine ergänzende Denylist hat immer Vorrang,

jeder Redirect wird erneut gegen URL- und Egress-Policy validiert,

das Werkzeugergebnis enthält Policy-Hash, passende Allow-Regel und Zahl revalidierter Redirects,

ungültige Regeln werden verworfen und beide Listen sind auf je 64 Regeln begrenzt,

der zuvor wegen externem 503 fehlende Produktionsbuild des höheren 0.20-Standes wurde repariert
und als 0.21.0 erfolgreich erzeugt.

Nächster Gate: DNS-Auflösung und IP-basierte Blockierung privater, reservierter und
Link-Local-Ziele über einen kontrollierten Resolver oder Egress-Proxy. Bis dahin bleibt allgemeiner
Netzwerkzugriff geschlossen und nur die bewusste Host-Allowlist nutzbar.

Umgesetzte R2-Scheibe: TankAI Web v0.22.0

Status: Mehrquellen-Recherche auf der vorhandenen Tool-Job-Schicht implementiert und im realen
Vinext-Produktionsbuild geprüft.

zwei bis vier ausdrücklich angegebene HTTPS-Quellen pro Recherche,

mindestens zwei unterschiedliche Hosts statt scheinbarer Quellenvielfalt,

jede Quelle verbraucht eine eigene explizite web.fetch-Nutzung und erzeugt einen dauerhaften,
idempotenten Tool-Job samt unveränderlichen Events,

jede Quelle durchläuft unverändert URL-, Egress-, Redirect-, Zeit-, Typ- und Bytegrenzen,

aggregierte Ausgabe enthält nur begrenzte Excerpts, Provenienz-Hash, Abrufstatus und
Prompt-Injection-Signale,

vollständiger, partieller und fehlgeschlagener Ausführungsstatus werden getrennt ausgewiesen,

Quellenbeobachtungen tragen immer unverified-source-observations; Ausführungsabschluss wird
nicht als Faktenbestätigung ausgegeben,

kein Suchanbieter, Provider-Secret oder kostenpflichtiger Dienst wurde aktiviert.

Nächster Gate: kontrollierte Quellenentdeckung über einen freigegebenen Suchanbieter sowie
DNS-/IP-Prüfung über Resolver oder Egress-Proxy. Bis dahin müssen Quellen ausdrücklich angegeben
und ihre Hosts bewusst erlaubt werden.

Umgesetzte R2-Scheibe: TankAI Web v0.23.0

Status: Resumierbares Fortschrittsstreaming für nutzereigene Werkzeugaufträge implementiert und
im realen Vinext-Produktionsbuild geprüft.

authentifizierter SSE-Endpunkt pro Tool-Job,

Eigentumsprüfung über Job-ID und serverseitige Nutzer-ID vor Streameröffnung,

Cursor aus monotoner Jobversion und Event-ID; Last-Event-ID wird bei Wiederverbindung
ausgewertet,

15-Sekunden-Streamingfenster mit 750-Millisekunden-Abfrage, 5-Sekunden-Heartbeat und
kontrollierter Wiederverbindung nach 1,5 Sekunden,

terminale Jobs schließen den Stream unmittelbar,

die Werkzeugoberfläche aktualisiert Status, Fortschritt, Versuch und Version live,

Streamframes enthalten weder Tool-Eingabe noch Tool-Ausgabe, Idempotenzschlüssel oder
Eingabehash,

executionStatusOnly: true und factsVerified: false trennen Ausführungsabschluss weiterhin
ausdrücklich von Faktenverifikation,

ungültige Cursor und fremde Job-IDs erzeugen keinen Datenabfluss.

Nächster Gate: allgemeiner nutzereigener Export- und Löschpfad. Der kontrollierte Resolver oder
Egress-Proxy gegen DNS-Rebinding bleibt als externes Netzwerk-Gate davor weiterhin offen.

Umgesetzte R2-Scheibe: TankAI Web v0.24.0

Status: Vollständiger Nutzerexport, kontrollierte D1-Löschung und anonymisierte
Integritätsbelege implementiert und gegen eine frische D1-kompatible Datenbank geprüft.

55 explizit registrierte nutzerbezogene Datenmengen; ein Test vergleicht das Register gegen
jede reale Tabelle mit user_id sowie die abhängige TankBench-Item-Tabelle,

transaktionaler Export-Snapshot mit Zeilenzahl, SHA-256 je Datenmenge, Manifest- und
Gesamthash,

Redaction flüchtiger Job-Claim-Tokens und gespeicherter Worker-Token-Hashes,

feste Mandantenfilter; fremde Nutzerinhalte fehlen im Export und bleiben bei der Löschung
unverändert,

individuelle Bestätigungsphrase mit 30-Minuten-Gültigkeit und anschließend
24-Stunden-Widerrufsfrist,

kontoweite Aktionssperre während eines aktiven Löschauftrags sowie Stopp bei aktiver Arbeit,

atomare Löschung in referenzsicherer Reihenfolge und anschließende Nullprüfung jeder
registrierten Datenmenge,

anonymisierter Löschbeleg ohne Nutzer-ID, E-Mail oder Inhalte und mit späterer Hashprüfung,

ehrliche Beweisgrenze: Hosting-Logs, Plattformbackups und externe Providerdaten werden nicht
als vom D1-Beleg gelöscht ausgegeben.

Nächster nicht blockierter Gate: CSV-Tabellendokumente mit statischer Struktur-, Größen- und
Injection-Prüfung auf der vorhandenen Projekt-/Tool-Job-Schicht, ohne Formeln oder Code
auszuführen. Kontrollierter Resolver/Egress-Proxy, Binärspeicher und externe
Backup-Löschfortpflanzung bleiben Infrastrukturblocker.

Umgesetzte R2-Scheibe: TankAI Web v0.25.0

Status: Versionierte CSV-Tabellendokumente mit statischer Struktur- und Injection-Prüfung
implementiert und auf bestehende Projekt-/Tool-Job-Rechte aufgesetzt.

Dateityp csv in aktuellen Dokumenten und vollständiger Versionshistorie,

eigener deterministischer Parser ohne Formel-, Makro-, Script- oder Codeausführung,

automatische Wahl zwischen Komma und Semikolon anhand der ersten logischen Zeile,

eindeutige, nicht leere Kopfzeile und exakt gleiche Spaltenzahl in jeder Zeile,

höchstens 500 Datenzeilen, 50 Spalten und 2.000 Zeichen pro Zelle zusätzlich zu den
allgemeinen 20.000-Zeichen-/24.000-Byte-Grenzen,

Blockade von Spreadsheet-Formel-Injection nach führendem Leerraum; reine vorzeichenbehaftete
Zahlen bleiben zulässige Daten,

Steuerzeichen-, Quote-, Leerzeilen- und Strukturfehler werden vor dem D1-Schreibvorgang
abgewiesen,

bestehende Datei- und Versionsdaten bleiben durch Migration 0017_lovely_hawkeye.sql
erhalten; Fremdschlüssel werden erst nach beiden Tabellenumbauten reaktiviert,

project.document.inspect liefert Header, Trennzeichen, Zeilen-/Spaltenzahl,
Quote-/Mehrzeilenmetrik und Injection-Signale mit executableContentRun: false,

API-Körper werden unabhängig von Content-Length begrenzt und unbekannte Felder verworfen,

CSV-Inhalt bleibt im Modelllauf unter UNTRUSTED_PROJECT_CONTEXT_JSON.

Nächster nicht blockierter Gate: deterministische CSV-Spaltenprofile mit Null-/Typstatistik und
begrenzte, receipt-fähige Filter-/Sortieroperationen ohne Formel- oder Codeausführung.
Kontrollierter Resolver/Egress-Proxy, Binärspeicher und externe Backup-Löschfortpflanzung bleiben
Infrastrukturblocker.

Umgesetzte R2-Scheibe: TankAI Web v0.26.0

Status: Deterministische CSV-Spaltenprofile und begrenzte, receipt-fähige Filter- und
Sortieroperationen im bestehenden Projektdateiwerkzeug implementiert.

Null-, Nichtnull- und Eindeutigkeitszahlen je Spalte,

Typzahlen für Boolean, Integer, Number, ISO-Date, ISO-DateTime und Text,

abgeleiteter Einzeltyp beziehungsweise mixed ohne statistische Schätzung,

leere Zellen als dokumentierte Null-Policy; der Text null bleibt Text,

getrimmter NFKC-Textvergleich mit Case-Folding und eindeutig begrenzte numerische Vergleiche,

höchstens fünf Filter und zwei stabile Sortierschlüssel,

höchstens acht Ausgabespalten, zehn Ergebniszeilen und 160 Zeichen je ausgegebener Zelle,

Nullwerte unabhängig von der Sortierrichtung zuletzt und stabile Tie-Breaks über die
ursprüngliche CSV-Zeilennummer,

erneute vollständige Struktur- und Formel-Injection-Prüfung vor jeder Abfrage,

serverseitige Bindung an Nutzer, Projekt, Datei und bestehende Tool-Lease,

Execution Receipt mit Eingabe-, Ausgabe- und Laufzeitbudget,

factsVerified: false trennt die belegte Ausführung von der Wahrheit der Tabellendaten.

Die Operation verändert und dupliziert keine gespeicherten Daten. Deshalb benötigt v0.26.0 keine
neue Persistenztabelle oder Datenmigration; die vorhandene versionierte CSV-Datei bleibt die
einzige Datenquelle.

Nächster nicht blockierter Gate: begrenzte, typgesicherte CSV-Aggregation mit Summe, Minimum,
Maximum und Mittelwert, ohne Formeln oder Code auszuführen. Kontrollierter
Resolver/Egress-Proxy, Binärspeicher und externe Backup-Löschfortpflanzung bleiben
Infrastrukturblocker.

Umgesetzte R1-Scheibe: TankAI Web v0.27.0

Status: Laufzeitgestützte Public-Release-Bereitschaft und externer
Deployment-Verifier implementiert und isoliert geprüft; nicht öffentlich bereitgestellt.

öffentlicher /api/public-readiness-Endpunkt mit getrenntem Runtime-, Datenbank-, Identitäts-,
Provider- und Egress-Zustand,

keine Ausgabe von Secret-Werten oder Nutzerinformationen,

externe Hosting-Zielgruppe und öffentliche Erreichbarkeit bleiben ausdrücklich null, bis DNS,
HTTPS und Audience-Einstellung außerhalb der Anwendung geprüft wurden,

Entfernung der statischen Claims SYSTEM ONLINE und CORE ONLINE aus der öffentlichen
Landingpage,

authentifizierte Arbeitsoberfläche meldet nur noch die tatsächlich aktive Sitzung,

ausführbarer Prüfer für öffentliche DNS-Auflösung, HTTPS-Landingpage, Placeholder-Sperre,
Readiness-API und Auth-Redirect,

strukturiertes DNS-Blocker-Receipt statt behaupteter Live-Veröffentlichung,

zehn neue isolierte Tests bestanden; vollständiger Produktionsbuild blieb durch die nicht
auflösbare Registry-Abhängigkeit zod-validation-error@4.0.2 im internen npm-Proxy blockiert,

die zuvor genannte chatgpt.site-Adresse konnte nicht aufgelöst und damit nicht als öffentlich
live bestätigt werden.

Nächster Gate: einen berechtigten Hosting-Account oder ein bestehendes Deployment-Repository
verbinden, Produktionsbuild und Migrationen dort ausführen, die Audience-Einstellung ausdrücklich
auf öffentlich setzen und anschließend den externen Deployment-Verifier gegen die reale
HTTPS-Adresse vollständig bestehen lassen. Erst danach gilt TankAI Web als öffentlich
bereitgestellt. Die typgesicherte CSV-Aggregation bleibt der nächste nicht blockierte funktionale
Datenwerkzeugschritt.

Umgesetzte R1-Scheibe: TankAI Web v0.28.0

Status: Produktiver Cloudflare-Deploymentpfad implementiert und isoliert geprüft; externe
Veröffentlichung mangels berechtigter Zielkonten nicht ausgeführt.

deterministische, geheimnisfreie Produktionskonfiguration aus validierten Laufzeitwerten,

D1-Bindung und Remote-Migrationen aus dem bestätigten Drizzle-Migrationssatz,

Identity-Salt ausschließlich als Cloudflare Secret und niemals in der generierten Config,

Lint-, Build- und Test-Gates vor jeder externen Änderung,

Worker-Deploy mit optionaler Custom Domain oder verifizierter workers.dev-Adresse,

externe DNS-, HTTPS-, Landingpage-, Readiness- und Auth-Prüfung direkt nach dem Deploy,

permanentes Deployment Receipt mit Quellbaum- und Verification-Hash,

GitHub-Actions-Produktionsworkflow mit geschütztem Environment, serieller Ausführung und
Receipt-Artefakt,

keine automatische Aktivierung von Provider-Secrets.

Historischer Blocker vom 29. Juli 2026: Zu diesem Zeitpunkt waren weder ein berechtigtes
GitHub-Ziel noch die nötigen Cloudflare-Laufzeitwerte in der damaligen Ausführungsumgebung belegt.
Dieser GitHub-Blocker ist überholt: Das aktive Repository Reznap87/TankAICore ist erreichbar,
der verifizierte 1.10.0-Stand wurde über PR #11 nach main integriert und der Cloudflare-Pfad
wurde in GitHub CI einschließlich Typgenerierung, Dry-Run und Produktions-Container erfolgreich
geprüft.

Weiterhin offen bleibt ausschließlich die getrennte Live-Grenze: Ein realer Produktionsdeploy
nach dem Merge darf erst dann als erfolgt gelten, wenn der manuelle DEPLOY-Workflow auf main
ausgeführt wurde und ein neues Deployment Receipt plus externe HTTPS-/Readiness-Prüfung vorliegt.
Der frühere Satz „kein zugängliches Repository“ darf nicht mehr als aktueller Projektblocker
verwendet werden.

Umgesetzte R2-Scheibe: TankAI Web v0.29.0

Status: Typgesicherte, begrenzte CSV-Aggregationen auf der bestehenden Projektdatei- und
Tool-Lease-Schicht implementiert und vollständig gebaut.

Summe, Minimum, Maximum und Mittelwert für bis zu acht eindeutige Spalten-/Operationspaare,

Aggregationen werden nach den vorhandenen, höchstens fünf Filtern auf derselben Datenmenge
berechnet; Sortierung und Seitenausschnitt verändern das Aggregationsergebnis nicht,

ausschließlich global rein numerische oder vollständig leere Spalten; gemischte Spalten werden
vollständig abgewiesen statt teilweise ausgewertet,

leere Zellen werden getrennt gezählt und aus der Berechnung ausgeschlossen,

kompensierte Summierung, feste Ausgabepräzision und Blockade nicht endlicher Ergebnisse,

erneute Struktur- und Formel-Injection-Prüfung vor jeder Abfrage,

unveränderte Nutzer-, Projekt-, Dokument- und Tool-Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben in jeder Ausgabe erhalten.

Die Funktion verändert keine gespeicherten Daten und benötigt deshalb keine neue Migration.
Der öffentliche Deploymentabschluss bleibt extern durch fehlenden berechtigten Hosting-Zugang
blockiert. Nächster nicht blockierter Gate: gruppierte CSV-Aggregationen mit kleiner, fester
Gruppen- und Ausgabebegrenzung oder der kontrollierte DNS-/IP-Resolver, sobald die nötige
Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.30.0

Status: Gefilterte, typgesicherte CSV-Aggregationen können innerhalb fester Grenzen nach
Spalten gruppiert werden und bleiben vollständig nachvollziehbar begrenzt.

höchstens zwei eindeutige Gruppenspalten pro Abfrage,

mindestens eine und höchstens acht bestehende typgesicherte Aggregationen bei Gruppierung,

Gruppierung nach den vorhandenen Filtern und vor Sortierung oder Seitenausschnitt,

normalisierte, groß-/kleinschreibungsunabhängige Gruppenidentität bei Erhalt des ersten
sicheren Anzeigenwerts,

höchstens acht deterministisch geordnete Gruppen in der Ausgabe,

explizite Zähler für Gesamt-, ausgegebene und abgeschnittene Gruppen,

Abweisung überlanger Gruppenschlüssel statt mehrdeutiger gekürzter Identitäten,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion verändert keine gespeicherten Daten und benötigt keine Migration. Der öffentliche
Deploymentabschluss bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert.
Nächster nicht blockierter Gate: typgesicherte CSV-Häufigkeitsverteilungen mit fester Bucket- und
Ausgabebegrenzung oder der kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur
bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.31.0

Status: Typgesicherte CSV-Häufigkeitsverteilungen sind nach Filtern ausführbar und weisen jede
Ausgabebegrenzung vollständig aus.

höchstens drei eindeutige Häufigkeitsspalten pro Abfrage,

ausschließlich global homogene Spaltentypen; gemischte Spalten werden vollständig abgewiesen,

typisierte Buckets für Zahlen, Boolesche Werte, Text, ISO-Datum, ISO-Zeitstempel und Nullwerte,

normalisierte Zahlen- und Textidentität für stabile Zusammenführung gleichwertiger Schreibweisen,

höchstens zehn Buckets pro Spalte, geordnet nach Häufigkeit und anschließend stabilem Typwert,

explizite Zähler für Gesamtwerte, ausgegebene und abgeschnittene Buckets sowie nicht
ausgegebene Zeilen,

Abweisung überlanger Textwerte statt mehrdeutiger gekürzter Buckets,

getrennte Ausführung von gruppierten Aggregationen und Häufigkeitsverteilungen zur Wahrung des
festen 40.000-Byte-Ausgabebudgets,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Der öffentliche Deploymentabschluss
bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert. Nächster nicht blockierter
Gate: numerische CSV-Histogramme mit fester Bucketzahl, expliziten Intervallgrenzen und
Ausgabebegrenzung oder der kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur
bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.32.0

Status: Gefilterte numerische CSV-Werte können innerhalb fester Grenzen als vollständig
ausgewiesene Histogrammintervalle abgefragt werden.

höchstens drei eindeutige Histogrammspalten pro Abfrage,

ausschließlich global homogene numerische Spalten; Text, gemischte und vollständig leere
Spalten werden abgewiesen,

zwischen zwei und zwölf angeforderte Buckets pro Spalte,

deterministische Gleichbreitenintervalle aus Minimum und Maximum der gefilterten Datenmenge,

explizite Unter- und Obergrenzen sowie inklusive/exklusive Grenzsemantik je Bucket,

das Maximum gehört verbindlich zum letzten Intervall,

separate Zähler für passende, numerische und leere Zeilen,

konstante Werte ergeben einen ausdrücklich als degeneriert markierten Einzelbucket,

Histogramme, Häufigkeitsverteilungen und gruppierte Aggregationen werden zur Wahrung des festen
40.000-Byte-Ausgabebudgets getrennt abgefragt,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Der öffentliche Deploymentabschluss
bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert. Nächster nicht blockierter
Gate: begrenzte CSV-Quantile mit expliziter Interpolationsregel oder der kontrollierte
DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.33.0

Status: Gefilterte numerische CSV-Werte können mit einer festen, vollständig ausgewiesenen
Interpolationsregel als Quantile abgefragt werden.

höchstens drei eindeutige Quantilspalten pro Abfrage,

ein bis neun eindeutige Wahrscheinlichkeiten zwischen 0 und 1 je Spalte,

ausschließlich global homogene numerische Spalten; Text, gemischte und vollständig leere
Spalten werden abgewiesen,

verbindliche R7-Interpolation mit Rang (n - 1) × p,

explizite Ausgabe von Wahrscheinlichkeit, Rang, unterem und oberem Index,
Interpolationsgewicht und Quantilwert,

deterministisch aufsteigende Wahrscheinlichkeitsausgabe unabhängig von der Eingabereihenfolge,

separate Zähler für passende, numerische und leere Zeilen,

stabile Berechnung auch für extreme, aber endliche Wertebereiche; nicht endliche Resultate
werden abgewiesen,

Quantile, Histogramme, Häufigkeitsverteilungen und gruppierte Aggregationen werden zur Wahrung
des festen 40.000-Byte-Ausgabebudgets getrennt abgefragt,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Der öffentliche Deploymentabschluss
bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert. Nächster nicht blockierter
Gate: begrenzte numerische CSV-Ausreißererkennung mit expliziter IQR-Regel oder der kontrollierte
DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.34.0

Status: Gefilterte numerische CSV-Werte können mit vollständig ausgewiesenen Tukey-IQR-Grenzen
auf Ausreißer geprüft werden.

höchstens drei eindeutige Ausreißerspalten pro Abfrage,

ausschließlich global homogene numerische Spalten; Text, gemischte und vollständig leere
Spalten werden abgewiesen,

feste R7-Quartile Q1 und Q3 sowie IQR = Q3 - Q1,

verbindliche Tukey-Fences Q1 - 1,5 × IQR und Q3 + 1,5 × IQR,

strikte Grenzsemantik: nur Werte unter beziehungsweise über den Fences sind Ausreißer,

explizite Ausgabe beider Quartile, IQR, Fences und Trefferrichtung,

höchstens 20 deterministisch nach Wert und Quellzeile geordnete Treffer je Spalte,

Gesamt-, Ausgabe- und Trunkierungszähler machen jede Begrenzung sichtbar,

nicht endliche Quartile, IQRs oder Fences werden vollständig abgewiesen,

Ausreißer, Quantile, Histogramme, Häufigkeitsverteilungen und gruppierte Aggregationen werden
zur Wahrung des festen 40.000-Byte-Ausgabebudgets getrennt abgefragt,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Der öffentliche Deploymentabschluss
bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert. Nächster nicht blockierter
Gate: begrenzte numerische CSV-Streuungsstatistik mit expliziter Varianz- und
Standardabweichungsregel oder der kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur
bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.35.0

Status: Gefilterte numerische CSV-Werte können mit ausdrücklich gewähltem Nenner als
Streuungsstatistik abgefragt werden.

höchstens drei eindeutige Streuungsspalten pro Abfrage,

ausschließlich global homogene numerische Spalten; Text, gemischte und vollständig leere
Spalten werden abgewiesen,

verbindliche Auswahl population mit Nenner N oder sample mit Nenner N−1,

Stichprobenvarianz benötigt mindestens zwei numerische Werte,

numerisch stabile Ein-Pass-Berechnung nach Welford,

explizite Ausgabe von Modus, Nenner, Mittelwert, Varianz, Standardabweichung, Minimum, Maximum
und Spannweite,

separate Zähler für passende, numerische und leere Zeilen,

nicht endliche Zwischenergebnisse, Varianzen, Standardabweichungen oder Spannweiten werden
vollständig abgewiesen,

Streuungsstatistik, Ausreißer, Quantile, Histogramme, Häufigkeitsverteilungen und gruppierte
Aggregationen werden zur Wahrung des festen 40.000-Byte-Ausgabebudgets getrennt abgefragt,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Der öffentliche Deploymentabschluss
bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert. Nächster nicht blockierter
Gate: begrenzte numerische CSV-Kovarianz und Korrelation mit expliziter Paar- und Nullwertregel
oder der kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.36.0

Status: Gefilterte numerische CSV-Spaltenpaare können mit vollständiger Paar- und Nullwertregel
als Kovarianz und Pearson-Korrelation abgefragt werden.

höchstens drei geordnete, eindeutige Paare aus jeweils zwei verschiedenen Spalten,

ausschließlich global homogene numerische Spalten; Text, gemischte und vollständig leere
Spalten werden abgewiesen,

paarweiser vollständiger Fallausschluss: nur Zeilen mit beiden Zahlen gehen in die Berechnung ein,

separate Ausgabe passender, vollständiger und wegen mindestens eines Nullwerts ausgeschlossener
Zeilen sowie der Nullzahlen beider Spalten,

verbindliche Auswahl population mit Kovarianznenner N oder sample mit Nenner N−1,

numerisch stabile bivariate Ein-Pass-Berechnung nach Welford,

Pearson-Korrelation wird unabhängig vom Kovarianznenner aus den zentrierten Momenten berechnet,

bei Nullvarianz wird Korrelation ausdrücklich als undefiniert statt als erfundene Zahl ausgegeben,

nicht endliche Zwischen- oder Endergebnisse werden vollständig abgewiesen,

Kovarianz/Korrelation und andere Verteilungs- oder Gruppenausgaben werden zur Wahrung des festen
40.000-Byte-Ausgabebudgets getrennt abgefragt,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Der öffentliche Deploymentabschluss
bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert. Nächster nicht blockierter
Gate: begrenzte einfache lineare CSV-Regression mit expliziter Degenerations- und Residuenregel
oder der kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.37.0

Status: Gefilterte numerische CSV-Spaltenpaare können als begrenzte einfache lineare
OLS-Regression mit expliziter Degenerations- und Residuenregel abgefragt werden.

höchstens drei geordnete, eindeutige Paare aus jeweils zwei verschiedenen Spalten,

ausschließlich global numerische Spalten und paarweiser vollständiger Fallausschluss ohne
Imputation,

verbindliche Gleichung y = intercept + slope × x mit ausgegebenem x-/y-Mittelwert,

Ordinary Least Squares aus numerisch stabilen bivariaten Welford-Momenten,

mindestens zwei vollständige Zahlenpaare und vollständige Sperre bei Nullvarianz der x-Spalte,

R² ist bei Nullvarianz der y-Spalte ausdrücklich undefiniert,

Residuenquadratsumme, Freiheitsgrade n−2, Residuen-MSE und Residualstandardfehler werden
explizit ausgewiesen,

bei fehlenden positiven Residuen-Freiheitsgraden bleiben MSE und Standardfehler ausdrücklich
undefiniert,

höchstens 20 zeilenstabile Residuen je Paar mit Gesamt-, Ausgabe- und Trunkierungszähler,

nicht endliche Zwischen-, Modell- oder Residuenwerte werden vollständig abgewiesen,

Regression und andere Verteilungs-, Beziehungs- oder Gruppenausgaben bleiben zur Wahrung des
40.000-Byte-Ausgabebudgets getrennte Abfragen,

unveränderte Formel-Injection-Sperre sowie Nutzer-, Projekt-, Dokument- und Lease-Bindung,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Der öffentliche Deploymentabschluss
bleibt extern durch fehlenden berechtigten Cloudflare-Zugang blockiert. Nächster nicht blockierter
Gate: begrenzte lineare Regressionsvorhersagen mit expliziter Interpolations-/Extrapolations- und
Unsicherheitsregel oder der kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur
bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.38.0

Status: Begrenzte lineare Regressionsvorhersagen unterscheiden beobachtete Reichweite und
Extrapolation und weisen ihre feste Unsicherheitsregel vollständig aus.

höchstens zehn eindeutige endliche Vorhersage-x-Werte pro Regressionspaar,

beobachtetes x-Minimum und x-Maximum werden als Reichweitengrenzen ausgegeben,

interpolation, extrapolation-low und extrapolation-high sind explizite Ergebniszustände,

Vorhersage bleibt verbindlich intercept + slope × x,

Unsicherheitsmethode ist fest auf residual-standard-error-leverage-1sigma gesetzt,

Standardfehler der mittleren Antwort: s × sqrt(1/n + (x−x̄)²/Sxx),

Standardfehler einer neuen Beobachtung: s × sqrt(1 + 1/n + (x−x̄)²/Sxx),

die Werte werden ausdrücklich nicht als Konfidenz- oder Prognoseintervall ausgegeben,

ohne positive Freiheitsgrade bleiben beide Unsicherheitswerte mit Grund undefiniert,

doppelte, nicht endliche und überzählige Vorhersagewerte werden abgewiesen,

unverändertes 40.000-Byte-Werkzeugbudget sowie Formel-Injection-, Eigentums-, Projekt-,
Dokument- und Lease-Sperren.

Die Funktion ist rein lesend und benötigt keine Migration. Nächster nicht blockierter Gate:
begrenzte Regressionsintervalle mit expliziter Konfidenzstufe und Student-t-Regel oder der
kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.39.0

Status: Begrenzte Regressionsvorhersagen können explizit gewählte, zweiseitige Student-t-
Intervalle für mittlere Antworten und neue Beobachtungen ausgeben.

unterstützte Konfidenzstufen sind fest auf 0.9, 0.95 und 0.99 begrenzt,

eine Konfidenzstufe ist optional, muss aber ausdrücklich angefordert werden,

Intervallanforderungen ohne mindestens einen Vorhersage-x-Wert werden abgewiesen,

zweiseitiger Kritikalwert aus der Student-t-Verteilung mit Residuen-Freiheitsgraden n−2,

numerische Quantilberechnung über regularisierte unvollständige Betafunktion und begrenzte
Bisektion statt einer unvollständigen Nachschlagetabelle,

Konfidenzintervall der mittleren Antwort: ŷ ± t* × SE_mean,

Prognoseintervall einer neuen Beobachtung: ŷ ± t* × SE_prediction,

ohne positive Residuen-Freiheitsgrade bleiben Kritikalwert und beide Intervalle ausdrücklich
mit Grund undefiniert,

Standardfehler, Interpolations-/Extrapolationsstatus und Intervallstatus bleiben getrennte
maschinenlesbare Felder,

unveränderte Grenzen von drei Regressionspaaren, zehn Vorhersagen je Paar und 40.000 Byte sowie
Formel-Injection-, Eigentums-, Projekt-, Dokument- und Lease-Sperren.

Die Funktion ist rein lesend und benötigt keine Migration. Nächster nicht blockierter Gate:
begrenzte Regressionsdiagnostik mit Leverage und studentisierten Residuen oder der kontrollierte
DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.40.0

Status: Begrenzte OLS-Residuen weisen Leverage und intern studentisierte Residuen mit festen
Schwellen- und Undefiniertheitsregeln aus.

Hat-Matrix-Leverage je zurückgegebenem Residuum: hᵢ = 1/n + (xᵢ−x̄)²/Sxx,

feste High-Leverage-Schwelle nach der Regel des doppelten mittleren Leverage: 4/n,

intern studentisiertes Residuum: eᵢ / (s × sqrt(1−hᵢ)),

feste Auffälligkeitsschwelle |rᵢ| > 2, ohne automatische Fakten- oder Ursachenbehauptung,

ohne positive Residuen-Freiheitsgrade, bei Residualstandardfehler null oder bei Leverage eins
bleibt der studentisierte Wert mit maschinenlesbarem Grund undefiniert,

Leverage wird auf den mathematisch zulässigen Bereich [0,1] begrenzt; nicht endliche oder
darüber hinausgehende Werte blockieren die vollständige Abfrage,

unveränderte Grenzen von drei Regressionspaaren, 20 Residuen je Paar und 40.000 Byte sowie
Formel-Injection-, Eigentums-, Projekt-, Dokument- und Lease-Sperren,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Nächster nicht blockierter Gate:
begrenzte Regressions-Einflussdiagnostik mit Cook-Distanz und expliziter Schwellenregel oder der
kontrollierte DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.41.0

Status: Begrenzte OLS-Residuen weisen Cook-Distanz mit fester Einfluss-Schwellenregel aus.

Cook-Distanz für die einfache lineare Regression mit zwei geschätzten Parametern:
Dᵢ = rᵢ² × hᵢ / (2 × (1−hᵢ)),

rᵢ ist das bereits ausgewiesene intern studentisierte Residuum, hᵢ das validierte
Hat-Matrix-Leverage,

feste Einfluss-Schwelle Dᵢ > 4/n; die Ausgabe enthält Methode und konkreten Schwellenwert,

Cook-Distanz bleibt null, wenn das studentisierte Residuum wegen fehlender Freiheitsgrade,
Residualstandardfehler null oder Leverage eins undefiniert ist; der bestehende Grund bleibt
am Residuum sichtbar,

negative, nicht endliche oder überlaufende Einflusswerte blockieren die vollständige Abfrage,

Undefiniertheitsgründe werden nur bei tatsächlich undefinierten Werten ausgegeben, damit die
unveränderte 40.000-Byte-Grenze auch am maximalen Drei-Paar-Test eingehalten wird,

unveränderte Grenzen von drei Regressionspaaren, zehn Vorhersagen und 20 Residuen je Paar sowie
Formel-Injection-, Eigentums-, Projekt-, Dokument- und Lease-Sperren,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Nächster nicht blockierter Gate:
begrenzte Regressionsdiagnostik mit PRESS-Residuen und vorhergesagtem R² oder der kontrollierte
DNS-/IP-Resolver, sobald die nötige Infrastruktur bereitsteht.

Umgesetzte R2-Scheibe: TankAI Web v0.42.0

Status: Begrenzte OLS-Diagnostik berechnet PRESS-Residuen und vorhergesagtes R² mit expliziten
Undefiniertheits- und Ausgaberegeln.

Leave-one-out-PRESS-Residuum je zurückgegebenem Residuum: eᵢ / (1−hᵢ),

PRESS-Quadratsumme wird über alle vollständigen Zahlenpaare berechnet, nicht nur über die
höchstens 20 zurückgegebenen Residuen,

vorhergesagtes Bestimmtheitsmaß: R²_pred = 1 − PRESS/SST, ohne künstliche Begrenzung auf
[0,1], damit schlechte Vorhersagegüte als negativer Wert sichtbar bleibt,

Leverage eins macht PRESS und vorhergesagtes R² ausdrücklich mit Grund unit-leverage
undefiniert; Nullvarianz der Antwort macht nur vorhergesagtes R² mit Grund
zero-response-variance undefiniert,

nicht endliche Residuen, Summen oder Kennzahlen blockieren die vollständige Abfrage,

bei Regressionsabfragen werden zusätzlich zu drei Paaren, zehn Vorhersagen und 20 Residuen
höchstens fünf gewöhnliche Tabellenzeilen ausgegeben; die effektive Grenze steht im Policy-
Objekt und hält das Ergebnis im 40.000-Byte-Werkzeugbudget,

Diagnosewerte lösen keine automatische Ursachen-, Fakten-, Lösch-, Trainings- oder
Modellentscheidung aus,

Formel-Injection-, Eigentums-, Projekt-, Dokument- und Lease-Sperren bleiben unverändert,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Nächster nicht blockierter Gate:
begrenzte extern studentisierte/Deleted-Residual-Diagnostik oder der kontrollierte DNS-/IP-
Resolver, sobald die nötige Infrastruktur bereitsteht.

## Core-Review: begrenzte Werkzeuge, Plan-Gate und Workspace-Ressourcen

Die fünf Follow-up-Befunde werden in einem eigenen main-basierten Änderungsstand
behoben: begrenzte numerische Calculator-Auswertung, korrigierte Textstatistik und
Python-3.12-Mindestversion, ausdrücklich nicht ausführbare ungültige Pläne samt
JSON-/Receipt-Nachweis, begrenzter Runtime-Cache mit geschützten aktiven/wartenden
Zugriffen sowie feste Scrypt-Parameter. Fehlgeschlagene SQLite-Initialisierung
schließt ihre Ressourcen. Die lokale gezielte Prüfung besteht mit 262 Tests;
die Linux-/Container-CI des konkreten PR-Stands bleibt gesondert erforderlich.
Details: [Core follow-up hardening](docs/CORE_FOLLOWUP_HARDENING.md).
Keine Anbieteraktivierung oder Produktionsveröffentlichung durch diese Korrektur.

Umgesetzte R2-Scheibe: TankAI Web v0.43.0

Status: Begrenzte OLS-Diagnostik berechnet extern studentisierte Residuen aus der jeweils ohne
die betrachtete Zeile geschätzten Fehlervarianz.

gelöschte Residuenquadratsumme je Zeile: SSE_(i) = SSE − eᵢ²/(1−hᵢ),

gelöschte Fehlervarianz: s²_(i) = SSE_(i)/(n−3) für die einfache Regression mit zwei
geschätzten Parametern,

extern studentisiertes Residuum: tᵢ = eᵢ/(s_(i) × sqrt(1−hᵢ)),

feste Diagnosegrenze |tᵢ| > 2, ohne automatische Ursachen- oder Faktenbehauptung,

bei Leverage eins, weniger als einem gelöschten Freiheitsgrad oder gelöschtem
Residualstandardfehler null bleibt der Wert mit einem getrennten maschinenlesbaren Grund
undefiniert,

kleine numerische Rundungsreste der gelöschten SSE werden nur innerhalb einer skalierten
Toleranz als null behandelt; echte negative oder nicht endliche Werte blockieren die Abfrage,

die transitive Produktionsbindung nanoid ist nach neuem Advisory von 3.3.17 auf die
gepatchte 3.3.18 angehoben; die Produktionsprüfung enthält danach keine bekannten Funde,

die Berechnung erfolgt für alle vollständigen Paare; weiterhin werden höchstens 20 Residuen je
Paar zurückgegeben,

Regressionsantworten geben keine zusätzlichen gewöhnlichen Tabellenzeilen aus; die effektive
Nullgrenze steht im Policy-Objekt. Drei Paare, zehn Vorhersagen und 20 Residuen je Paar bleiben
dadurch gemeinsam unter dem 40.000-Byte-Werkzeugbudget,

Formel-Injection-, Eigentums-, Projekt-, Dokument- und Lease-Sperren bleiben unverändert,

executableContentRun: false und factsVerified: false bleiben verbindlich.

Die Funktion ist rein lesend und benötigt keine Migration. Nächster nicht blockierter Gate:
begrenzte DFFITS-Einflussdiagnostik mit expliziter Schwellenregel oder der kontrollierte DNS-/IP-
Resolver, sobald die nötige Infrastruktur bereitsteht.

## Entwurfsnachweis: strikt boolescher Befehlsbeleg

`TestExecution.passed` ist nun strikt boolesch. Die Executor-Revalidierung
normalisiert weder Ganzzahlen noch Zeichenketten zu einem Erfolg. Ein
synthetischer Adaptertest erzeugt über Pydantics nicht validierenden
`model_copy(update=...)`-Pfad einen Beleg mit `passed=1` und Exitcode 0 und
verlangt dessen Ablehnung vor Implementierungsbeleg oder Commit. Der bestehende
Erfolgsvertrag `passed=true` plus Exitcode 0 bleibt erhalten; Fehler- und
Timeout-Belege werden nicht eingeschränkt. Dies ist Code-/CI-Evidenz, kein
Produktionslauf oder unabhängiger Modellreview.


Die Executor-Grenze validiert dabei die rohen Receipt-Felder direkt. Sie
serialisiert kein bereits typwidriges Pydantic-Objekt vor der Prüfung; dadurch
bleibt die strikte Ablehnung ohne Serialisierungswarnung erhalten und kann nicht
durch JSON-Normalisierung verändert werden. Der Nachweis bleibt synthetische
Code-/CI-Evidenz und sagt nichts über einen produktiven Workerzustand aus.


## Entwurfsnachweis: strikt ganzzahliger Exitcode

Befehlsbelege akzeptieren als Exitcode nur noch einen echten Integer oder None.
Insbesondere kann ein Adapter den Python-Boolean False nicht mehr über
Integer-Normalisierung als erfolgreichen Exitcode 0 einschleusen. Ein
synthetischer Executor-Test erzeugt genau diesen typwidrigen Beleg über
model_copy(update=...) und verlangt dessen Ablehnung vor Persistenz oder Commit.
Echte ganzzahlige Fehlercodes und fehlende Timeout-Exitcodes bleiben
darstellbar. Dies ist Code-/CI-Evidenz, kein produktiver Worker- oder
unabhängiger Modellreview.


## Entwurfsnachweis: zeitzonengebundener Ausführungszeitpunkt

Executor-Belege müssen an der Adaptergrenze einen echten `datetime` liefern;
das Receipt-Modell akzeptiert nur Zeitpunkte mit explizitem Zeitzonenbezug.
Naive Zeitpunkte und über Pydantics nicht validierenden `model_copy(update=...)`-
Pfad eingeschleuste Zeitstempeltexte werden vor Persistenz oder Commit
abgewiesen. Beim Laden autoritativer JSON-Zustände bleiben ISO-8601-Texte
zulässig, müssen aber zu einem zeitzonengebundenen Zeitpunkt aufgelöst werden.
Dies ist Code-/CI-Evidenz und keine Aussage über einen produktiven Workerzustand.


## Entwurfsnachweis: Ausführungszeitpunkt im beobachteten Aufruffenster

Der zeitzonengebundene Executor-Zeitpunkt muss zusätzlich innerhalb des lokal
beobachteten Aufrufbeginns und -endes liegen. Eine ausdrücklich begrenzte
Uhrtoleranz von fünf Sekunden verhindert Fehlablehnungen durch geringe
Zeitabweichungen; Belege aus ferner Vergangenheit oder Zukunft werden vor
Persistenz und Commit abgewiesen. Zwei synthetische Adaptertests decken beide
Richtungen ab. Dies ist Code-/CI-Evidenz, keine vertrauenswürdige Hardwarezeit,
Remote-Attestierung oder produktive Zeitsynchronisationsprüfung.


## Entwurfsnachweis: kanonischer UTC-Ausführungszeitpunkt

Gültige zeitzonengebundene Ausführungszeitpunkte werden vor Persistenz und
Hashbildung auf UTC kanonisiert. Verschiedene Offsets für denselben Zeitpunkt
erzeugen dadurch denselben serialisierten Receipt-Zeitstempel. Ein synthetischer
Regressionstest belegt die Normalisierung einschließlich JSON-Darstellung. Dies
verbessert die deterministische Code-/CI-Evidenz, begründet aber weder eine
vertrauenswürdige noch eine produktiv synchronisierte Executor-Uhr.


## Entwurfsnachweis: widerspruchsfreier Befehlsausgang

Ergebnisstatus und Exitcode eines Befehlsbelegs sind nun in beide Richtungen
gebunden: Erfolg verlangt Exitcode 0, und Exitcode 0 verlangt `passed=true`.
Echte Fehlerbelege mit einem von null verschiedenen Integer sowie Timeout- und
Executor-Ausnahmebelege ohne Exitcode bleiben darstellbar. Ein synthetischer
Adaptertest schleust über Pydantics nicht validierenden `model_copy(update=...)`-
Pfad `passed=false` bei Exitcode 0 ein und verlangt die Ablehnung vor Persistenz
oder Commit. Dies ist Code-/CI-Evidenz, kein produktiver Worker-Nachweis.


## Entwurfsnachweis: atomare Abschlussprüfung der Worker-Zeitachse

Die vollständige Zeitachsenprüfung läuft nun auch beim erstmaligen Abschluss
eines Worker-Runs innerhalb derselben Zustandstransaktion, nicht erst bei einer
späteren Wiederaufnahme. Jeweils im beobachteten Aufruffenster liegende, über
Phasengrenzen hinweg jedoch rückwärts laufende Executor-Zeitstempel können damit
keinen dauerhaften `complete`-Beleg erzeugen. Ein synthetischer Regressionstest
liefert genau diese einzeln plausiblen, insgesamt ungeordneten Belege und verlangt
die Sperrung des bereits committed Runs ohne gespeicherten Abschlussstatus. Dies
ist Code-/CI-Evidenz; weder eine produktive Host-Uhr noch ein Live-Worker wurde
geprüft.


## Entwurfsnachweis: Befehlsbelege innerhalb ihres Phasenfensters

Die Abschlussprüfung bindet jeden gespeicherten Befehlsbeleg zusätzlich an das
Statusfenster seiner eigenen Phase. Ein einzeln plausibler und global geordneter
Executor-Zeitstempel darf damit nicht nach dem Status liegen, der seine
Implementierungs-, Test-, Review-, Security- oder QA-Phase bereits als beendet
protokolliert. Auch die Untergrenze wird durch den jeweils vorausgehenden
Prepare-, Commit-, Submit-, Review- oder Security-Status festgelegt. Überlebt
die Task-Einreichung einen Abbruch vor ihrem Run-Status, dient der ausdrückliche
Test-Wiederanlaufstatus als Review-Untergrenze. Ein synthetischer frischer Lauf
erzeugt genau einen solchen leicht zukünftigen
Implementierungsbeleg und verlangt die Sperrung ohne gespeicherten
`complete`-Status. Dies ist Code-/CI-Evidenz, keine vertrauenswürdige Host-Uhr,
Remote-Attestierung oder produktive Worker-Prüfung.


## Entwurfsnachweis: revalidierter Host-Diff-Beleg

Der verpflichtende Host-Review `git diff --check` durchläuft nun dieselbe
Adaptergrenze wie Implementierungs-, Test- und konfigurierte Gate-Befehle. Nach
Bindung der kanonischen Befehlsdarstellung werden Ergebnis, Exitcode,
Zusammenfassung und Zeitstempel erneut validiert; der Zeitpunkt muss außerdem im
lokal beobachteten Aufruffenster liegen. Ein synthetischer Workspace-Adapter
liefert ausschließlich für diesen Diff-Check den typwidrigen Wert `passed=1`.
Der Run weist ihn nach dem Implementierungscommit, aber vor Review-Beleg oder
Abschlussstatus ab. Die Host-Prüfung bleibt unverändert außerhalb
job-kontrollierter Container; Review-Richtlinie und Befehlsumfang werden nicht
erweitert. Dies ist Code-/CI-Evidenz, kein produktiver Worker- oder
Reviewer-Nachweis.


## Entwurfsnachweis: revalidierte Post-Merge-Belege

Der verpflichtende Repository-Diff-Check und alle konfigurierten Host- oder
Container-Post-Merge-Tests durchlaufen vor der Persistenz dieselbe Adaptergrenze
wie Worker- und Gate-Befehle. Ergebnis, Exitcode, Zusammenfassung und Zeitstempel
werden nach Bindung des kanonischen Befehls erneut validiert; der Zeitpunkt muss
im lokal beobachteten Aufruffenster liegen. Ein synthetischer Container-Adapter
liefert nur in der Integrationsphase den typwidrigen Wert `passed=1`. Die
Integration setzt das Repository zurück, sperrt den Run und speichert weder den
gefälschten Beleg noch einen Integrations-Teststatus. Dies ist Repository- und
synthetische Testevidenz, kein produktiver Integrations-, Container- oder
Deployment-Nachweis.


## Entwurfsnachweis: Post-Merge-Belege innerhalb ihres Phasenfensters

Die Persistenz von Integrations-Teststatus und Post-Merge-Belegen prüft deren
Zeitachse innerhalb derselben Zustandstransaktion. Jeder Repository- oder
Container-Beleg muss frühestens beim letzten gespeicherten Merge-Status und
spätestens beim neuen Integrations-Teststatus liegen. Ein synthetischer Executor
liefert einen einzeln noch innerhalb der fünfsekündigen Adaptertoleranz liegenden
Zeitstempel eine Mikrosekunde vor dem Phasenbeginn. Die Zustandstransaktion weist
ihn ab, das Repository wird zurückgesetzt und weder Beleg noch Integrations-
Teststatus bleiben gespeichert. Dies ist Repository- und synthetische
Testevidenz, keine vertrauenswürdige Uhr-, Produktionsintegrations- oder
Deployment-Attestierung.


## Entwurfsnachweis: unveränderliche Post-Merge-Belege beim Abschluss

Der atomare Integrationsabschluss verbraucht ausschließlich den Commit und die
Belegliste, die bereits gemeinsam mit dem Integrations-Teststatus gespeichert
wurden. Ein fehlender oder abweichender Phasenstatus, ein anderer
Integrationscommit oder eine ersetzte Belegliste wird auch dann abgewiesen, wenn
alle Ersatzbelege weiterhin Erfolg behaupten. Ein synthetischer Finalizer ändert
nur den kanonischen Befehl eines grünen Belegs. Der Abschluss scheitert, das
Repository wird zurückgesetzt und die zuvor validierte Evidenz bleibt unverändert
zur Prüfung erhalten. Dies ist Zustandsübergangs- und synthetische Testevidenz,
kein produktiver Merge- oder Deployment-Nachweis.


## Entwurfsnachweis: einheitlicher terminaler Integrationszeitpunkt

Der Abschlusszeitpunkt eines integrierten Worker-Runs entspricht nun exakt dem
Erstellungszeitpunkt seines letzten `integrated`-Statusbelegs. Zuvor wurden dafür
zwei unmittelbar aufeinanderfolgende Uhrwerte gespeichert, die sich typischerweise
um wenige Mikrosekunden unterschieden. Ein zuerst fehlschlagender Regressionstest
belegt diese Abweichung und verlangt jetzt Zeitstempelgleichheit. Damit ist der
terminale Status der eindeutige Abschlussbeleg; eine vertrauenswürdige Host-Uhr,
Produktionsintegration oder Remote-Attestierung wird weiterhin nicht behauptet.


## Entwurfsnachweis: einheitlicher terminaler Fehlerzeitpunkt

Fehlgeschlagene und durch eine Richtlinie blockierte Worker-Runs übernehmen ihren
Abschlusszeitpunkt nun exakt aus dem letzten `failed`-Statusbeleg. Zuvor entstanden
auch hier zwei aufeinanderfolgende Uhrwerte mit einer kleinen Abweichung. Je ein
zuerst fehlschlagender Regressionstest für `failed` und `blocked` verlangt jetzt
Zeitstempelgleichheit. Der letzte Fehlerstatus ist damit der eindeutige terminale
Beleg; eine vertrauenswürdige Host-Uhr, Produktionsausführung oder Remote-
Attestierung wird nicht behauptet.


## Entwurfsnachweis: korrekter Abschlusszeitpunkt bei Integrations-Retry

Beim Start einer realen Integration wird der frühere Abschlusszeitpunkt des
Zustands `ready_to_integrate` nun gelöscht, solange der Run aktiv rebased und
geprüft wird. Setzt die Journal-Recovery einen unterbrochenen Versuch sicher
zurück, übernimmt der neue `complete`-Recovery-Status seinen Erstellungszeitpunkt
als neuen Abschlusszeitpunkt. Ein zunächst fehlschlagender Recovery-Test belegt
beide Übergänge. Dies ist Zustandsmaschinen- und synthetische Git-Evidenz, kein
produktiver Merge, keine vertrauenswürdige Uhr und kein Deployment-Nachweis.


## Entwurfsnachweis: gebundener Abschlussbeleg vor Integrationsbeginn

Die Integrationszulassung verlangt nun, dass ein bereiter Worker-Run tatsächlich
durch seinen terminalen Abschlussbeleg gedeckt ist. Aktuelle Phase und letzter
Status müssen `complete` sein; `finished_at` muss exakt dem Erstellungszeitpunkt
dieses Status entsprechen. Synthetische Regressionen verfälschen jeweils Phase,
letzten Status oder Zeitstempel und werden vor der Aktivierung abgewiesen. Dies
ist persistierte Zustands- und synthetische Testevidenz, keine Produktions-
ausführung, Remote-Attestierung oder Deployment-Freigabe.


## Entwurfsnachweis: vollständige Zeitachsenprüfung bei Integrationszulassung

Der Produktions-Integrationspfad prüft innerhalb derselben Zulassungstransaktion
erneut die vollständige gespeicherte Worker-Zeitachse. Ein nach einem gültigen
`complete`-Beleg verfälschter früherer Status kann dadurch keinen Integrationsstart
mehr auslösen. Die Regression behält den terminalen Beleg bei, dupliziert jedoch
eine frühere Sequenznummer; Repository-HEAD und bereiter Run bleiben unverändert.
Dies ist persistierte Zustands- und synthetische Git-Evidenz, keine produktive
Integration, vertrauenswürdige Speicherung oder Remote-Attestierung.


## Entwurfsnachweis: unveränderliche Zeitachsenprüfung bei Integrationszulassung

Die vollständige Zeitachsenprüfung ist nun eine feste Invariante der
Integrationszulassung und kein vom Aufrufer bereitgestellter Callback mehr.
Wiederaufnahme, Worker-Abschluss und Integrationszulassung verwenden denselben
Validator; ein direkter interner Aufrufer kann ihn nicht mehr durch eine
wirkunglose Funktion ersetzen. Die Regression belegte zunächst, dass ein solcher
Callback-Bypass eine beschädigte Statusfolge zuließ. Nun ruft sie die Zulassung
direkt auf und verlangt die atomare Ablehnung bei unverändert bereitem Run. Dies
ist Code- und synthetische Zustandsübergangsevidenz, keine produktive Integration,
vertrauenswürdige Speicherung oder Remote-Attestierung.


## Entwurfsnachweis: unveränderliche Zeitachsenprüfung beim Worker-Abschluss

Auch der Worker-Abschluss erzwingt die gemeinsame Zeitachsenprüfung nun intern.
Seine öffentliche Methode akzeptiert keinen aufrufergesteuerten Zustandsvalidator
mehr. Ein direkter Aufrufer kann daher keine beschädigte Chronologie mit einer
wirkungslosen Funktion versehen und anschließend einen terminalen `complete`-Beleg
speichern. Die Regression reproduzierte zunächst diesen Bypass und verlangt nun die
Ablehnung, bevor Abschlussstatus, Zustand oder Zeitstempel persistiert werden. Dies
ist Code- und synthetische Zustandsübergangsevidenz, keine Produktionsausführung,
vertrauenswürdige Speicherung oder Remote-Attestierung.


## Entwurfsnachweis: unveränderliche Post-Merge-Zeitfensterprüfung

Beim Schreiben eines `integration_test`-Status erzwingt der Orchestrator nun selbst
die Bindung aller Post-Merge-Belege an das gespeicherte Integrationsphasenfenster.
Die generische Aktualisierungsmethode akzeptiert keinen aufrufergesteuerten
Validator mehr. Ein direkter Aufrufer kann dadurch keinen Beleg von vor der
Merge-Phase mit einer wirkungslosen Prüffunktion persistieren. Die Regression
reproduzierte zunächst diesen Bypass und verlangt nun die atomare Ablehnung bei
unverändertem Merge-Status und leerer Integrationsevidenz. Dies ist Code- und
synthetische Zustandsübergangsevidenz, keine produktive Integration oder
vertrauenswürdige Uhr-Attestierung.


## Entwurfsnachweis: erneute Zeitfensterprüfung beim Integrationsabschluss

Unmittelbar vor dem stabilen ProjectState-Übergang prüft der Integrationsabschluss
das gespeicherte Post-Merge-Zeitfenster erneut. Eine bei der Belegpersistenz gültige
Chronologie kann dadurch nicht zwischen Integrations-Testtransaktion und
Abschlusstransaktion verändert werden, während dieselbe grüne Belegliste erhalten
bleibt. Die Regression verschiebt die gespeicherte Merge-Grenze hinter einen
ansonsten unveränderten Erfolgsbeleg und verlangt, dass der integrierende Run sowie
der frühere Projektcommit unverändert bleiben. Dies ist synthetische Zustands-
übergangsevidenz, keine vertrauenswürdige Speicher- oder Uhr-Attestierung.


## Entwurfsnachweis: erneute Phasenfolgenprüfung beim Integrationsabschluss

Der Integrationsabschluss prüft nun zusätzlich die vollständige gespeicherte
Integrationsphasenfolge. Auf den letzten `complete`-Beleg müssen lückenlos ein oder
mehrere `rebase`-Status und danach genau ein `merge`- sowie ein
`integration_test`-Status mit geordneten, zeitzonenbezogenen Zeitstempeln folgen.
Die Regression ersetzt den gespeicherten Integrationsstart durch einen zweiten
`merge`-Status, lässt aber den grünen Beleg und sein gültiges Merge-Zeitfenster
unverändert. Der Abschluss weist diese Chronologie ab, ohne ProjectState
vorzurücken. Dies ist synthetische Zustandsübergangsevidenz, keine produktive
Integration, vertrauenswürdige Speicherung oder Remote-Attestierung.


## Entwurfsnachweis: erneute Task-Bindung beim Integrationsabschluss

Die finale Zustandstransaktion prüft nun erneut, dass der persistierte Task noch
auf exakt den abzuschließenden Worker-Run und dessen geprüften
Implementierungscommit verweist. Zwei Regressionen verändern jeweils eine dieser
Bindungen nach der Speicherung der grünen Integrationstest-Belege; beide werden
abgewiesen, ohne den Projektcommit oder den Run auf `integrated` zu setzen. Dies
ist persistierte Zustands- und synthetische Testevidenz, keine produktive
Integration, vertrauenswürdige Speicherung oder Remote-Attestierung.


## Entwurfsnachweis: erneute Agent-Bindung beim Integrationsabschluss

Der Integrationsabschluss prüft nun außerdem beide Seiten der persistierten
Task-Agent-Zuordnung: Der Task muss weiterhin dem Agenten des Worker-Runs
zugewiesen sein, und dieser Agent muss weiterhin auf denselben Task verweisen.
Zwei synthetische Regressionen hängen jeweils eine Seite nach der Speicherung der
grünen Integrationstest-Belege um. Beide werden abgewiesen, bevor der Agent als
gemergt markiert oder ProjectState vorgerückt wird. Dies ist persistierte Zustands-
und synthetische Testevidenz, keine produktive Identitäts- oder
Speicherattestierung.


## Entwurfsnachweis: erneuter Agent-Status beim Integrationsabschluss

Die finale Zustandstransaktion verlangt nun zusätzlich, dass der implementierende
Agent weiterhin im erwarteten Zustand `waiting_for_review` steht. Eine synthetische
Mutation setzt den Agenten nach den grünen Post-Merge-Belegen auf `rejected`. Der
Abschluss bewahrt diese Ablehnung, den integrierenden Run und den bisherigen
Projektcommit, statt den Agenten wieder als `merged` zu markieren. Dies ist
persistierte Zustands- und synthetische Testevidenz, keine produktive Review-,
Identitäts- oder Speicherattestierung.


## Entwurfsnachweis: erneute Gate-Freigaben beim Integrationsabschluss

Review-Entscheidung, QA-Status und jede erforderliche Security-Freigabe werden nun
in derselben finalen Zustandstransaktion erneut geprüft. Drei synthetische
Mutationen widerrufen jeweils ein Gate nach den grünen Post-Merge-Belegen, während
der Task-Zustand unverändert integrationsbereit bleibt. Alle drei Abschlüsse
werden abgewiesen, ohne den Run zu integrieren oder den Projektcommit
fortzuschreiben. Dies ist persistierte Zustands- und synthetische Testevidenz,
keine unabhängige Review-, produktive Freigabe- oder Speicherattestierung.


## Entwurfsnachweis: erneute Gate-Freigaben vor Integrationsbeginn

Die Integrationszulassung verwendet nun dieselbe zentral definierte Gate-Prüfung
wie Bereitschaftsbildung und finaler Abschluss. Je eine synthetische Mutation
widerruft Review, QA oder eine erforderliche Security-Freigabe nach dem
Abschlussbeleg. Jeder Integrationsbeginn wird abgewiesen; Run, gebundener
Abschlussbeleg und Projektcommit bleiben unverändert. Dies verhindert unnötige
Git-Integrationsarbeit, ist aber weiterhin nur persistierte Zustands- und
synthetische Testevidenz, keine produktive oder unabhängige Review-Attestierung.

Entwurfsnachweis PR #102, 4. November 2026: Beim eigenständigen verschlüsselten
CSV-Backup bleiben `verify` und `restore` jetzt bis zum Erfolgs-Receipt an dieselbe
Quell-Dateiidentität und dasselbe unmittelbare Elternverzeichnis gebunden. Ein
bytegleicher Dateiaustausch nach erfolgreicher AES-GCM-Prüfung sowie ein
POSIX-Symlink-Austausch des Elternpfads auf das unveränderte Verzeichnis werden
fail-closed abgewiesen. Restore prüft diese Bindung zusätzlich vor Erzeugung des
Zielverzeichnisses. Vier synthetische Fälle belegen beide Operationen und beide
Austauschklassen; frühere Pfadvorfahren, Windows-Verzeichnisidentität, Freshness
und Anti-Rollback bleiben getrennte Grenzen. Keine Produktions-, Secret-, Provider-
oder Deploymentänderung.

Entwurfsnachweis PR #102, 3. November 2026: Die eigenständige verschlüsselte
CSV-Sicherung bindet nun neben der exklusiv erzeugten Datei auch ihr unmittelbares
Zielverzeichnis bis zum Erfolgs-Receipt an Gerät und Inode. Der eigenständige
CSV-Restore hält denselben Vertrag für sein neu erzeugtes Zielverzeichnis bis nach
dem abschließenden Datenbank-Read. Ein POSIX-Pfadaustausch gegen einen Symlink auf
das unveränderte Verzeichnis wird in beiden Abläufen fail-closed abgewiesen.
Synthetische Regressionstests belegen diese beiden Austauschfenster; frühere
Pfadvorfahren, Windows-Verzeichnisidentität und produktive Operator-/ACL-Prüfung
bleiben getrennte Grenzen. Keine Produktions-, Secret-, Provider- oder
Deploymentänderung.

Entwurfsnachweis PR #102, 27. Oktober 2026: Die koordinierte lokale Konto-/CSV-
Sicherung weist auf POSIX auch Hardlink-Aliasse der beiden SQLite-Quelldatenbanken
zurück. Gerätekennung, Inode und Linkzahl müssen bis zum Ende jeder Online-
Momentaufnahme stabil bleiben. Die lesenden Snapshot-Verbindungen werden bereits
unter der jeweiligen Schreibbarriere geöffnet, an genau diese Identitäten
gebunden und für die Kopie wiederverwendet; ein nach Sperrübernahme ausgetauschter
Pfad kann deshalb nicht auf eine unreservierte Datenbank umleiten. Damit bleiben
auch pfadgebundene WAL-/SHM-Sidecars bei der reservierten Quelle. Synthetische
Tests decken Aliasse und den Austausch nach Sperrübernahme ab. Auch das neu
erzeugte verschlüsselte
Paket bleibt bis zum bytegenauen Rücklesen an seine exklusiv angelegte
Dateiidentität gebunden; eine Ersetzung verhindert den Erfolgsbeleg. Derselbe
Identitätsvertrag gilt nun auch für die eigenständige CSV-Sicherung: Selbst eine
bytegleiche Ersetzung der exklusiv erzeugten Ausgabedatei erhält keinen
Persistenzbeleg. Auch der eigenständige CSV-Restore bleibt beim Rücklesen an die
exklusiv erzeugte Datenbankidentität gebunden; eine bytegleiche Ersetzung
verhindert den Restore-Erfolgsbeleg. Das abschließende Recovery-Receipt wird
außerdem bytegenau aus der gespeicherten Datei zurückgelesen, bevor der Pending-
Marker entfernt wird; ein beschädigtes Receipt lässt den Restore gesperrt. Der
Restore bindet beide Datenbanken und das Receipt zusätzlich an ihre exklusiv
angelegte Dateiidentität. Diese Identität wird vor und nach jedem bytegenauen
Lesen kontrolliert; die Datenbanken werden nach dem Receipt erneut geprüft. Eine
fehlende, ersetzte, per Hardlink aliasierte oder nachträglich geänderte Datei
verhindert damit den Abschluss und erhält die Sperrmarkierung. Der
Marker selbst bleibt dabei an die exklusiv angelegte Dateiidentität gebunden;
ein fehlender, ersetzter oder per Hardlink aliasierter Marker blockiert den
Abschluss, ohne eine fremde Datei zu entfernen. Der PR bleibt Entwurf; dies ist weder ein
Produktions-Backup-Beleg noch eine Deployment-, Secret- oder Provideränderung.


## Entwurfsnachweis: koordinierter Restore nach Pending-Durability

Der koordinierte Konten-/CSV-Restore bindet seinen Erfolgs-Receipt jetzt auch
nach Entfernung des Pending-Markers und dem abschließenden Verzeichnis-`fsync`
an alle drei exklusiv erzeugten Artefakte. Kontendatenbank,
Dateiauftragsdatenbank und Recovery-Receipt werden danach erneut anhand von
Dateiidentität und exakten Bytes geprüft; ein erneut angelegter Pending-Marker
wird abgewiesen. Ein synthetischer Negativtest ersetzt die Kontendatenbank in
diesem letzten Fenster durch eine bytegleiche andere Datei und verlangt
fail-closed Ablehnung. Dies ist Code-/CI-Evidenz, kein produktiver Restore-,
Writer-Fencing- oder Anti-Rollback-Nachweis.



## Entwurfsnachweis: Identität des Recovery-Zielverzeichnisses

Der koordinierte Restore bindet zusätzlich das exklusiv neu erzeugte
Zielverzeichnis bis zum Erfolgs-Receipt an Gerät und Inode. Vor und nach jeder
Verzeichnis-fsync-Grenze muss der Zielpfad weiterhin genau dieses gewöhnliche
Verzeichnis bezeichnen. Ein POSIX-Test ersetzt den Pfad im letzten
Durability-Fenster durch einen Symlink auf dasselbe Verzeichnis; trotz
unveränderter Datenbank- und Receipt-Dateien wird der Erfolg fail-closed
abgewiesen. Die Verzeichnisidentität wird zusätzlich nach der letzten
Artefaktprüfung unmittelbar vor Rückgabe des Erfolgs-Receipts erneut geprüft.
Ein zweiter POSIX-Test verschiebt den Pfad erst nach dem finalen Receipt-Read
und bestätigt dieselbe fail-closed Ablehnung. Dies ist Code-/CI-Evidenz, kein
produktiver Restore-, Windows-Durability-, ACL- oder Deployment-Nachweis.

## Entwurfsnachweis: Identität des verschlüsselten Recovery-Pakets

Die koordinierten `verify`- und `restore`-Erfolgsbelege bleiben jetzt über das
authentifizierte Lesen hinaus an dieselbe Dateiidentität des verschlüsselten
Recovery-Pakets gebunden. Gerät, Inode, Linkzahl, Größe und
Änderungsmetadaten müssen bis zum Abschluss unverändert bleiben. Ein
bytegleicher Austausch nach erfolgreicher AES-GCM-Prüfung wird fail-closed
abgewiesen; beim Restore bleibt der Pending-Marker bei der maßgeblichen
Vorabschlussprüfung erhalten. Zwei synthetische Negativtests decken Verify und
Restore ab. Dies ist Code-/CI-Evidenz, kein produktiver Recovery-,
Quellverzeichnis-, Freshness-, Anti-Rollback- oder Windows-Hardlink-Nachweis.


## Entwurfsnachweis: Bindung des Paket-Quellverzeichnisses

Verify und Restore binden nun auch das unmittelbare Elternverzeichnis des
verschlüsselten Wiederherstellungspakets bis zum Erfolgs-Receipt an Gerät und
Inode. Es muss währenddessen ein gewöhnliches Verzeichnis bleiben. Ein
synthetischer POSIX-Negativtest ersetzt den Pfad nach authentifizierter
Entschlüsselung durch einen Symlink auf dasselbe unveränderte Verzeichnis und
verlangt für beide Operationen die fail-closed-Ablehnung; beim Restore bleibt
der Pending-Marker bestehen. Frühere Pfadvorfahren, Windows-Verzeichnisidentität,
ACLs, Freshness und Anti-Rollback bleiben separate Grenzen.


## Entwurfsnachweis: Bindung des Backup-Zielverzeichnisses

Das unmittelbare Elternverzeichnis einer neu erzeugten verschlüsselten
Sicherung bleibt von vor der exklusiven Dateierzeugung bis zum Erfolgs-Receipt
an Gerät und Inode gebunden und muss ein gewöhnliches Verzeichnis bleiben. Ein
synthetischer POSIX-Negativtest ersetzt den Pfad nach der validierten
Entschlüsselung der gespeicherten Bytes durch einen Symlink auf dasselbe
unveränderte Verzeichnis und verlangt die fail-closed-Ablehnung des
Backup-Erfolgs. Frühere Pfadvorfahren, Windows-Verzeichnisidentität, ACLs und
produktive Operatorprüfung bleiben separate Grenzen.
