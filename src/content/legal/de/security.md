---
title: "Sicherheit"
description: "Wie Gotha und Luft Ihre Daten im Browser und auf dem Mac schützen, worum Sie sich selbst kümmern und wie Sie Koroleva Lab eine Sicherheitslücke melden."
lead: "Ihre Kopie von Gotha oder Luft gehört nur Ihnen. Im Browser liegt sie hinter Ihrer Anmeldung auf unserem Server, auf dem Mac auf Ihrem eigenen Computer."
short: "Wie Ihre Daten geschützt sind und wie Sie eine Schwachstelle melden."
group: "Trust"
order: 2
updated: "2026-12-31"
---

## Im Browser

- **Eine Kopie für jeden.** Ihre hat einen eigenen Container, eine eigene Datenbank, eigene Dateien und eigene Schlüssel. Keine Kopie bekommt von einer anderen eine Antwort.
- **Eine bewachte Tür.** Jede Anfrage muss zuerst durch die Anmeldung. Ein Passwort hat mindestens 8 Zeichen mit Buchstaben und Ziffern, und wir speichern nur seinen Hashwert. Hinter dem Passwort kann noch ein Code von Ihrem Telefon stehen.
- **Sie erfahren davon.** Wir schreiben Ihnen, wenn sich jemand in einem neuen Browser anmeldet, wenn Ihr Passwort geändert wird und wenn auf das richtige Passwort mehrere falsche Codes folgen.
- **Verschlüsselt.** Ihr Browser und der Server sprechen https miteinander. Das tägliche Backup des Servers ist verschlüsselt, und der Schlüssel dazu liegt an einem anderen Ort.
- **Wann wir sie öffnen.** Nur wenn Sie uns bitten, Ihnen bei etwas darin zu helfen, oder wenn ein Gesetz uns dazu verpflichtet. Was wir sonst von ihr sehen, steht auf der Seite [Datenschutz](/de/privacy/).

## Auf dem Mac

- **Lokal.** Beide Programme antworten nur auf der Adresse Ihres eigenen Computers. Anfragen, die von anderen Websites kommen, lehnen sie ab.
- **Still.** Keines der beiden Programme meldet uns etwas.

## In beiden Fällen

- **Vorsichtig im Netz.** Gotha öffnet nur öffentliche Adressen, nie eine in dem Netzwerk, in dem es läuft, und prüft jede Weiterleitung erneut.
- **Nur lesend.** Luft kann das Konto auf Ihrer Handelsplattform anzeigen und dort keine Order aufgeben. Ein Schlüssel für Binance, mit dem man handeln oder abheben könnte, wird abgelehnt.
- **Getestet.** Bei jeder Änderung laufen automatische Tests, bevor eine Version erscheint.

## Worum Sie sich selbst kümmern

Im Browser:

- Wählen Sie ein Passwort, das Sie nirgendwo sonst verwenden, und richten Sie unter **Konto** den Code von Ihrem Telefon ein. Bewahren Sie die Ersatzcodes auf Papier auf.
- Melden Sie sich ab, wenn auch andere den Computer benutzen. **Konto** zeigt jeden Browser, in dem Sie angemeldet sind.
- Geben Sie jedem Schlüssel, den Sie hinterlegen, ein Ausgabenlimit. Einen gespeicherten Schlüssel zeigen die Programme nicht wieder an.
- Beide Programme legen täglich ein Backup neben den Daten an. Laden Sie ab und zu eine Kopie herunter und bewahren Sie sie so sicher auf wie das Original.

Auf dem Mac:

- Die Daten liegen in gewöhnlichen Dateien, und die Programme verschlüsseln sie bis einschließlich der aktuellen Versionen nicht. Das Passwort eines Profils sperrt das Fenster und verschlüsselt die Dateien ebenfalls nicht. Schalten Sie FileVault ein, die Verschlüsselung Ihrer Festplatte.
- Die Schlüssel für Dienste, die Sie verbinden, liegen in einer Datei neben den Daten. Setzen Sie jedem ein Ausgabenlimit, und geben Sie den Ordner nicht weiter.
- Das tägliche Backup liegt auf derselben Festplatte. Bewahren Sie ein weiteres an einem anderen Ort auf.
- Die Mac-Apps sind bis einschließlich der aktuellen Versionen nicht mit einem Zertifikat von Apple signiert. Nehmen Sie eine Kopie nur von uns an.

## Ein Problem melden

Schreiben Sie an [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Sicherheitsmeldung) mit dem Betreff „Sicherheitsmeldung“. Sagen Sie uns:

- welches Programm in welcher Version betroffen ist oder welche Adresse auf dieser Website;
- was ein Angreifer tun könnte;
- mit welchen Schritten es sich zeigen lässt.

Wir bestätigen, dass Ihre Meldung angekommen ist, sagen Ihnen, wie wir sie einschätzen, und geben Bescheid, wenn das Problem behoben ist. Wenn Sie möchten, nennen wir Sie in den Versionshinweisen. Belohnungen zahlen wir derzeit nicht.

Unsere Angaben für Sicherheitsforscher stehen auch in der [security.txt](/.well-known/security.txt).

## Regeln für die Sicherheitsforschung

Das gilt für korolevalab.com, für die Konten und die Programme im Browser unter seinen Adressen und für die veröffentlichten Versionen der Mac-Apps. GitHub, Cloudflare und andere Dienste, die wir nutzen, haben ihre eigenen Regeln.

Bitte testen Sie nur mit Daten und Konten, die Ihnen gehören. Lesen, ändern oder löschen Sie nichts, was anderen gehört, bremsen Sie weder die Website noch den Server aus und versuchen Sie nicht, Menschen zu täuschen. Geben Sie uns Zeit, das Problem zu beheben, bevor Sie es veröffentlichen.

Wenn Sie in gutem Glauben handeln und sich an diese Regeln halten, gehen wir wegen Ihrer Forschung nicht rechtlich gegen Sie vor.
