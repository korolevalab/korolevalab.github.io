/** The words of the pages under /gotha/industries/ in German. English (en.ts) sets the shape. */
import type { IndustryWords } from './en';

const de: IndustryWords = {
  shared: {
    lists: 'die Listen der Vereinten Nationen, der USA, der Europäischen Union, Großbritanniens und Kanadas sowie die amerikanische Sammelliste zur Exportkontrolle',
    access: 'Gotha öffnet sich im Browser, und jeder hat eine eigene Kopie. Auf dem Mac läuft es auch als App, mit den Einträgen als Dateien auf diesem Computer. Zugang gibt es auf Anfrage, die <a href="/gotha/demo/">Demo</a> steht allen offen.',
    who: 'Die Sanktionslisten und sieben der acht Luftfahrzeugregister werden vollständig heruntergeladen und in Ihrer eigenen Kopie durchsucht. Ihre Herausgeber erfahren also nichts von Ihrer Frage. Register, die direkt befragt werden, und Suchdienste erhalten den Namen, nach dem Sie suchen. Texte liest das Sprachmodell, das Sie selbst verbinden.',
  },
  ui: {
    reads: 'Was Gotha für Sie liest',
    faq: 'Was man uns fragt',
    method: 'Probieren Sie die Methode selbst aus',
    note: 'Die Lektionen sind auf Englisch.',
    others: 'Andere Schreibtische, dieselben Akten',
    credit: 'Foto des Tankers: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, beschnitten. Startrampe: US National Geospatial-Intelligence Agency. Die Bilder aus dem All enthalten modifizierte Copernicus-Sentinel-Daten 2018, 2021 und 2024.',
  },
  hub: {
    title: 'OSINT nach Branchen: Behörden, Polizei, Banken · Gotha',
    description: 'Wie sechs Branchen OSINT mit Gotha nutzen: Behörden, Verteidigung und nationale Sicherheit, Polizei, Cyber Threat Intelligence, Banken und Versicherungen.',
    h1: 'Sechs Schreibtische, eine Frage',
    lead: 'Wer steht hinter dem Namen? Ein Ministerium fragt, bevor es zahlt, eine Bank, bevor sie Kredit gibt, ein Ermittler, wenn schon alles schiefgegangen ist. Gotha antwortet ihnen allen aus öffentlichen Quellen, und mit Belegen.',
    demo: 'Zur Demo',
    creed: [
      'Alle lesen dieselben Akten, jeder aus einem anderen Grund',
      'Eine Firma mit einem einzigen Geschäftsführer ist am ersten Schreibtisch ein Bieter, am zweiten ein Kreditnehmer und am dritten eine Spur. Alle drei schlagen dasselbe Register auf. Verschieden sind die nächste Frage und die Zeit, die für eine Antwort bleibt.',
      'Deshalb beginnt hier jede Seite mit einem echten Fall. Danach zeigt sie, welche Prüfungen ihn klären, welche Quellen sie lesen und was Sie am Ende weitergeben können.',
    ],
    matrix: {
      title: 'Wer welche Quellen zuerst aufschlägt',
      head: 'Quellen',
      first: 'zuerst geöffnet',
      also: 'auch gelesen',
      rows: [
        'Handelsregister und Eigentümer',
        'Sanktionen und Exportkontrolle',
        'Aufträge, Fördermittel, Lobbyarbeit',
        'Gerichte, Aufsichtsbehörden, Presse',
        'Flugzeuge, Schiffe und Grundbesitz',
        'Domains, E-Mail, Datenlecks',
        'Konten und Beiträge',
        'Fotos und Orte',
      ],
    },
    steps: {
      title: 'An jedem Schreibtisch derselbe Weg',
      items: [
        ['Fragen', 'Ein Name, eine Registernummer, eine Domain, ein Foto, eine E-Mail. Ein einziges Feld nimmt alles entgegen und sagt, was als Nächstes geschieht.'],
        ['Prüfen', 'Zehn Prüfungen laufen nebeneinander: Register, Sanktionen, Gerichte, Presse, Offshore-Leaks. Namensvettern werden aussortiert.'],
        ['Verbinden', 'Eigentümer, Gremien, Adressen, Geld und Familie werden zu einem Netzwerk, auch dort, wo niemand die Verbindung aufgeschrieben hat.'],
        ['Übergeben', 'Ein Bericht mit nummerierten Fakten oder ein Paket mit jeder Seite, auf der sie beruhen. Es öffnet sich ohne Gotha.'],
      ],
    },
    asks: {
      title: 'Was eine Organisation vorher wissen will',
      items: [
        ['Eine eigene Kopie', 'Wer sich anmeldet, hat eine eigene Datenbank, eigene Dateien und eigene Schlüssel, geschützt durch ein Passwort und, wenn Sie möchten, durch einen Code vom Telefon.'],
        ['Im Browser oder auf dem Mac', 'Im Browser ist nichts zu installieren. Auf dem Mac sind die Einträge Dateien auf Ihrem eigenen Computer, und eine einzige Datei bringt sie vom einen zum anderen.'],
        ['Die Listen kommen zu Ihnen', 'Die amtlichen Sanktionslisten werden vollständig heruntergeladen und in Ihrer Kopie verglichen. So erfahren die Herausgeber nicht, für wen Sie sich interessieren.'],
        ['Ihr Sprachmodell', 'Sie verbinden das Modell Ihrer Wahl und bestimmen, was es liest. Register, Sanktionslisten und die regelmäßigen Prüfungen sind kostenlos.'],
        ['Belege inklusive', 'Jeder Fakt hat eine Quelle, eine datierte Kopie und den Wortlaut, auf dem er beruht. Jede Suche steht im Protokoll, auch die, die nichts gefunden hat.'],
        ['Weiter in andere Tools', 'Berichte als PDF, Beweise als ZIP-Datei, Einträge als Tabelle, Netzwerke für Gephi, yEd und Cytoscape.'],
      ],
    },
    ask: 'Welcher Schreibtisch ist Ihrer?',
  },
  pages: {
    government: {
      title: 'OSINT für Behörden und öffentliche Vergabe · Gotha',
      description: 'Bieter, Eigentümer und Interessenkonflikte prüfen, bevor öffentliches Geld fließt: Register, Aufträge, Lobbyarbeit und Sanktionen, mit Belegen für die Prüfer.',
      h1: 'Öffentliches Geld hinterlässt Spuren',
      lead: 'Wer bietet, wem der Bieter gehört und wer auf beiden Seiten des Tisches sitzt. Gotha ist OSINT-Software: Sie liest Handelsregister, Vergaberegister und die Presse und zeichnet die Verbindungen zwischen einem Etat und den Menschen dahinter.',
      demo: 'Verborgene Verbindungen in der Demo',
      scene: {
        title: 'Eine Kartenzahlung, 1.108 Matratzen',
        text: [
          'Im Januar 2025 zahlte eine Stadt im Norden Brasiliens einem Lebensmittelgroßhändler 1,6 Millionen Real per Karte. Für sich genommen sieht die Zeile in der Tabelle des Bundes nach einem Skandal aus.',
          'Der Vertrag steht in einem anderen Register. Es ging um Lebensmittel, Seife und Bettzeug für Familien nach schwerem Regen. Jede Akte kennt einen Teil, und erst zusammen erzählen sie die Geschichte.',
        ],
        go: 'Der Zahlung Schritt für Schritt folgen',
        photos: [
          {
            label: 'São Miguel do Guamá, Brasilien, 18. Juli 2024',
            bar: '2 km',
            alt: 'Ein Satellitenbild: eine Stadt mit roten Dächern an einem braunen Fluss, der sich durch dunkelgrünen Wald windet',
          },
        ],
        papers: [
          {
            label: 'Der Vertrag: Lebensmittelpakete, Putz- und Hygienesets und Bettzeug für Familien, die der schwere Regen getroffen hat',
            alt: 'Die erste Klausel eines Vertrags auf Portugiesisch. Sie nennt Lebensmittelpakete, Putzsets, Hygienesets und Bettzeug für Familien in der Stadt, die von schwerem Regen betroffen sind.',
          },
          {
            label: 'Seine zweite Seite: 1.108 Matratzen zu je 415 Real',
            alt: 'Fünf Zeilen einer Liste in Schreibmaschinenschrift: Matratzen, Decken, Kissenbezüge, Laken und Kissen mit Mengen und Preisen',
          },
        ],
        line: [
          ['29. November 2024', 'Die Ausschreibung rechnet mit 2.484.967 Real'],
          ['3. Januar 2025', 'Im Vertrag stehen 1.896.054'],
          ['17. Januar 2025', 'Die Karte zahlt 1.593.082'],
          ['302.972 Real', 'Die Lücke zwischen den beiden letzten Beträgen, und die nächste Frage'],
        ],
        credit: 'Enthält modifizierte Copernicus-Sentinel-Daten 2024. Dokumente: Portal da Transparência und PNCP, das brasilianische Register der öffentlichen Aufträge.',
      },
      creed: [
        'Auf dem Papier ist eine abgekartete Vergabe makellos',
        'Drei Angebote, drei Briefköpfe, drei Unterschriften. In der Mappe ist alles in Ordnung, denn sie wurde zum Vorzeigen gemacht. Was sie verrät, steht anderswo: in einem Handelsregister zwei Länder weiter, in einer alten Liste von Geschäftsführern, in einer Hochzeitsanzeige.',
        'Gotha bringt diese Orte an einen Tisch, solange sich der Vertrag noch stoppen lässt. Zu jeder Verbindung zeigt es, wo sie geschrieben steht. So kann man dem Bieter die Frage laut stellen.',
      ],
      uses: {
        title: 'Vom ersten Angebot bis zur letzten Prüfung',
        items: [
          ['Bieter vor dem Zuschlag', 'Eigentümer, Gremien, Gerichte, Sanktionen und Presse zu jedem Bieter, in einem eigenen Bericht.'],
          ['Angebote, die sich kennen', 'Derselbe Geschäftsführer, dieselbe Adresse, Telefonnummer oder dasselbe Konto in zwei Angeboten, die nichts gemeinsam haben sollten.'],
          ['Interessenkonflikte', 'Gremien, Beteiligungen, Geschenke und familiäre Verbindungen derer, die entscheiden, jeweils mit Quelle.'],
          ['Fördermittel und Aufträge', 'Was ein Empfänger schon bekommen hat: Aufträge und Fördermittel des Bundes in den USA seit 2007, Ausschreibungen in der EU, Aufträge in Großbritannien.'],
          ['Vermögenserklärungen', 'Flugzeuge, Schiffe und Grundbesitz einer Person und der Firmen, die sie an ihrer Stelle halten.'],
          ['Die Akte für die Prüfer', 'Jeder Fakt mit seinem Zitat, der gespeicherten Seite und dem Tag, in einem Paket, das sich ohne Gotha öffnet.'],
        ],
      },
      detail: {
        title: '89.054 Firmen hinter einer Tür',
        text: [
          'Zwei Bieter mit dieser Adresse haben vielleicht nichts gemeinsam als einen Briefkasten. Zwei Bieter, die sich eine Scheune in Devon teilen, haben einiges zu erklären.',
          'Gotha vergleicht Geschäftsführer, Adressen, Konten und Zertifikate aller, die an einer Ausschreibung beteiligt sind, und eine seltene Gemeinsamkeit wiegt mehr als eine häufige. Was am Ende oben steht, ist eine Frage an den Bieter wert.',
        ],
        go: 'Wie Gotha verborgene Verbindungen findet',
        exhibits: [
          { label: 'Shelton Street, London', alt: 'Das dunkelviolette Erdgeschoss eines Backsteinhauses in einer engen Straße, mit einer schwarzen Tür' },
          {
            label: 'Aktive Firmen in der Shelton Street 71 bis 75, 31. Dezember 2026',
            alt: 'Eine Suche im britischen Register: 89.054 Treffer. Nur 10.000 Treffer können angezeigt werden.',
          },
          {
            label: 'GOV.UK, 24. September 2026',
            alt: 'Eine Pressemitteilung auf Englisch: Sieben miteinander verbundene Firmen nach einer Untersuchung des Insolvency Service mit dem Companies House geschlossen. Die Firmen schienen nichts miteinander zu tun zu haben, bis eine gemeinsame Untersuchung bei ihnen ähnliche Bedenken zum Geschäftsgebaren aufdeckte.',
          },
        ],
        credit: 'Foto: Maggie Jones, gemeinfrei, beschnitten. Das Haus mit den Firmen steht am anderen Ende der Straße. Register: Companies House. Pressemitteilung: <a href="https://www.gov.uk/government/news/seven-linked-companies-shut-down-after-insolvency-service-investigation-with-companies-house">GOV.UK</a>, Open Government Licence v3.0.',
      },
      shot: {
        title: 'Dann legen Sie die Erklärung neben die Karte',
        text: [
          'In unserem Beispiel gibt ein Vizeminister eine Wohnung von 84 Quadratmetern an. Das französische Grundbuch kennt eine Villa am Meer, gekauft von einer Firma für 18,4 Millionen Euro.',
          'Hinter der Firma steht eine Holding auf den Britischen Jungferninseln und hinter der Holding seine Tochter, eine Studentin. Jeder Schritt hat seine Quelle, und das Grundstück ist auf einem echten Luftbild eingezeichnet.',
        ],
        alt: 'Die Seite Property in Gotha: eine Villa am Meer auf einem Luftbild mit dem Umriss ihres Grundstücks, daneben die Kette der Eigentümer von einer Firma über eine Holding bis zur Tochter eines Vizeministers',
        go: 'Die ganze Geschichte, Fund für Fund',
      },
      questions: {
        title: 'Fragen für den Tag vor der Unterschrift',
        items: [
          'Welche zwei Bieter teilen sich eine Adresse?',
          'Wer saß im Vorstand, bevor der Name geändert wurde?',
          'Wer hat das Land gekauft, bevor die Straße angekündigt wurde?',
          'Wer bekam beim letzten Mal den Zuschlag, und wer ging leer aus?',
        ],
      },
      desks: {
        title: 'Wer damit arbeitet',
        items: [
          ['Vergabestelle', 'Prüft jeden Bieter, solange die Ausschreibung noch läuft.'],
          ['Rechnungsprüfung', 'Geht von einer Zeile im Haushalt zurück bis zum letzten Eigentümer.'],
          ['Korruptions\u00adprävention', 'Hält eine Erklärung gegen die Register für Firmen, Grundbesitz und Flugzeuge.'],
          ['Förderung', 'Sieht sich einen Empfänger vor der ersten Auszahlung an und erfährt, wenn sich etwas ändert.'],
        ],
      },
      sources: [
        ['Aufträge', 'USAspending, TED für die Europäische Union, Contracts Finder für Großbritannien, SECOP II für Kolumbien.'],
        ['Firmen', 'Register aus 20 Ländern und Gebieten und der weltweite LEI-Index. <a href="/gotha/sources/">Alle, nach Ländern</a>.'],
        ['Einfluss', 'Lobbymeldungen und Wahlkampfspenden in den USA, Geschenke an Mitglieder des britischen Unterhauses und LittleSis.'],
        ['Besitz', 'Acht Luftfahrzeugregister, Schiffe in Kanada, Kaufurkunden aus New York, Grundsteuerlisten amerikanischer Bundesstaaten, der Grundbesitz von Unternehmen in Frankreich.'],
        ['Warnungen', 'Sanktionslisten, US-Gerichte und Aufsichtsbehörden, Offshore-Leaks und die Presse in der Sprache des Landes.'],
      ],
      faq: [
        ['Wie findet Gotha Verbindungen zwischen Bietern?', 'Legen Sie die Bieter als Firmen an und lassen Sie Gotha ihre Register, ihre Websites und die Presse lesen. Danach vergleicht es Geschäftsführer, Adressen, Telefonnummern, Konten und Zertifikate und führt jedes Paar, das etwas gemeinsam hat, unter <a href="/gotha/docs/hidden-links/">Hidden links</a> (verborgene Verbindungen) auf, mit Gewicht und Quelle. Eine seltene Gemeinsamkeit wiegt mehr als eine häufige.'],
        ['Welche Länder deckt es ab?', 'Handelsregister aus 20 Ländern und Gebieten, von Großbritannien, Frankreich und Norwegen bis Brasilien, Singapur und Taiwan, dazu den LEI-Index für die ganze Welt. Die Presse wird in der Sprache des Landes durchsucht. Auf der Seite <a href="/gotha/sources/">Register</a> steht, was jedes von ihnen veröffentlicht.'],
        ['Lassen sich auch Amtsträger prüfen?', 'Ja. Gotha trägt Ämter, Firmen, Beteiligungen, Geschenke und Immobilien zusammen und folgt dem <a href="/gotha/docs/influence/">Einfluss</a> rund um eine Person. Mit einem Schlüssel für OpenSanctions sagt es auch, wer als politisch exponiert gilt.'],
        ['Hält das Ergebnis einer Prüfung stand?', 'Jeder Fakt trägt seine Quelle, eine datierte Kopie der Seite und den Wortlaut, auf dem er beruht. Die Liste der Suchen zeigt auch, wo nichts gefunden wurde. Ein Prüfer kann der Arbeit folgen, ohne den zu fragen, der sie gemacht hat.'],
        ['Was braucht man für den Anfang?', 'Den Namen einer Firma oder ihre Nummer. {access}'],
      ],
      ask: 'Welche Ausschreibung würden Sie zuerst aufschlagen?',
    },
    defence: {
      title: 'OSINT für Verteidigung und nationale Sicherheit · Gotha',
      description: 'OSINT-Software für Verteidigung und Sicherheit: wem ein Lieferant gehört, Exportkontrolle, Sanktionen, Flugzeuge und Einfluss von außen, alles protokolliert.',
      h1: 'Der vierte Name hinter dem Lieferanten',
      lead: 'Das Teil kommt aus einem befreundeten Land. Das Geld dahinter kommt vielleicht aus einem anderen. Gotha folgt Lieferanten, Eigentümern und Flugzeugen über Grenzen hinweg und gleicht jeden Namen auf dem Weg mit Sanktions- und Exportkontrolllisten ab.',
      demo: 'Netzwerk in der Demo öffnen',
      scene: {
        title: 'Ein britischer Chip, ein Eigentümer in Shanghai',
        text: [
          'Nexperia macht kleine, billige Chips, für Kaffeemaschinen und für Autos. Als sie im Herbst 2025 ausblieben, hielt Honda ein Werk in Mexiko an.',
          'Einige von ihnen beginnen ihr Leben in der Nähe von Manchester. Wer kontrolliert die Firma dort? Niemand, sagt das britische Register. Ein Gericht in Amsterdam und ein Geschäftsbericht auf Chinesisch haben eine längere Antwort.',
        ],
        go: 'Dem Eigentümer Schritt für Schritt folgen',
        photos: [
          {
            label: 'Der Chip, in einer Kaffeemaschine',
            alt: 'Eine grüne Platine mit Drucktasten und kleinen schwarzen Chips. In weißen Buchstaben steht darauf Espresso, On/Off, Aroma und Steam-Water, also Dampf und Wasser.',
          },
          { label: 'Nijmegen', alt: 'Ein dunkler Büroturm mit einem leichten Knick in der Mitte unter blauem Himmel' },
          { label: 'Hongkong', alt: 'Ein sehr hoher Büroturm mit goldener Spitze über einer dunstigen Hafenstadt' },
        ],
        papers: [
          {
            label: 'Das Companies House über Nexperia UK, 31. Dezember 2026',
            alt: 'Ein Eintrag im britischen Register, auf Englisch: Die Gesellschaft weiß oder hat hinreichenden Grund zu der Annahme, dass es zu ihr keine eintragungspflichtige Person und keine eintragungspflichtige juristische Person gibt.',
          },
          {
            label: 'Berufungsgericht Amsterdam, Oktober 2025: Yuching ist alleinige Gesellschafterin der Nexperia Holding, und Wingtech hält Yuching',
            alt: 'Ein Absatz einer Entscheidung auf Niederländisch. Markiert sind die Stellen, nach denen Yuching die alleinige Gesellschafterin der Nexperia Holding ist und Wingtech mittelbar alle Anteile an Yuching hält.',
          },
        ],
        line: [
          ['Hazel Grove', 'Nexperia UK Ltd. Im Register steht kein Eigentümer'],
          ['Nijmegen', 'Nexperia B.V. und darüber die Nexperia Holding'],
          ['Hongkong', 'Yuching Holding Ltd. Im Oktober 2025 übertrug ein Gericht ihre Stimmrechte einem Verwalter'],
          ['Shanghai', 'Wingtech Technology, im Dezember 2024 <a href="https://www.nexperia.com/about/news-events/press-releases/Nexperia-s-response-on-announcement-of-US-Government-regarding-Wingtech">auf die Entity List der USA gesetzt</a>'],
        ],
        credit: 'Fotos, alle beschnitten, unsere Fassungen unter denselben Lizenzen: Raimond Spekking, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; Michielverbeek, CC BY-SA 4.0; Baycrest, <a href="https://creativecommons.org/licenses/by-sa/2.5/">CC BY-SA 2.5</a>. Markierungen von uns.',
      },
      creed: [
        'Niemand liefert unter dem Namen, der auf der Liste steht',
        'Eine gelistete Firma weiß, dass ihr Name verbrannt ist. Also kommt die Bestellung von einem jungen Handelshaus, die Zahlung aus einem Drittland und die Unterschrift von einem Geschäftsführer, von dem noch niemand gehört hat. Für sich genommen kommt jeder Schritt durch.',
        'Manches lässt sich schwerer ändern: ein Eigentümer, die Seriennummer eines Flugzeugs, das Zertifikat einer Website, die wenigen Leute, die von Vorstand zu Vorstand ziehen. Dort sieht Gotha hin.',
      ],
      uses: {
        title: 'Vom Ersatzteil bis zum Rollfeld',
        items: [
          ['Lieferketten', 'Wem der Lieferant gehört, wem dessen Eigentümer gehört und ob einer von ihnen auf einer Liste steht. Der Reihe nach abgefragt, über Grenzen hinweg.'],
          ['Exportkontrolle', 'Endverwender und Zwischenhändler im Abgleich mit den US-Exportkontrolllisten und den Sanktionslisten von fünf Herausgebern, jeden Tag aufs Neue.'],
          ['Einfluss aus dem Ausland', 'Lobbyarbeit, Spenden, Geschenke, Sitze in Gremien: wer zahlt, wer spricht und was die beiden verbindet.'],
          ['Flugzeuge', 'Acht Register nebeneinander. Ein neues Kennzeichen verbirgt keine alte Maschine.'],
          ['Wo ein Bild entstand', 'Ein Schatten, die Sonnenhöhe und eine Satellitenkarte machen aus einem Foto einen Ort im Gelände.'],
          ['Die eigene Seite des Zauns', 'Was die Websites und die E-Mails eines Auftragnehmers jedem zeigen, der hinsieht.'],
        ],
      },
      detail: {
        title: 'Eine verbrannte Startrampe ohne Datum',
        text: [
          'Im August 2019 veröffentlichte ein amerikanischer Präsident dieses Bild einer Startrampe im Iran. Wann es entstanden war, sagte er nicht. Der Schatten eines Mastes sagt es: zwischen 09:35 und 10:00 Uhr Weltzeit. In jenen Tagen stand ein Satellit ein einziges Mal an der richtigen Stelle, am 29. August um 09:44 Uhr.',
          'In Gotha braucht ein Schatten drei Klicks: Spitze, Fuß und Ende. Geben Sie Ort und Tag dazu, und Gotha sagt, zu welchen Uhrzeiten die Sonne so hoch stand. War das nie der Fall, stimmt der Tag nicht oder der Ort.',
        ],
        go: 'Ort und Zeit aus einem Schatten',
        exhibits: [
          {
            alt: 'Eine runde Startrampe in der Wüste, von oben gesehen. Ein Teil ist schwarz verbrannt, englische Beschriftungen zeigen auf beschädigte Fahrzeuge und einen beschädigten Turm, und dünne Masten werfen Schatten.',
          },
        ],
        credit: 'US National Geospatial-Intelligence Agency, gemeinfrei. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Wie die Uhrzeit gefunden wurde</a>.',
      },
      shot: {
        title: 'Dieselben Firmen auf einer Karte',
        text: [
          'Die Firmen einer Untersuchung, jede an ihrem Ort, auf Satellitenbildern. Eine Häufung in einer einzigen Kleinstadt sagt etwas, das keine Tabelle gesagt hätte.',
          'Ein Klick auf einen Namen öffnet den Eintrag. Für Personen gibt es eine eigene Karte.',
        ],
        alt: 'Die Seite Map in Gotha: acht Firmen einer Untersuchung an ihren Orten in Nord- und Südamerika und Europa, auf Satellitenbildern, mit einer Liste neben der Karte',
        go: 'Die Karte in der Demo öffnen',
      },
      questions: {
        title: 'Fragen, die in keine Suchmaschine passen',
        items: [
          'Wem gehört das einzige Werk, das dieses Teil herstellt?',
          'Welcher Vorstand verbindet diese beiden Lieferanten?',
          'Unter welcher Flagge flog dieses Flugzeug früher?',
          'Wer hat das Institut bezahlt, das den Bericht schrieb?',
        ],
      },
      desks: {
        title: 'Wer damit arbeitet',
        items: [
          ['Sicherheit der Lieferkette', 'Kennt die Eigentümer eines Lieferanten vor dem Vertrag und erfährt, wenn sie wechseln.'],
          ['Exportkontrolle', 'Prüft den Endverwender und die Firma dazwischen.'],
          ['Einfluss aus dem Ausland', 'Folgt Geld und Posten von einer Stiftung bis zu ihren Spendern.'],
          ['OSINT-Analyse', 'Macht aus einem Namen, einem Bild oder einem Kennzeichen eine Akte, die andere nachprüfen können.'],
        ],
      },
      sources: [
        ['Listen', 'Sanktionen der UN, der USA, der EU, Großbritanniens und Kanadas und die Consolidated Screening List der USA für die Exportkontrolle.'],
        ['Firmen', 'Register aus 20 Ländern und Gebieten und der LEI-Index mit Mutter- und Tochtergesellschaften. <a href="/gotha/sources/">Nach Ländern</a>.'],
        ['Flugzeuge und Schiffe', 'Acht Luftfahrzeugregister, die Schiffe Kanadas und die Schiffe auf den amerikanischen und britischen Sanktionslisten.'],
        ['Einfluss', 'Lobbymeldungen und Wahlkampfspenden in den USA, das Interessenregister des britischen Unterhauses, LittleSis.'],
        ['Gelände', 'Satellitenkarten der Welt, der Sonnenstand für jeden Ort und jede Minute und die Schrift auf einem Bild.'],
      ],
      faq: [
        ['Wer erfährt, welche Namen wir uns ansehen?', '{who}'],
        ['Welche Listen werden geprüft, und wie oft?', 'Sechs: {lists}. Die Sammelliste vereint Listen des Handels- und des Außenministeriums der USA, etwa die Entity List. Gotha gleicht jeden Eintrag einmal am Tag mit allen sechs ab.'],
        ['Wie weit folgt Gotha den Eigentümern?', 'Die Eigentümer hinter einer Firma werden der Reihe nach abgefragt, bis zu drei Schritte weit, überall dort, wo ein Register sie veröffentlicht. Der LEI-Index ergänzt weltweit Mutter- und Tochtergesellschaften. Danach geht es von jedem Namen mit einem Klick weiter, wie in der Lektion darüber, <a href="/gotha/courses/how-to-follow-a-company-owner-abroad/">wie man einem Eigentümer ins Ausland folgt</a>.'],
        ['Können wir mit den Ergebnissen in anderen Tools arbeiten?', 'Ja. Einträge und Verbindungen gibt es als Tabellendatei, als einfache CSV-Tabellen oder als Graph für Gephi, yEd und Cytoscape. Mehr dazu unter <a href="/gotha/docs/export-people-and-networks/">Export</a>.'],
        ['Wo läuft Gotha?', '{access}'],
      ],
      ask: 'Welchen Lieferanten kennen Sie nur dem Namen nach?',
    },
    police: {
      title: 'OSINT-Software für Polizei und Ermittler · Gotha',
      description: 'OSINT für Polizei und Ermittler: Personen, Firmen, Konten, Fotos und Krypto-Wallets auf einer Zeitachse, mit gespeicherten Seiten, Prüfsummen und Suchprotokoll.',
      h1: 'Der Fall steht im Kalender',
      lead: 'Eine Website, nachts registriert. Eine Firma mit einem einzigen Geschäftsführer. Ein Schiff, das seinen Namen wechselt. Jedes davon steht in einem anderen Register. Gotha legt alles auf eine Zeitachse und bewahrt zu jedem Punkt den Beleg auf.',
      demo: 'Ermittlung in der Demo ansehen',
      scene: {
        title: 'Fünf Namen, eine Nummer',
        text: [
          'Im Januar 2026 stoppte die französische Marine einen Tanker zwischen Spanien und Marokko. Die Anordnung, die jeden 500 Meter von ihm fernhält, sagt nirgends, wie er heißt. Sie nennt seine Nummer.',
          'Namen, Flaggen und Eigentümer wechseln. Die Nummer bleibt von der Werft bis zum Schrottplatz, und jeder Wechsel hat ein Datum, das jemand aufgeschrieben hat.',
        ],
        go: 'Dem Schiff Schritt für Schritt folgen',
        photos: [
          {
            label: 'Rotterdam, 8. Februar 2018',
            alt: 'Ein großer blau-weißer Tanker von hinten an einem Anleger, am Heck der Name HS Tosca. Neben ihm liegt ein kleiner Lastkahn, am anderen Ufer stehen Kräne.',
          },
        ],
        papers: [
          {
            label: 'Anordnung des französischen Seepräfekten für das Mittelmeer, 23. Januar 2026',
            alt: 'Artikel 1 einer französischen Anordnung. Schifffahrt, Ankern, Tauchen und Baden sind im Umkreis von 500 Metern um das Schiff mit der Nummer IMO 9288851 verboten. Die Nummer ist markiert.',
          },
          {
            label: 'Dieselbe Nummer an seinem Heck, acht Jahre zuvor',
            alt: 'Das blaue Heck eines Tankers mit drei Zeilen in weißer Schrift: HS Tosca, Valletta, IMO 9288851',
          },
        ],
        line: [
          ['Oktober 2004', 'HS Tosca, später unter der Flagge Maltas'],
          ['Dezember 2018', 'Carlton, Marshallinseln'],
          ['Juli 2022', 'Carl. Liberia, Gabun, Barbados'],
          ['April 2025', 'Grinch. Komoren, eine zweifelhafte Flagge'],
          ['Mai 2026', 'Transformer, Russland'],
        ],
        credit: 'Foto: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, beschnitten, unsere Fassung unter derselben Lizenz. Namen und Flaggen: VesselFinder. Markierungen von uns.',
      },
      creed: [
        'Menschen vergessen. Register merken sich das Datum',
        'Ein Zeuge erinnert sich, dass es im Frühjahr war. Das Domain-Register weiß, dass es der zweite März war. Ein Verdächtiger hat von der Firma nie gehört. Im Handelsregister steht er elf Wochen lang als ihr Geschäftsführer.',
        'Vieles an einem Fall liegt heute offen da, verstreut über Hunderte Websites, die nichts voneinander wissen. Gotha sammelt es, datiert es und bringt es in eine Reihenfolge, und Ereignisse, die niemand verbunden hatte, stehen nebeneinander.',
      ],
      uses: {
        title: 'Von einem Namen zur Akte für das Gericht',
        items: [
          ['Konten', 'Ein Benutzername auf mehr als 80 Websites und zwei Profile nebeneinander: ein Inhaber oder zwei?'],
          ['Betrug und Briefkastenfirmen', 'Firmen, die sich einen Geschäftsführer, eine Adresse, eine Telefonnummer oder ein Zertifikat teilen, obwohl es niemand aufgeschrieben hat.'],
          ['Krypto-Wallets', 'Eine Adresse bei Bitcoin, Ethereum oder TRON: was darauf liegt, wann sie benutzt wurde und ob die OFAC ihren Inhaber nennt.'],
          ['Fotos', 'Der Tag, die Kamera, die Schrift im Bild und der Ort, zu dem der Schatten passt.'],
          ['Verdächtige E-Mails', 'Wer eine E-Mail wirklich signiert hat, auf welchem Weg sie kam und was an ihr nicht zusammenpasst.'],
          ['Vermögen', 'Flugzeuge, Schiffe und Grundbesitz einer Person und der Firmen, die sie an ihrer Stelle halten.'],
        ],
      },
      detail: {
        title: 'Das Gericht fragte, woher die Kopie kam',
        text: [
          'An den Bedingungen eines Auktionshauses hingen 142.000 Dollar, und die Seite war von dessen Website verschwunden. Zwei Kopien davon lagen den Richtern vor. Sie verwarfen beide, weil niemand aus eigener Kenntnis sagen konnte, woher die Kopien stammten.',
          'Ein Knopfdruck im Browser, und Gotha bewahrt die geöffnete Seite auf: ihr Bild, ihren Text, die Adresse, die Uhrzeit und eine SHA-256-Prüfsumme. Der Satz, den Sie markiert haben, kommt als Zitat mit.',
          'Am Ende geht der ganze Fall als ein einziges Paket hinaus, das sich auf jedem Computer öffnet. Ein Staatsanwalt liest den Fakt, die Seite dahinter und den Weg, der dorthin geführt hat.',
        ],
        go: 'Was in dem Paket steckt',
        exhibits: [
          {
            label: 'US-Bundesberufungsgericht, Fünfter Gerichtsbezirk, 20. Januar 2022',
            alt: 'Ein Absatz eines Urteils auf Englisch. Markiert sind zwei Stellen: Es gab keine Zeugenaussage, die die archivierte Webseite als echt bestätigt hätte, und ein privates Internetarchiv gehört nicht zu den Quellen, deren Richtigkeit vernünftigerweise außer Frage steht.',
          },
        ],
        credit: 'Gemeinfrei, Markierungen von uns. <a href="/gotha/courses/how-to-save-a-web-page-as-evidence/">Der Fall, und wie man eine Seite sichert</a>.',
      },
      shot: {
        title: 'Man wird Sie fragen, wo Sie nicht gesucht haben',
        text: [
          'Jede Suche wird aufgeschrieben, mit Ort, Uhrzeit und Grund. Auch die leeren: 24 Stellen, an denen nichts war, sind ein Teil der Antwort.',
          'Anrufe und Besuche im Archiv kommen in dieselbe Liste. So liest sich die Arbeit von Monaten in einem Zug.',
        ],
        alt: 'Die Liste What was searched im Eintrag von Elena Márquez in Gotha: 32 Suchen, 8 davon mit Ergebnis und 24 ohne, und ein Knopf, um die Liste als Tabelle herunterzuladen',
        go: 'Wie das Protokoll geführt wird',
      },
      questions: {
        title: 'Fragen aus der ersten Stunde eines Falls',
        items: [
          'Wie hieß dieses Konto vor einem Jahr?',
          'Welche Firma tauchte in der Woche auf, in der das Geld abfloss?',
          'Wo stand er, als er dieses Foto machte?',
          'Wer ist Geschäftsführer beider Firmen?',
        ],
      },
      desks: {
        title: 'Wer damit arbeitet',
        items: [
          ['Wirtschafts\u00adkriminalität', 'Sieht, welche Firmen, Adressen und Personen zu ein und demselben Geflecht gehören.'],
          ['Cybercrime', 'Kommt von einer Domain, einer Wallet oder einem Benutzernamen zu einem Namen.'],
          ['Vermögens\u00adabschöpfung', 'Findet, was über eine Firma oder über Verwandte gehalten wird.'],
          ['Staatsanwaltschaft', 'Bekommt Fakten mit den Seiten dazu, in einer Reihenfolge, die sich vorlesen lässt.'],
        ],
      },
      sources: [
        ['Konten', 'Öffentliche Profile auf mehr als 80 Websites, frühere Fassungen eines Profils, Beiträge und die Bilder darin.'],
        ['Firmen', 'Register aus 20 Ländern und Gebieten, Offshore-Leaks, Urteile von US-Gerichten. <a href="/gotha/sources/">Nach Ländern</a>.'],
        ['Web', 'Das Alter einer Domain, ihre Zertifikate und andere Websites, IP-Adressen und Tor-Exits.'],
        ['Geld', 'Bitcoin, Ethereum und TRON, öffentliche Aufträge, Sanktionslisten.'],
        ['Besitz', 'Acht Luftfahrzeugregister, Schiffe in Kanada, Kaufurkunden und Grundsteuerlisten in den USA, der Grundbesitz von Unternehmen in Frankreich.'],
      ],
      faq: [
        ['Wie werden Beweise aus offenen Quellen gesichert?', 'Als Kopie der Seite mit einem Bild, ihrem Text, der Adresse, der Uhrzeit und einer SHA-256-Prüfsumme. Ändert sich ein einziger Buchstabe, ändert sich die Prüfsumme. So kann später jeder testen, ob die Kopie noch dieselbe ist. <a href="/gotha/docs/hand-over-the-evidence/">Das Paket</a> erklärt, wie das auf dem Mac, unter Windows und unter Linux geht.'],
        ['Kann Gotha Seiten speichern, für die man ein Konto braucht?', 'Sie öffnen die Seite in Ihrem eigenen Browser, und <a href="/gotha/docs/save-a-page-as-evidence/">ein Knopf</a> übergibt sie an Gotha. Das funktioniert bei X, LinkedIn, Instagram und Facebook wie auf jeder anderen Website.'],
        ['Wie werden Namensvettern auseinandergehalten?', 'Jede Seite wird gegen das abgewogen, was schon bekannt ist: Arbeitgeber, Ort, Alter, Fachgebiet. Fremde werden aussortiert, und eine zweifelhafte Seite wird zu einer Frage an Sie, mit dem, was dafür spricht, und dem, was dagegen spricht.'],
        ['Wer erfährt, welche Namen wir uns ansehen?', '{who}'],
        ['Wie teilen sich Kollegen einen Fall?', 'Als Beweispaket, als Bericht oder als <a href="/gotha/docs/export-people-and-networks/">Export</a> in eine Tabelle oder einen Graphen. Persönliche Angaben kommen nur hinein, wenn Sie das Häkchen setzen. {access}'],
      ],
      ask: 'Wie lautet der erste Name in Ihrem Fall?',
    },
    cyber: {
      title: 'OSINT für Cyber Threat Intelligence · Gotha',
      description: 'OSINT für Cyber Threat Intelligence: Lookalike-Domains, Phishing-Mails, Zertifikate, Datenlecks und die Konten und Firmen dahinter. Nur aus offenen Daten.',
      h1: 'Ihr Name, bis auf einen Buchstaben',
      lead: 'Vor der falschen Rechnung kommt die falsche Domain. Gotha findet die Namen, die Ihrem ähneln, zeigt, welche davon E-Mails empfangen können, und folgt dem Zertifikat, dem Konto und der Firma dahinter.',
      demo: 'Domain-Prüfung in der Demo ansehen',
      scene: {
        title: '32 Namen, eine Kampagne',
        text: [
          'Im September 2024 übernahm das FBI 32 Domains. Einige unterschieden sich nur in der Endung von einer echten Zeitung, etwa tagesspiegel[.]co und lemonde[.]ltd.',
          'Die Ermittler hatten Kundendaten und Zahlungen. Die öffentlichen Bücher des Internets hatten einige derselben Verbindungen vermerkt, für jeden kostenlos zu lesen und auf die Sekunde genau.',
        ],
        go: 'Die Verbindungen Schritt für Schritt finden',
        photos: [],
        papers: [
          {
            label: 'Die eidesstattliche Erklärung, 4. September 2024',
            alt: 'Der Kopf eines Gerichtsdokuments auf Englisch: Vereinigte Staaten von Amerika gegen bestimmte Domains, unter Verschluss eingereicht, eidesstattliche Erklärung zum Antrag auf einen Beschlagnahmebeschluss. Der erste Absatz handelt von der Beschlagnahme von 32 Internetdomains, die für Einflusskampagnen mit der Bezeichnung Doppelganger genutzt wurden.',
          },
          {
            label: 'Die Zertifikate von lemonde[.]ltd im öffentlichen Log',
            alt: 'Eine Liste der Zertifikate für lemonde.ltd, in der die Anfangsdaten markiert sind: April und Juni 2023, dann nichts bis zum 4. September 2024, als das FBI den Namen hatte.',
          },
        ],
        line: [
          ['1 Sekunde', 'zwischen den Registrierungen von sueddeutsche[.]co und tagesspiegel[.]co'],
          ['3 Sekunden', 'zwischen grenzezank[.]com und lexomnium[.]com, mit einer einzigen Zahlung gekauft'],
          ['20:10 bis 20:13', 'die Minuten, in denen 18 Zertifikate für drei der Namen erneuert wurden'],
          ['4. September 2024', 'der Tag, an dem alle neun Namen unserer Lektion ein neues Zertifikat bekamen. Es war das des FBI'],
        ],
        credit: 'US-Justizministerium, gemeinfrei, beschnitten. Zertifikate: crt.sh, Markierungen von uns.',
      },
      creed: [
        'Ein Angriff wird in aller Öffentlichkeit vorbereitet',
        'Eine Domain muss registriert werden. Ein Zertifikat muss ausgestellt werden, und die öffentlichen Logs vermerken es. Ein Mailserver muss eingetragen werden. Ein Konto braucht eine Vergangenheit.',
        'Nichts davon ist geheim, und kaum jemand sieht hin. Gotha liest es von außen, so wie die Gegenseite, und geht dann den Schritt, den ein Feed nicht geht: von der technischen Spur zu den Menschen und den Firmen.',
      ],
      uses: {
        title: 'Von einem Indikator zu einem Namen',
        items: [
          ['Lookalike-Domains', 'Registrierte Namen, die sich von Ihrem um einen oder zwei Buchstaben unterscheiden, und welche davon E-Mails empfangen.'],
          ['Phishing-Mails', 'Die Signatur, der Weg durch die Server, der Link, der woandershin führt. Die E-Mail wird gelesen und nicht gespeichert.'],
          ['Domains, IP-Adressen, Wallets', 'Alter, Hosting, Zertifikate und Nachbarn einer Domain, Tor-Exits und Wallets, die die OFAC gelistet hat.'],
          ['Der Mensch hinter einem Konto', 'Ein Benutzername auf mehr als 80 Websites und was ein Konto vor Jahren über sich selbst sagte.'],
          ['Datenlecks und Ransomware', 'Bekannt gewordene Datenlecks und die Behauptungen von Ransomware-Gruppen, in denen eine Firma vorkommt.'],
          ['Lieferanten', 'Die offene Flanke eines Anbieters: fälschbare E-Mails, vergessene Portale, Namen, die jemand übernehmen könnte.'],
        ],
      },
      detail: {
        title: 'Ein Benutzername genügt für den Anfang',
        text: [
          'Wer eine falsche Domain registriert, hat irgendwo ein Konto, und Konten haben eine Vergangenheit. Folgen Sie einem davon vom Benutzernamen zu seinem Inhaber, zu dem, was es vor zehn Jahren über sich selbst sagte, und zu einer E-Mail, die nicht von dort kommt, woher sie angeblich stammt.',
        ],
        go: 'Ein Inhaber oder zwei?',
        exhibits: [],
        credit: '',
      },
      shot: {
        title: 'Was ein Angreifer von Ihnen sieht',
        text: [
          'E-Mails, die jeder fälschen kann. Ein Portal von 2019, das noch antwortet. Ein Doppelgänger Ihrer Domain mit eigenem Postfach. Gotha liest das alles aus offenen Daten und von der öffentlichen Website.',
          'Zu jedem Punkt steht, was passieren kann, was hilft und wo Sie es selbst nachsehen können. Schicken Sie ihn demjenigen, der die Lücke schließen kann.',
        ],
        alt: 'Die Sicherheitsseite von Solar Altiplano in Gotha: Gefälschte E-Mails werden nur gezählt, dazu Websites, die zur Firma gehören, und drei Domains, die der eigenen ähneln; zwei davon können E-Mails empfangen',
        go: 'Wie man die Seite Security liest',
      },
      questions: {
        title: 'Fragen vor der nächsten Kampagne',
        items: [
          'Welcher unserer Doppelgänger kann heute Nacht E-Mails empfangen?',
          'Was steht noch auf diesem Zertifikat?',
          'Wie hieß dieses Konto letztes Jahr?',
          'Im Namen welches Lieferanten lassen sich E-Mails fälschen?',
        ],
      },
      desks: {
        title: 'Wer damit arbeitet',
        items: [
          ['Threat Intelligence', 'Macht aus einer Domain oder einem Benutzernamen ein Bild davon, wer dahintersteht.'],
          ['Incident Response', 'Liest die E-Mail und die Domain, solange der Fall noch warm ist.'],
          ['Markenschutz', 'Kennt die Doppelgänger, bevor die Kunden sie kennenlernen.'],
          ['Lieferantenrisiko', 'Sieht sich einen Lieferanten so an, wie ein Angreifer es täte.'],
        ],
      },
      sources: [
        ['Domains', 'Registrierungsdaten, DNS, Zertifikats-Logs, Hosting, frühere Fassungen einer Website.'],
        ['E-Mail', 'DMARC, SPF und DKIM, die Signatur einer E-Mail und der Weg, den sie genommen hat.'],
        ['Vorfälle', 'Bekannt gewordene Datenlecks aus Have I Been Pwned, Behauptungen von Ransomware-Gruppen.'],
        ['Konten', 'Öffentliche Profile auf mehr als 80 Websites, Beiträge, frühere Namen.'],
        ['Geld und Firmen', 'Krypto-Wallets, Sanktionslisten, Handelsregister aus 20 Ländern und Gebieten. <a href="/gotha/sources/">Nach Ländern</a>.'],
      ],
      faq: [
        ['Scannt Gotha die Systeme, die es sich ansieht?', 'Es liest offene Daten: DNS, Zertifikats-Logs, Registrierungsdaten, öffentliche Seiten und veröffentlichte Listen. Es werden keine Ports gescannt und nichts wird ausprobiert, deshalb kann man sich auch einen Lieferanten oder einen Wettbewerber ansehen. Die Lektion darüber, <a href="/gotha/courses/how-to-see-what-a-company-exposes-online/">was eine Firma online preisgibt</a>, zeigt die Methode von Hand.'],
        ['Wie werden Lookalike-Domains gefunden?', 'Gotha bildet die Namen, die man leicht mit Ihrem verwechselt, durch einen doppelten Buchstaben, einen vertauschten oder eine Ziffer anstelle eines Buchstabens, und fragt, welche davon registriert sind und welche E-Mails empfangen. Es kennzeichnet die, die sich ein Zertifikat teilen, und sucht erneut nach ihnen, wenn eine <a href="/gotha/docs/check-an-email/">E-Mail</a> hereinkommt.'],
        ['Kann es eine Domain beobachten?', 'Ja. Die Prüfung einer eingetragenen Firma läuft alle 30 Tage erneut oder so oft, wie Sie es wünschen, und ein neuer Doppelgänger, ein Datenleck oder eine Behauptung erscheint unter <a href="/gotha/docs/history-and-changes/">What’s new</a> (Neues). Ein eigener Telegram-Bot kann Ihnen melden, dass etwas gefunden wurde.'],
        ['Wie kommen die Funde in unsere Tools?', 'Als Tabellendatei, als einfache CSV-Tabellen oder als Graph für Gephi, yEd und Cytoscape. Mehr dazu unter <a href="/gotha/docs/export-people-and-networks/">Export</a>.'],
        ['Ist es eine Alternative zu Maltego?', 'Für viele Aufgaben ja: Analyse von Verbindungen, Domains, Konten und Firmen, mit einer Quelle für jede Linie. Unser Beitrag <a href="/blog/maltego-alternatives/">Maltego-Alternativen</a> sortiert die Tools nach Aufgaben, unseres ist auch dabei. {access}'],
      ],
      ask: 'Wie sieht Ihre Domain von außen aus?',
    },
    banking: {
      title: 'OSINT für Banken: KYB und wirtschaftlich Berechtigte · Gotha',
      description: 'OSINT für Banken: sehen, wer hinter 24\u00a0% steht, Kunden täglich mit sechs amtlichen Listen abgleichen und Belege für Geldwäscheprävention, Kredit und Revision.',
      h1: '44,95 Prozent. Die Zahl hat sich jemand ausgesucht',
      lead: 'Wo die Regel 50 sagt, endet ein Anteil bei 44,95. Wo das Gesetz ab 25 fragt, endet er bei 24. Gotha sieht hinter jeden Gesellschafter, zeigt, wo die Linien zusammenlaufen, und gleicht die Namen jeden Tag mit den Sanktionslisten ab.',
      demo: 'Bericht in der Demo lesen',
      scene: {
        title: 'Gesperrt, und auf keiner Liste',
        text: [
          'Die größte Aluminiumoxid-Raffinerie der Europäischen Union steht am Shannon, im Westen Irlands. Am 6. April 2018 wurde sie durch amerikanische Sanktionen gesperrt. Wer die Liste nach ihrem Namen durchsuchte, fand nichts.',
          'Gelistet war ihr Eigentümer, und dem gehörte sie ganz. Eine Suche nach dem Namen endet beim Namen. Eine Kette von Eigentümern geht weiter.',
        ],
        go: 'Schritt für Schritt nachrechnen',
        photos: [
          {
            label: 'Aughinish, Irland, 28. Juni 2018',
            alt: 'Ein Satellitenbild einer Flussmündung bei Ebbe. Auf einer Landzunge steht eine Raffinerie mit weißen und rostroten Gebäuden, ein langer Anleger führt von ihr hinaus, und südlich davon liegen große rote Becken zwischen grünen Feldern.',
          },
        ],
        papers: [
          {
            label: 'Die Regel: Leitlinien des US-Finanzministeriums, 2014',
            alt: 'Ein Absatz gedruckter Leitlinien auf Englisch. Jede Organisation, die zusammengerechnet, direkt oder indirekt, zu 50 Prozent oder mehr einer oder mehreren gesperrten Personen gehört, gilt selbst als gesperrt, unabhängig davon, ob sie selbst auf der Liste steht.',
          },
          {
            label: 'Die Einigung: Brief des Finanzministeriums an den Kongress, 19. Dezember 2018',
            alt: 'Vier gedruckte Zeilen auf Englisch. Der Anteil an En+ wird von rund 70 Prozent auf 44,95 Prozent gesenkt und kann künftig nicht erhöht werden.',
          },
        ],
        line: [
          ['6. April 2018', 'Rusal kommt auf die Liste. Die Raffinerie nicht, gesperrt ist sie trotzdem'],
          ['50 Prozent', 'Ab diesem Anteil gilt eine Firma als gesperrt, genannt oder nicht'],
          ['44,95 Prozent', 'Der Anteil, der nach der Einigung an der Spitze der Kette bleibt'],
          ['27. Januar 2019', 'Rusal wird von der Liste gestrichen, und die Raffinerie ist frei'],
        ],
        credit: 'Enthält modifizierte Copernicus-Sentinel-Daten 2018, beschnitten und aufgehellt. Dokumente: US-Finanzministerium, gemeinfrei, Markierungen von uns.',
      },
      creed: [
        'Das Formular hat der Kunde ausgefüllt',
        'Das Schaubild der Struktur kommt vom Kunden. Ebenso die Liste der Eigentümer, der Zweck des Kontos und der Name des Geschäftsführers. Wer nur den Kunden fragt, bekommt die Antwort des Kunden.',
        'Gotha fragt alle anderen: die Register anderer Länder, die Gerichte, die Vergaberegister, die Offshore-Papiere, die Presse in der Sprache des Ortes. Dann haben Sie zwei Fassungen in der Hand, und wo sie sich unterscheiden, beginnen Ihre Fragen.',
      ],
      uses: {
        title: 'Vom Onboarding bis zum Kreditausschuss',
        items: [
          ['KYB und Onboarding', 'Wer die Firma ist, wer sie führt und wem sie gehört, aus dem Register und nicht aus der Broschüre.'],
          ['Wirtschaftlich Berechtigte', 'Die Eigentümer hinter den Eigentümern, bis zu drei Schritte weit, und die eine Person, bei der mehrere von ihnen zusammenlaufen.'],
          ['Sanktionen, jeden Tag', 'Alle eingetragenen Kunden im Abgleich mit sechs Listen, einmal am Tag. Eine neue Listung wartet am Morgen schon auf Sie.'],
          ['Kreditentscheidungen', 'Klagen wegen unbezahlter Rechnungen, überfällige Jahresabschlüsse, Bußgelder und die Stimmung in der Presse, bevor der Ausschuss tagt.'],
          ['Politisch exponierte Kunden', 'Ämter, Familie, Firmen, Geschenke und Immobilien bei Kunden, die einen längeren Blick brauchen.'],
          ['Rechnungs- und Überweisungsbetrug', 'Die E-Mail mit der neuen Kontonummer: wer sie signiert hat und wem die Domain wirklich gehört.'],
        ],
      },
      detail: {
        title: 'Ein Name ist noch kein Treffer',
        text: [
          'Ein Mann wollte ein Auto kaufen und erfuhr, er stehe auf einer Terrorliste. Er stand auf keiner. Jemand hatte Vor- und Nachnamen verglichen und sonst nichts. Am Ende ging es in dem Fall um 8.185 Menschen.',
          'Gotha vergleicht das Geburtsjahr, das Land, die Registernummer und die Adresse und sagt, was passt und was nicht. Aus einem schwachen Treffer wird eine Frage an Sie.',
          'Das geschieht jeden Tag, mit allen sechs Listen. Eine jährliche Überprüfung schläft an 364 Tagen.',
        ],
        go: 'Wie Änderungen gefunden werden',
        exhibits: [
          {
            label: 'Oberster Gerichtshof der USA, TransUnion v. Ramirez, 25. Juni 2021',
            alt: 'Ein Absatz eines Urteils auf Englisch. Ein Satz ist markiert: TransUnion verglich keine anderen Daten als Vor- und Nachnamen. Weiter heißt es, das Produkt habe viele falsche Treffer erzeugt.',
          },
        ],
        credit: 'Gemeinfrei, Markierungen von uns. <a href="/gotha/courses/how-to-tell-two-people-with-the-same-name-apart/">Wie man zwei Menschen mit demselben Namen auseinanderhält</a>.',
      },
      shot: {
        title: 'Zwei Analysten, dieselbe Einstufung',
        text: [
          'Feste Regeln bestimmen die Risikostufe, deshalb führen dieselben Funde immer zum selben Ergebnis. Jeder Fund hat eine Nummer, und die Nummer führt zur Quelle.',
          'Aus diesen nummerierten Fakten wird die Analyse geschrieben. Ein Satz ohne Nummer bleibt nicht stehen. Auch was nicht geprüft wurde, wird genannt, und die Fragen an den Kunden liegen für das Gespräch bereit.',
        ],
        alt: 'Teil eines Due-Diligence-Berichts in Gotha: zwei Lieferanten, die wegen verspäteter Zahlungen klagten, ein Bußgeld und eine Analyse, deren Sätze auf nummerierte Fakten verweisen',
        go: 'Den ganzen Bericht lesen',
      },
      questions: {
        title: 'Fragen vor der Kontoeröffnung',
        items: [
          'Wem gehören die 24 Prozent, nach denen niemand gefragt hat?',
          'Welche unserer Kunden teilen sich diesen Geschäftsführer?',
          'Stand der Kreditnehmer wegen unbezahlter Rechnungen vor Gericht?',
          'Was ist seit der letzten Überprüfung passiert?',
        ],
      },
      desks: {
        title: 'Wer damit arbeitet',
        items: [
          ['Onboarding', 'Kennt die Struktur, bevor der Kunde sie erklärt.'],
          ['Compliance', 'Erfährt innerhalb eines Tages von einer neuen Listung.'],
          ['Kredit', 'Liest, was die Bilanz des Kreditnehmers auslässt.'],
          ['Interne Revision', 'Verfolgt eine Entscheidung zurück bis zu der Seite, auf der sie beruhte.'],
        ],
      },
      sources: [
        ['Eigentümer', 'Register aus 20 Ländern und Gebieten, der LEI-Index, Personen mit maßgeblicher Kontrolle in Großbritannien, wirtschaftlich Berechtigte in Estland. <a href="/gotha/sources/">Nach Ländern</a>.'],
        ['Sanktionen', 'Die UN, die USA, die EU, Großbritannien und Kanada, die US-Exportkontrolle und, mit einem Schlüssel, OpenSanctions.'],
        ['Streitfälle', 'Urteile von US-Gerichten, Bekanntmachungen und Vergleiche von US-Behörden, Offshore-Leaks.'],
        ['Geschäft', 'Öffentliche Aufträge, Rückrufe, Pflichtmitteilungen bei der SEC, überfällige Jahresabschlüsse, wo ein Register sie kennzeichnet.'],
        ['Presse', 'Nachrichten in der Sprache des Landes, und jeder Artikel wiegt so viel wie seine Quelle.'],
      ],
      faq: [
        ['Welche Sanktionslisten werden geprüft, und wie oft?', 'Sechs: {lists}. Sie werden vollständig heruntergeladen und einmal am Tag mit allen Ihren Einträgen verglichen, in Ihrer eigenen Kopie. Was am Tag zuvor noch nicht da war, steht unter <a href="/gotha/docs/history-and-changes/">What’s new</a> (Neues).'],
        ['Woher kommen die wirtschaftlich Berechtigten?', 'Aus den Registern, die sie veröffentlichen, etwa in Großbritannien und Estland, aus den Mutter- und Tochtergesellschaften im LEI-Index und aus Dokumenten, die Sie <a href="/gotha/docs/read-a-document/">Gotha zu lesen geben</a>. Die Tabelle der <a href="/blog/beneficial-ownership-register-by-country/">Transparenzregister nach Ländern</a> zeigt, wo die Tür offen steht.'],
        ['Wie kommt die Einstufung des Risikos zustande?', 'Nach festen Regeln aus den Funden: eine Listung, eine geschlossene Firma, eine Klage, ein Bußgeld, überfällige Jahresabschlüsse. <a href="/gotha/docs/due-diligence-report/">Der Bericht</a> nennt jeden Fund mit seiner Quelle. So lässt sich die Einstufung nachvollziehen und begründen.'],
        ['Was passiert, wenn ein Name zufällig übereinstimmt?', 'Gotha vergleicht das Geburtsjahr, das Land, die Registernummer und die Adresse und sagt, was passt und was nicht. Aus einem schwachen Treffer wird eine Frage an Sie und kein Alarm. Ihre Antwort merkt sich Gotha.'],
        ['Was können wir einem Prüfer zeigen?', 'Den Bericht als PDF, das <a href="/gotha/docs/hand-over-the-evidence/">Beweispaket</a> mit den gespeicherten Seiten und die Liste von allem, was gesucht wurde, nach Tagen. {access}'],
      ],
      ask: 'Welchen Kunden würden Sie sich noch einmal ansehen?',
    },
    insurance: {
      title: 'OSINT für Versicherer: Schäden und Underwriting · Gotha',
      description: 'OSINT für Versicherer: Schäden finden, die Geschäftsführer, Büro oder Foto teilen, Schadenfotos datieren und eine Firma kennen, bevor Sie die Police ausstellen.',
      h1: 'Jeder Schaden hat einen Zeugen',
      lead: 'Ein Satellit über dem Kanal, die Uhr in einer Kamera, ein Datum in einem Register. Gotha legt die Schadenmeldung neben die öffentlichen Quellen und zeigt, wo sie auseinandergehen.',
      demo: 'Verborgene Verbindungen in der Demo',
      scene: {
        title: 'Ein Morgen in drei Versionen',
        text: [
          'Sechs Tage lang lag die Ever Given quer im Suezkanal. Am Morgen des 29. März 2021 schwamm sie wieder, sagte ein Schiffsagent. Sie habe sich gedreht, sagte die Kanalbehörde. Sie schwimme nicht, sagte ihr Eigentümer.',
          'Um 10:41 Uhr zog ein Satellit darüber hinweg. Er hatte an der Sache kein Interesse, und sein Bild ist kostenlos.',
        ],
        go: 'Das Bild selbst ausmessen',
        photos: [
          {
            label: 'Der Kanal bei Suez',
            alt: 'Ein Satellitenbild des Suezkanals zwischen dunkelgrünen Feldern und heller Wüste. Ein langes Schiff mit weißen Containern liegt quer darin, von Ufer zu Ufer.',
          },
          { label: '24. März 2021', alt: 'Das Schiff von oben aus der Nähe, quer im Kanal von Ufer zu Ufer, die Reihen der Container sind zu erkennen' },
          {
            label: '29. März, 10:41 Uhr',
            alt: 'Dieselbe Stelle fünf Tage später. Das Heck des Schiffs hat sich vom westlichen Ufer entfernt, der Bug berührt noch das östliche.',
          },
        ],
        papers: [],
        line: [
          ['07:31 Uhr', 'Eine Nachrichtenseite meldet, dass das Schiff schwimmt'],
          ['102 Meter', 'vom Heck bis zum Ufer, sagt die Kanalbehörde'],
          ['10:41 Uhr', 'Das Bild: 106 Meter, und der Bug noch am Ufer'],
          ['15:05 Uhr', 'Das Schiff kommt frei, sagt der Unfallbericht zwei Jahre später'],
        ],
        credit: 'Enthält modifizierte Copernicus-Sentinel-Daten 2021, aufgehellt. Das Schiff ist 400 Meter lang.',
      },
      creed: [
        'Jeder Schaden kommt allein',
        'Eine Akte, ein Sachbearbeiter, ein Schaden. Für sich genommen ist jeder plausibel. Davon lebt ein Betrugsring: Er rechnet damit, dass niemand die Akten nebeneinanderlegt.',
        'Gotha legt sie nebeneinander. Ein Geschäftsführer, der wiederkehrt, ein Büro, das sich vier Firmen teilen, eine Telefonnummer, eine Kamera: Was zweimal auftaucht, steht oben, mit der Seite, auf der es gefunden wurde. Ehrliche Kunden bekommen ihr Geld früher, weil Sie wissen, wo Sie hinsehen müssen.',
      ],
      uses: {
        title: 'Vom Antrag bis zur Auszahlung',
        items: [
          ['Schäden, die zusammengehören', 'Firmen und Personen aus verschiedenen Akten, die sich einen Geschäftsführer, eine Adresse, eine Telefonnummer oder ein Konto teilen.'],
          ['Bilder vom Schaden', 'Wann ein Foto entstand, mit welcher Kamera und ob es schon in einem Ihrer Einträge liegt.'],
          ['Underwriting', 'Eigentümer, Klagen, Bußgelder, Rückrufe und die Presse zu einer Firma, bevor die Prämie feststeht.'],
          ['Falsche Makler', 'Eine Website vom letzten Monat, ein Konto ohne Vergangenheit, eine Firma, die kein Register kennt.'],
          ['Flugzeuge, Yachten, Gebäude', 'Wem das gehört, was versichert ist, seit wann und über welche Firma.'],
          ['Die Akte für den Anwalt', 'Fakten, Seiten, Bilder und Prüfsummen in einem Paket, das sich ohne Gotha öffnet.'],
        ],
      },
      detail: {
        title: 'Die Kamera sagte 05:30. Die Sonne sagte 11:33',
        text: [
          'Der Schatten ist der des Eiffelturms. Laut Datei ist es halb sechs am Morgen des 17. Dezember 2005, und um diese Zeit wäre Paris dunkel. Die Uhr in der Kamera ging sechs Stunden nach, als wäre sie gerade aus New York gekommen.',
          'Ein Foto bringt eine Datei mit, und die Datei kennt oft den Tag, die Kamera und die Stadt. Gotha liest das aus, und ein Schatten stellt es auf die Probe. Dann hat der Schaden ein Datum, und Sie können es neben den Tag legen, an dem die Police begann.',
          'Auch die Kamera hat eine Nummer. Wurden zwei Schäden aus zwei Städten mit derselben fotografiert, muss das jemand erklären.',
        ],
        go: 'Was in einer Bilddatei steht',
        exhibits: [{ alt: 'Paris von oben. Ein breiter Schatten fällt über die Häuser, und fast in einer Linie mit ihm steht ein einzelnes hohes Gebäude am Horizont.' }],
        credit: 'Foto: Brian Jeffery Beggerly, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>, beschnitten. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Wie die Uhrzeit gefunden wurde</a>.',
      },
      shot: {
        title: 'Die Bildunterschrift sagt das eine, der Schatten das andere',
        text: [
          'Wo die Datei schweigt, spricht noch das Bild. Ein Kai, vier Yachten und ein rundes Gebäude verraten den Ort. Die Länge eines Schattens verrät die Uhrzeit.',
        ],
        alt: 'Ein Foto in drei Schritten in Gotha',
        go: 'Wie ein Ort gefunden wird',
      },
      questions: {
        title: 'Fragen, bevor das Geld hinausgeht',
        items: [
          'Bei welchen anderen Schäden taucht diese Adresse auf?',
          'War dieses Dach schon im Frühjahr kaputt?',
          'Wem gehörte die Firma einen Monat vor dem Brand?',
          'Seit wann gibt es diesen Makler?',
        ],
      },
      desks: {
        title: 'Wer damit arbeitet',
        items: [
          ['Betrugsabwehr', 'Sieht den Ring hinter einzelnen Schäden und kann jede Verbindung zeigen.'],
          ['Schadenregulierung', 'Prüft eine Firma, ein Foto oder eine E-Mail in Minuten und zahlt, was klar ist.'],
          ['Underwriting', 'Kennt Eigentümer, Streitfälle und Bußgelder, bevor es einen Preis nennt.'],
          ['Bestand und Rückversicherung', 'Erfährt, wenn eine versicherte Firma den Eigentümer wechselt, verklagt oder gelistet wird.'],
        ],
      },
      sources: [
        ['Firmen', 'Register aus 20 Ländern und Gebieten mit Geschäftsführern, Eigentümern und Daten. <a href="/gotha/sources/">Nach Ländern</a>.'],
        ['Streitfälle', 'Urteile von US-Gerichten, Aufsichtsbehörden, Rückrufe von Lebensmitteln, Arzneimitteln und Medizinprodukten, die Presse in der Sprache des Landes.'],
        ['Bilder', 'Die Datei eines Fotos, die Nummer der Kamera, die Schrift im Bild, Schatten und Sonne, Satellitenkarten.'],
        ['Spuren', 'Das Alter einer Website, ihre Zertifikate, Konten, Telefonnummern, Signaturen von E-Mails.'],
        ['Besitz', 'Acht Luftfahrzeugregister, Schiffe in Kanada, Kaufurkunden und Grundsteuerlisten in den USA, der Grundbesitz von Unternehmen in Frankreich.'],
      ],
      faq: [
        ['Wie verbindet Gotha zwei Schäden?', 'Legen Sie zu jedem Schaden die Firmen und Personen als Einträge an, oder lassen Sie Gotha <a href="/gotha/docs/read-a-document/">die Unterlagen lesen</a>. Es sucht sie in Registern und im Web und vergleicht alles, was es über sie gibt: Geschäftsführer, Adressen, Telefonnummern, Konten, Zertifikate, Bilder. Was sie gemeinsam haben, erscheint unter <a href="/gotha/docs/hidden-links/">Hidden links</a> (verborgene Verbindungen).'],
        ['Lässt sich sagen, wann ein Schadenfoto entstanden ist?', 'Oft. In der Originaldatei stehen die Uhrzeit, die Kamera und ihre Nummer und manchmal der Ort. Nach dem Versand über einen Messenger sind sie verschwunden, und dann helfen <a href="/gotha/docs/where-a-photo-was-taken/">der Schatten und die Umgebung</a> weiter. Lassen Sie sich das Original geben, und bewahren Sie die Prüfsumme auf.'],
        ['Eignet es sich auch für das Underwriting?', 'Ja. Ein <a href="/gotha/docs/due-diligence-report/">Bericht</a> über eine Firma ist in Sekunden fertig, sobald die Prüfungen gelaufen sind: Eigentümer, Sanktionen, Gerichte, Aufsichtsbehörden, Rückrufe und Presse, mit einer Einstufung nach festen Regeln und mit Fragen, die vor der Unterschrift zu stellen sind.'],
        ['Sieht es Änderungen während der Laufzeit?', 'Jeder Eintrag wird täglich mit den Sanktionslisten abgeglichen, und die übrigen kostenlosen Prüfungen laufen alle 30 Tage erneut. Ein neuer Eigentümer, eine Klage oder ein Vertrag meldet sich von selbst.'],
        ['Wo läuft Gotha?', '{access}'],
      ],
      ask: 'Welcher Schaden lässt Ihnen keine Ruhe?',
    },
  },
  lessons: {
    'how-to-search-government-spending-in-another-language': [
      'Eine staatliche Zahlung finden, in einer Sprache, die Sie nicht lesen',
      'Ein Bürgermeister in Brasilien, eine Lebensmittelfirma und eine Kartenzahlung, die 13 Teams gefunden haben. Eine OSINT-Übung mit offenen Daten auf Portugiesisch und mit der Antwort, wofür das Geld war.',
    ],
    'companies-registered-at-the-same-address': [
      'Wann eine gemeinsame Adresse oder ein Geschäftsführer zwei Firmen wirklich verbindet',
      'Rund 89.000 Firmen teilen sich ein Haus in London. Eine Übung: eine echte Verbindung zwischen zwei Firmen von einem Zufall unterscheiden und sie so zeichnen, dass andere sie prüfen können.',
    ],
    'ofac-50-percent-rule-example': [
      'Sanktionslisten und die 50-Prozent-Regel, an einem echten Beispiel',
      'Eine Raffinerie in Irland war gesperrt, obwohl keine Liste sie nannte. Wie man einen Anteil durch mehrere Firmen verfolgt, mehrere Eigentümer zusammenzählt und einen Namen prüft.',
    ],
    'strange-aircraft-on-flightradar24': [
      'Wenn ein Flugzeug auf der Karte etwas anderes ist',
      'Sechs Flugzeuge hängen 50 bis 150 Fuß über dem Meer vor China. Eine OSINT-Übung mit echten Daten: Finden Sie heraus, was sie sind, und vergleichen Sie Ihre Seite mit unserer.',
    ],
    'how-to-find-out-who-owns-a-ship': [
      'Herausfinden, wem ein Schiff gehört und von wem der Kredit kam',
      'Ein Tanker hatte fünf Namen und eine Nummer. Eine Übung: der Nummer zu einer britischen Firma folgen und zu dem, der das Schiff als Sicherheit für eine Schuld hielt.',
    ],
    'how-to-save-a-web-page-as-evidence': [
      'Eine Webseite so sichern, dass sie nächstes Jahr noch zählt',
      'Ein amerikanisches Gericht verwarf eine ausgedruckte Webseite, weil niemand für sie bürgen konnte. Eine OSINT-Übung: Seiten sichern, Prüfsummen bilden und finden, was sich geändert hat.',
    ],
    'how-to-trace-a-bitcoin-payment': [
      'Eine Bitcoin-Zahlung zurückverfolgen',
      'Berühmte Twitter-Konten versprachen, Ihre Bitcoin zu verdoppeln. Zählen Sie, was hereinkam, folgen Sie dem, was hinausging, und finden Sie die Stelle, an der ein öffentliches Kassenbuch nicht mehr weiterhilft.',
    ],
    'how-to-find-when-a-photo-was-taken': [
      'Herausfinden, wann ein Foto aufgenommen wurde',
      '2019 veröffentlichte Donald Trump das Bild einer verbrannten Startrampe und sagte nicht, wann es entstanden war. Eine OSINT-Übung mit Schatten, einer Karte und einem Satelliten.',
    ],
    'how-to-find-out-who-is-behind-a-website': [
      'Herausfinden, wer hinter einer Website steckt',
      'Das FBI ordnete 32 Websites einer einzigen Kampagne zu. Eine Übung: einen Teil davon mit kostenlosen öffentlichen Registern wiederholen und eine echte Verbindung von einem Zufall unterscheiden.',
    ],
    'how-to-read-email-headers': [
      'Den Header einer E-Mail lesen',
      'Im April 2025 kam eine Betrugsmail mit einer gültigen Signatur von Google an. Eine OSINT-Übung: einen E-Mail-Header lesen und sagen, wer welche Zeile geschrieben hat und wo die E-Mail lag.',
    ],
    'how-to-see-what-a-company-exposes-online': [
      'Sehen, was eine Firma online preisgibt',
      'Zertifikats-Logs, TXT-Einträge, Stellenanzeigen und die Eigenschaften einer PDF-Datei. Eine OSINT-Übung: auflisten, was eine Organisation zeigt, ohne ihre Systeme zu berühren.',
    ],
    'how-to-check-if-an-image-is-ai-generated': [
      'Prüfen, ob ein Bild von einer KI stammt',
      'Vier Bilder, einige davon Fotos und einige von einem Programm gemacht. Eine OSINT-Übung: Ort und Tag prüfen, bevor Sie einen Detektor fragen.',
    ],
  },
};

export default de;
