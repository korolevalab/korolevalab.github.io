---
title: "Sicherheit"
description: "Wie Gotha und Luft Ihre Daten schützen, was sie Ihnen überlassen und wie Sie Koroleva Lab eine Sicherheitslücke melden."
lead: "Der sicherste Server für Ihre Recherchen ist der, den es nicht gibt. Gotha und Luft laufen auf Ihrem eigenen Computer, und ihre Daten bleiben dort."
short: "Wie Ihre Daten geschützt sind und wie Sie eine Schwachstelle melden."
group: "Trust"
order: 2
updated: "2026-12-28"
---

## Wie die Programme gebaut sind

- **Lokal.** Beide Programme antworten nur auf der Adresse Ihres eigenen Computers. Anfragen, die von anderen Websites kommen, lehnen sie ab.
- **Still.** Keines der beiden Programme meldet uns etwas. Wir haben keine Kopie Ihrer Daten, die man uns stehlen könnte.
- **Vorsichtig im Netz.** Gotha öffnet nur öffentliche Adressen, nie eine in Ihrem eigenen Netzwerk, und prüft jede Weiterleitung erneut.
- **Nur lesend.** Luft kann das Konto auf Ihrer Handelsplattform anzeigen und dort keine Order aufgeben. Ein Schlüssel für Binance, mit dem man handeln oder abheben könnte, wird abgelehnt.
- **Getestet.** Bei jeder Änderung laufen automatische Tests, bevor eine Version erscheint.

## Worum Sie sich selbst kümmern

- Die Daten liegen in gewöhnlichen Dateien, und die Programme verschlüsseln sie bis einschließlich der aktuellen Versionen nicht. Das Passwort eines Profils sperrt das Fenster und verschlüsselt die Dateien ebenfalls nicht. Schalten Sie die Verschlüsselung Ihrer Festplatte ein, etwa FileVault auf dem Mac.
- Die Schlüssel für Dienste, die Sie mit Gotha verbinden, liegen in einer Einstellungsdatei. Einen gespeicherten Schlüssel zeigt Gotha nicht wieder an. Geben Sie jedem Schlüssel ein Ausgabenlimit und geben Sie den Ordner nicht weiter.
- Machen Sie Backups und bewahren Sie sie so sicher auf wie das Original. Seit Version 0.2.0 legen beide Programme täglich selbst eines an, aber auf derselben Festplatte. Bewahren Sie ein weiteres an einem anderen Ort auf.
- Die Mac-Apps sind bis einschließlich der aktuellen Versionen nicht mit einem Zertifikat von Apple signiert. Nehmen Sie eine Kopie nur von uns an.

## Ein Problem melden

Schreiben Sie an [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Sicherheitsmeldung) mit dem Betreff „Sicherheitsmeldung“. Sagen Sie uns:

- welches Programm in welcher Version betroffen ist oder welche Adresse auf dieser Website;
- was ein Angreifer tun könnte;
- mit welchen Schritten es sich zeigen lässt.

Wir bestätigen, dass Ihre Meldung angekommen ist, sagen Ihnen, wie wir sie einschätzen, und geben Bescheid, wenn das Problem behoben ist. Wenn Sie möchten, nennen wir Sie in den Versionshinweisen. Belohnungen zahlen wir derzeit nicht.

Unsere Angaben für Sicherheitsforscher stehen auch in der [security.txt](/.well-known/security.txt).

## Regeln für die Sicherheitsforschung

Das gilt für korolevalab.com und die veröffentlichten Versionen von Gotha und Luft. GitHub, Cloudflare und andere Dienste, die wir nutzen, haben ihre eigenen Regeln.

Bitte testen Sie nur mit Daten und Konten, die Ihnen gehören. Lesen, ändern oder löschen Sie nichts, was anderen gehört, bremsen Sie die Website nicht aus und versuchen Sie nicht, Menschen zu täuschen. Geben Sie uns Zeit, das Problem zu beheben, bevor Sie es veröffentlichen.

Wenn Sie in gutem Glauben handeln und sich an diese Regeln halten, gehen wir wegen Ihrer Forschung nicht rechtlich gegen Sie vor.
