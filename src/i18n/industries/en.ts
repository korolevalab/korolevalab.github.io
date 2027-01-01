/**
 * The words of the pages under /gotha/industries/: what Gotha does for one field of work, in the words of that field. English sets the shape, and every other language has the same keys, lists of the same length and the same links.
 * Addresses, pictures and the order of the pages are in src/lib/industries.ts. `{lists}`, `{access}` and `{who}` are the sentences under `shared`.
 * Every claim about Gotha rests on a topic of the documentation (src/content/help/gotha). Each page opens with a real case, which a lesson or a post works out step by step: facts and sources stand there, and both are changed together.
 */
type Pairs = [string, string][];
/** A picture: `label` stands on a photo or under a paper, `bar` is the length on its scale. */
interface Shown { label?: string; bar?: string; alt: string }

export interface PageWords {
  /** For search results: 60 characters at most, then the description with 160. */
  title: string;
  description: string;
  h1: string;
  lead: string;
  demo: string;
  /** A case from the public record: photos, the papers that settle it, and its days or numbers in a row. */
  scene: { title: string; text: string[]; go: string; photos: Shown[]; papers: Shown[]; line: Pairs; credit: string };
  /** What the field knows and no brochure says. */
  creed: [title: string, ...text: string[]];
  uses: { title: string; items: Pairs };
  /** A second real thing, or for the cyber page a story in the program. */
  detail: { title: string; text: string[]; go: string; exhibits: Shown[]; credit: string };
  /** A picture of the program. */
  shot: { title: string; text: string[]; alt: string; go: string };
  questions: { title: string; items: string[] };
  desks: { title: string; items: Pairs };
  sources: Pairs;
  faq: Pairs;
  ask: string;
}
export interface IndustryWords {
  shared: { lists: string; access: string; who: string };
  /** `note` says under the lessons that they are in English. */
  ui: { reads: string; faq: string; method: string; note: string; others: string; credit: string };
  hub: {
    title: string; description: string; h1: string; lead: string; demo: string; creed: [title: string, ...text: string[]];
    matrix: { title: string; head: string; first: string; also: string; rows: string[] };
    steps: { title: string; items: Pairs };
    asks: { title: string; items: Pairs };
    ask: string;
  };
  pages: Record<'government' | 'defence' | 'police' | 'cyber' | 'banking' | 'insurance', PageWords>;
  /** The title and the summary of each lesson on the cards. English takes them from the lessons. */
  lessons?: Record<string, [title: string, text: string]>;
}

const en: IndustryWords = {
  shared: {
    lists: 'the lists of the United Nations, the United States, the European Union, the United Kingdom and Canada, and the US export control lists',
    access: 'Gotha opens in the browser, and everybody has a copy of their own. On a Mac it also runs as an app, with the records as files on that computer. Access is by request, and the <a href="/gotha/demo/">demo</a> is open to everybody.',
    who: 'The sanctions lists and seven of the eight aircraft registers are downloaded whole and searched in your own copy, so their publishers learn nothing about your question. Live registries and search services receive the name you ask about. Texts are read by the language model that you connect yourself.',
  },
  ui: {
    reads: 'What Gotha reads for you',
    faq: 'Questions we hear',
    method: 'Try the method yourself',
    note: '',
    others: 'Other desks, the same record',
    credit: 'Photo of the tanker: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, cut. Launch pad: US National Geospatial-Intelligence Agency. The views from space contain modified Copernicus Sentinel data 2018, 2021 and 2024.',
  },
  hub: {
    title: 'OSINT by industry: government, police, banks · Gotha',
    description: 'How six fields use OSINT with Gotha: government, defence and national security, law enforcement, cyber threat intelligence, banking and insurance.',
    h1: 'Six desks, one question',
    lead: 'Who stands behind the name? A ministry asks before it pays, a bank before it lends, an investigator after everything has gone wrong. Gotha answers all of them from the public record, with proof.',
    demo: 'Enter the demo',
    creed: [
      'The record is the same. The reason to open it is not',
      'A company with one director is a bidder to one desk, a borrower to another, and a lead to a third. All three open the same register. What differs is the next question, and how fast somebody needs an answer.',
      'So every page here begins with a real case, and then shows which checks answer it, which sources they read and what you can hand over at the end.',
    ],
    matrix: {
      title: 'Which records each desk opens first',
      head: 'Records',
      first: 'opened first',
      also: 'read as well',
      rows: [
        'Company registries and owners',
        'Sanctions and export control',
        'Contracts, grants, lobbying',
        'Courts, regulators, press',
        'Aircraft, ships and land',
        'Domains, mail, breaches',
        'Accounts and posts',
        'Photos and places',
      ],
    },
    steps: {
      title: 'One way of working at every desk',
      items: [
        ['Ask', 'A name, a company number, a domain, a photo, a letter. One box takes all of it and says what will happen next.'],
        ['Check', 'Ten checks run side by side: registers, sanctions, courts, press, offshore leaks. Namesakes are sorted out.'],
        ['Connect', 'Owners, boards, addresses, money and family become one network, also where nobody has written the tie down.'],
        ['Hand over', 'A report with numbered facts, or a package with every page behind them. It opens without Gotha.'],
      ],
    },
    asks: {
      title: 'What an organisation asks before it begins',
      items: [
        ['A copy of its own', 'Everybody who signs in has a database, files and keys of their own, behind a password and, if you like, a code from the phone.'],
        ['In the browser or on a Mac', 'Nothing to install in the browser. On a Mac the records are files on your own computer, and one file carries them over.'],
        ['Lists at home', 'The official sanctions lists are downloaded whole and compared in your copy, so their publishers do not learn whom you look at.'],
        ['Your language model', 'You connect the model of your choice, and choose what it reads. Registers, sanctions lists and the regular checks are free.'],
        ['Proof included', 'Every fact has a source, a dated copy and the words it rests on. Every search is in the log, also the one that found nothing.'],
        ['On to other tools', 'Reports as PDF, evidence as a ZIP file, records as a spreadsheet, networks for Gephi, yEd and Cytoscape.'],
      ],
    },
    ask: 'Which desk is yours?',
  },
  pages: {
    government: {
      title: 'OSINT for government and public procurement · Gotha',
      description: 'Check bidders, owners and conflicts of interest before public money moves. Gotha reads registries, contracts, lobbying and sanctions, with proof for the audit.',
      h1: 'Public money leaves a trail',
      lead: 'Who bids, who owns the bidder, and who sits on both sides of the table. Gotha is OSINT software that reads company registries, contract registers and the press, and draws the ties between a budget and the people behind it.',
      demo: 'See hidden links in the demo',
      scene: {
        title: 'One card payment, 1,108 mattresses',
        text: [
          'In January 2025 a town in the north of Brazil paid a food wholesaler 1.6 million reais by card. Seen alone, the line in the federal table looks like a scandal.',
          'The contract stands in another register. It was for food, soap and bedding, for families after heavy rain. Each record knows a part, and only together do they tell the story.',
        ],
        go: 'Follow the payment step by step',
        photos: [
          {
            label: 'São Miguel do Guamá, Brazil, 18 July 2024',
            bar: '2 km',
            alt: 'A satellite picture of a town with red roofs on a brown river that winds through dark green forest',
          },
        ],
        papers: [
          {
            label: 'The contract: food baskets, cleaning and hygiene kits and bedding, for families hit by heavy rain',
            alt: 'The first clause of a contract in Portuguese. It lists food baskets, cleaning kits, hygiene kits and bedding for families affected by heavy rain in the town.',
          },
          {
            label: 'Its second page: 1,108 mattresses at 415 reais',
            alt: 'Five lines of a list in typewriter letters with mattresses, blankets, pillowcases, sheets and pillows, their quantities and prices',
          },
        ],
        line: [
          ['29 November 2024', 'The tender expects to pay 2,484,967 reais'],
          ['3 January 2025', 'The contract says 1,896,054'],
          ['17 January 2025', 'The card pays 1,593,082'],
          ['302,972 reais', 'The gap between the last two, and the next question'],
        ],
        credit: 'Contains modified Copernicus Sentinel data 2024. Papers: Portal da Transparência and PNCP, the register of public contracts in Brazil.',
      },
      creed: [
        'A rigged tender looks perfect on paper',
        'Three offers, three letterheads, three signatures. Everything in the folder is in order, because the folder was made to be looked at. What gives it away stands elsewhere: in a commercial register two countries away, in an old list of directors, in a wedding announcement.',
        'Gotha brings these places to one table while the contract can still be stopped. For every tie it shows where it is written, so the question to the bidder can be asked aloud.',
      ],
      uses: {
        title: 'From the first bid to the final audit',
        items: [
          ['Bidders before the award', 'Owners, boards, courts, sanctions and the press for every bidder, in a report of its own.'],
          ['Bids that know each other', 'The same director, address, phone number or account in two offers that should have nothing in common.'],
          ['Conflicts of interest', 'Boards, shareholdings, gifts and family ties of those who decide, with the source for each.'],
          ['Grants and contracts', 'What a recipient has already won: US federal awards since 2007, tenders in the EU, contracts in the United Kingdom.'],
          ['Declarations of assets', 'Aircraft, ships and land of a person, and of the companies that hold them instead.'],
          ['The file for the auditor', 'Every fact with its quote, its saved page and the day, in one package that opens without Gotha.'],
        ],
      },
      detail: {
        title: '89,054 companies behind one door',
        text: [
          'Two bidders with this address may have nothing in common but a letterbox. Two bidders who share a barn in Devon have some explaining to do.',
          'Gotha compares the directors, addresses, accounts and certificates of everybody in a tender, and a rare thing in common weighs more than a common one. What is left at the top is worth a question to the bidder.',
        ],
        go: 'How hidden links are found',
        exhibits: [
          { label: 'Shelton Street, London', alt: 'The dark purple ground floor of a brick house in a narrow street, with a black door' },
          {
            label: 'Active companies at 71 to 75 Shelton Street, 31 December 2026',
            alt: 'A search in the British register: 89,054 results. Only 10,000 results can be displayed.',
          },
          {
            label: 'GOV.UK, 24 September 2026',
            alt: 'A press release: Seven linked companies shut down after Insolvency Service investigation with Companies House. The companies appeared unrelated until a joint investigation uncovered similar conduct concerns.',
          },
        ],
        credit: 'Photo: Maggie Jones, public domain, cut. The house with the companies stands at the other end of the street. Register: Companies House. Release: <a href="https://www.gov.uk/government/news/seven-linked-companies-shut-down-after-insolvency-service-investigation-with-companies-house">GOV.UK</a>, Open Government Licence v3.0.',
      },
      shot: {
        title: 'Then hold the declaration against the map',
        text: [
          'In our example a deputy minister declares one flat of 84 square metres. The land register of France has a villa by the sea, bought by a company for €18.4 million.',
          'Behind the company stands a holding on the British Virgin Islands, and behind the holding his daughter, a student. Every step has its source, and the plot lies on a real aerial photo.',
        ],
        alt: 'The page Property in Gotha: a villa by the sea on an aerial photo with the outline of its plot, and beside it the chain of owners from a company and a holding to the daughter of a deputy minister',
        go: 'See the whole story, find by find',
      },
      questions: {
        title: 'Questions for the day before the signature',
        items: [
          'Which two bidders share an address?',
          'Who was on the board before the name was changed?',
          'Who bought the land before the road was announced?',
          'Who won the last time, and who lost to them?',
        ],
      },
      desks: {
        title: 'Who opens it',
        items: [
          ['Procurement', 'Checks every bidder while the tender is still open.'],
          ['Audit', 'Goes back from a line in the budget to the last owner.'],
          ['Integrity', 'Holds a declaration against registers of companies, land and aircraft.'],
          ['Grants', 'Looks at a recipient before the first payment, and is told when something changes.'],
        ],
      },
      sources: [
        ['Contracts', 'USAspending, TED for the European Union, Contracts Finder for the United Kingdom, SECOP II for Colombia.'],
        ['Companies', 'Registries of 20 countries and territories and the global LEI index. <a href="/gotha/sources/">All of them, by country</a>.'],
        ['Influence', 'US lobbying filings and campaign donations, gifts to members of the House of Commons, and LittleSis.'],
        ['Possessions', 'Eight registers of aircraft, ships of Canada, deeds of New York, tax rolls of US states, land of companies in France.'],
        ['Warnings', 'Sanctions lists, US courts and regulators, offshore leaks, and the press in the language of the country.'],
      ],
      faq: [
        ['How does Gotha find ties between bidders?', 'Enter the bidders as companies and let Gotha read their registers, websites and press. It then compares directors, addresses, phone numbers, accounts and certificates, and lists every pair that shares something under <a href="/gotha/docs/hidden-links/">Hidden links</a>, with a weight and a source. A rare thing in common weighs more than a common one.'],
        ['Which countries does it cover?', 'Company registries of 20 countries and territories, from the United Kingdom, France and Norway to Brazil, Singapore and Taiwan, plus the LEI index for the whole world. The press is searched in the language of the country. The page <a href="/gotha/sources/">Registries</a> says what each one publishes.'],
        ['Can it look at public officials?', 'Yes. It gathers positions, companies, holdings, gifts and property, and follows the <a href="/gotha/docs/influence/">influence</a> around a person. With a key for OpenSanctions it also says who counts as politically exposed.'],
        ['Will the result hold in an audit?', 'Every fact carries its source, a dated copy of the page and the words it rests on. The list of searches shows where nothing was found, too. An auditor can follow the work without asking the person who did it.'],
        ['What does one need to begin?', 'The name of a company or its number. {access}'],
      ],
      ask: 'Which tender would you open first?',
    },
    defence: {
      title: 'OSINT for defence and national security · Gotha',
      description: 'OSINT software for defense and national security: who owns a supplier, export control and sanctions lists, aircraft, foreign influence, every step on record.',
      h1: 'The fourth name behind the supplier',
      lead: 'The part comes from a friendly country. The money behind it may come from another one. Gotha follows suppliers, owners and aircraft across borders, and holds every name on the way against sanctions and export control lists.',
      demo: 'Open a network in the demo',
      scene: {
        title: 'A British chip, an owner in Shanghai',
        text: [
          'Nexperia makes small, cheap chips, for coffee machines and for cars. When they stopped arriving in the autumn of 2025, Honda halted a factory in Mexico.',
          'Some of them begin their life near Manchester. Who controls the company there? Nobody, says the British register. A court in Amsterdam and an annual report in Chinese have a longer answer.',
        ],
        go: 'Follow the owner step by step',
        photos: [
          {
            label: 'The chip, in a coffee machine',
            alt: 'A green circuit board with push buttons and small black chips. White letters say espresso, on and off, aroma, steam and water.',
          },
          { label: 'Nijmegen', alt: 'A dark office tower with a slight bend in its middle under a blue sky' },
          { label: 'Hong Kong', alt: 'A very tall office tower with a pointed golden top above a hazy harbour city' },
        ],
        papers: [
          {
            label: 'Companies House on Nexperia UK, 31 December 2026',
            alt: 'An entry of the British register: the company knows or has reasonable cause to believe that there is no registrable person or registrable relevant legal entity in relation to the company.',
          },
          {
            label: 'Amsterdam Court of Appeal, October 2025: Yuching is the sole shareholder of Nexperia Holding, and Wingtech holds Yuching',
            alt: 'A paragraph of a decision in Dutch. Marked are the words that Yuching is the sole shareholder of Nexperia Holding and that all shares in Yuching are held indirectly by Wingtech.',
          },
        ],
        line: [
          ['Hazel Grove', 'Nexperia UK Ltd. Its register names no owner'],
          ['Nijmegen', 'Nexperia B.V., and above it Nexperia Holding'],
          ['Hong Kong', 'Yuching Holding Ltd. In October 2025 a court put its votes with an administrator'],
          ['Shanghai', 'Wingtech Technology, <a href="https://www.nexperia.com/about/news-events/press-releases/Nexperia-s-response-on-announcement-of-US-Government-regarding-Wingtech">added to the US Entity List</a> in December 2024'],
        ],
        credit: 'Photos, all cut, our versions under the same licences: Raimond Spekking, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; Michielverbeek, CC BY-SA 4.0; Baycrest, <a href="https://creativecommons.org/licenses/by-sa/2.5/">CC BY-SA 2.5</a>. Marked by us.',
      },
      creed: [
        'Nobody ships under the name on the list',
        'A listed company knows that its name is burnt. So the order comes from a young trading house, the payment from a third country, and the signature from a director nobody has heard of. Each of them passes.',
        'Some things are harder to change: an owner, the serial number of an aircraft, the certificate of a website, the few people who move from board to board. This is where Gotha looks.',
      ],
      uses: {
        title: 'From the spare part to the runway',
        items: [
          ['Supply chains', 'Who owns the supplier, who owns the owner, and whether one of them stands on a list. Looked up in turn, across borders.'],
          ['Export control', 'End users and middlemen against the US export control lists and the sanctions lists of five authorities, every day again.'],
          ['Foreign influence', 'Lobbying, donations, gifts, seats on boards: who pays, who speaks, and what ties the two.'],
          ['Aircraft', 'Eight registers side by side. A new tail number does not hide an old airframe.'],
          ['Where a picture was taken', 'A shadow, the height of the sun and a satellite map turn a photo into a place on the ground.'],
          ['Your own side of the fence', 'What the websites and the mail of a contractor show to anybody who looks.'],
        ],
      },
      detail: {
        title: 'A burnt launch pad, and no date',
        text: [
          'In August 2019 an American president posted this picture of a launch pad in Iran. He did not say when it was taken. The shadow of a mast does: between 09:35 and 10:00, world time. On those days one satellite stood in the right place once, on 29 August at 09:44.',
          'In Gotha a shadow takes three clicks: the top, the foot and the end. Give it the place and the day, and it says at which hours the sun stood that high. If it never did, the day or the place is wrong.',
        ],
        go: 'Time and place from a shadow',
        exhibits: [
          {
            alt: 'A round launch pad in a desert from above. Part of it is burnt black, labels point at damaged vehicles and a damaged tower, and thin masts throw shadows.',
          },
        ],
        credit: 'US National Geospatial-Intelligence Agency, public domain. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">How the hour was found</a>.',
      },
      shot: {
        title: 'The same companies on a map',
        text: [
          'The companies of one investigation, each at its place, on satellite imagery. A cluster in one small town says something that no table would have said.',
          'Press a name to open its record. People have a map of their own.',
        ],
        alt: 'The page Map in Gotha: eight companies of one investigation at their places in North and South America and Europe, on satellite imagery, with a list beside the map',
        go: 'Open the map in the demo',
      },
      questions: {
        title: 'Questions that do not fit into a search engine',
        items: [
          'Who owns the only plant that makes this part?',
          'Which board do these two suppliers share?',
          'Under which flag did this aircraft fly before?',
          'Who paid the institute that wrote the report?',
        ],
      },
      desks: {
        title: 'Who opens it',
        items: [
          ['Supply chain security', 'Knows the owners of a supplier before the contract, and hears when they change.'],
          ['Export control', 'Checks the end user and the company in between.'],
          ['Foreign influence', 'Follows money and seats from a foundation to its donors.'],
          ['OSINT analysts', 'Work from a name, a picture or a tail number to a file that others can check.'],
        ],
      },
      sources: [
        ['Lists', 'Sanctions of the UN, the US, the EU, the United Kingdom and Canada, and the US Consolidated Screening List for export control.'],
        ['Companies', 'Registries of 20 countries and territories, and the LEI index with parents and subsidiaries. <a href="/gotha/sources/">By country</a>.'],
        ['Aircraft and ships', 'Eight registers of aircraft, the ships of Canada, and the ships on the American and British sanctions lists.'],
        ['Influence', 'US lobbying filings, campaign donations, the register of interests of the House of Commons, LittleSis.'],
        ['Ground', 'Satellite maps of the world, the sun for every place and minute, and the words on a picture.'],
      ],
      faq: [
        ['Who learns which names we look at?', '{who}'],
        ['Which lists are checked, and how often?', 'Six: {lists}. The last of them brings together lists of the Departments of Commerce and State, such as the Entity List. Gotha compares every record with all six once a day.'],
        ['How far does Gotha follow the owners?', 'The owners behind a company are looked up in turn, up to three steps, wherever a register publishes them. The LEI index adds parents and subsidiaries worldwide. From there you go on from any name with one press, as in the lesson on <a href="/gotha/courses/how-to-follow-a-company-owner-abroad/">following an owner abroad</a>.'],
        ['Can we work with the results in other tools?', 'Yes. Records and connections leave as a spreadsheet, as plain tables or as a graph for Gephi, yEd and Cytoscape. See <a href="/gotha/docs/export-people-and-networks/">Export</a>.'],
        ['Where does it run?', '{access}'],
      ],
      ask: 'Which supplier do you know only by name?',
    },
    police: {
      title: 'OSINT software for law enforcement · Gotha',
      description: 'OSINT for police and investigators: people, companies, accounts, photos and crypto wallets on one timeline, with saved pages, checksums and a search log.',
      h1: 'The case is in the dates',
      lead: 'A website registered at night. A company with one director. A ship that changes her name. Each stands in a record of its own. Gotha lays them on one line, and keeps the proof behind every point.',
      demo: 'See an investigation in the demo',
      scene: {
        title: 'Five names, one number',
        text: [
          'In January 2026 the French navy stopped a tanker between Spain and Morocco. The order that keeps everybody 500 metres away from her never says what she is called. It gives her number.',
          'Names, flags and owners change. The number stays from the shipyard to the scrapyard, and every change has a date that somebody wrote down.',
        ],
        go: 'Follow the ship step by step',
        photos: [
          {
            label: 'Rotterdam, 8 February 2018',
            alt: 'A large blue and white tanker seen from behind at a jetty, with the name HS Tosca on the stern. A small barge lies beside her, cranes stand on the far bank.',
          },
        ],
        papers: [
          {
            label: 'Order of the maritime prefect of the Mediterranean, 23 January 2026',
            alt: 'Article 1 of a French order. Navigation, anchoring, diving and bathing are forbidden within 500 metres of the ship referenced IMO 9288851. The number is marked.',
          },
          {
            label: 'The same number on her stern, eight years earlier',
            alt: 'The blue stern of a tanker with three lines of white letters: HS Tosca, Valletta, IMO 9288851',
          },
        ],
        line: [
          ['October 2004', 'HS Tosca, later under the flag of Malta'],
          ['December 2018', 'Carlton, Marshall Islands'],
          ['July 2022', 'Carl. Liberia, Gabon, Barbados'],
          ['April 2025', 'Grinch. Comoros, a flag in doubt'],
          ['May 2026', 'Transformer, Russia'],
        ],
        credit: 'Photo: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, cut, our version under the same licence. Names and flags: VesselFinder. Marked by us.',
      },
      creed: [
        'People forget. Registers keep the date',
        'A witness remembers that it was in spring. The domain registry remembers the second of March. A suspect has never heard of the company. The commercial register has him as its director for eleven weeks.',
        'Much of a case lies in the open today, scattered over hundreds of sites that know nothing of each other. Gotha gathers it, dates it and puts it in order, and events that nobody had connected stand side by side.',
      ],
      uses: {
        title: 'From one name to a file for court',
        items: [
          ['Accounts', 'One username on more than 80 sites, and two profiles side by side: one owner, or two?'],
          ['Fraud and shell companies', 'Companies that share a director, an address, a phone number or a certificate, although nobody has written it down.'],
          ['Crypto wallets', 'A Bitcoin, Ethereum or TRON address: what it holds, when it was used, and whether OFAC names its owner.'],
          ['Photos', 'The day, the camera and the words on the picture, and the place where the shadow fits.'],
          ['Suspicious letters', 'Who really signed an email, which way it came, and what in it does not fit.'],
          ['Assets', 'Aircraft, ships and land of a person, and of the companies that hold them instead.'],
        ],
      },
      detail: {
        title: 'The court asked where the copy came from',
        text: [
          '142,000 dollars hung on the terms of an auction house, and the page was gone from its site. Two copies of it came before the judges. They threw out both, because nobody could say at first hand where the copies came from.',
          'Press one button in the browser, and Gotha keeps the page you have open: its picture, its words, the address, the time and a SHA-256 checksum. The sentence you marked comes along as a quote.',
          'At the end the whole case leaves as one package that opens on any computer. A prosecutor reads the fact, the page behind it and the way that led there.',
        ],
        go: 'What is in the package',
        exhibits: [
          {
            label: 'US Court of Appeals for the Fifth Circuit, 20 January 2022',
            alt: 'A paragraph of a judgment. Marked are two passages: there was no testimony to authenticate the archived webpage, and a private internet archive falls short of being a source whose accuracy cannot reasonably be questioned.',
          },
        ],
        credit: 'Public domain, marked by us. <a href="/gotha/courses/how-to-save-a-web-page-as-evidence/">The case, and how to save a page</a>.',
      },
      shot: {
        title: 'They will ask where you did not look',
        text: [
          'Every search is written down with its place, its time and its reason. The empty ones as well: 24 places where there was nothing are a part of the answer.',
          'Calls and visits to an archive go into the same list, so the work of months can be read in one go.',
        ],
        alt: 'The list What was searched on the record of Elena Márquez in Gotha: 32 searches, 8 of them with a result and 24 without, and a button to download the list as a table',
        go: 'How the log is kept',
      },
      questions: {
        title: 'Questions from the first hour of a case',
        items: [
          'What was this account called a year ago?',
          'Which company appeared the week the money left?',
          'Where did he stand when he took this picture?',
          'Who is director of both firms?',
        ],
      },
      desks: {
        title: 'Who opens it',
        items: [
          ['Economic crime', 'Sees which companies, addresses and people belong to one scheme.'],
          ['Cybercrime', 'Goes from a domain, a wallet or a username to a name.'],
          ['Asset recovery', 'Finds what is held through a company or a relative.'],
          ['Prosecution', 'Gets facts with their pages, in an order that can be read aloud.'],
        ],
      },
      sources: [
        ['Accounts', 'Public profiles on more than 80 sites, earlier versions of a profile, posts and the pictures in them.'],
        ['Companies', 'Registries of 20 countries and territories, offshore leaks, US court opinions. <a href="/gotha/sources/">By country</a>.'],
        ['Web', 'The age of a domain, its certificates and other sites, IP addresses and Tor exits.'],
        ['Money', 'Bitcoin, Ethereum and TRON, public contracts, sanctions lists.'],
        ['Possessions', 'Eight registers of aircraft, ships of Canada, deeds and tax rolls in the United States, land of companies in France.'],
      ],
      faq: [
        ['How is open source evidence kept?', 'As a copy of the page with a picture, its text, the address, the time and a SHA-256 checksum. The checksum changes when a single letter does, so anybody can test later whether the copy is the same. <a href="/gotha/docs/hand-over-the-evidence/">The package</a> explains how to do it on a Mac, on Windows and on Linux.'],
        ['Can Gotha save pages that need an account?', 'You open the page in your own browser, and <a href="/gotha/docs/save-a-page-as-evidence/">one button</a> hands it to Gotha. That works on X, LinkedIn, Instagram and Facebook as on any other site.'],
        ['How are namesakes kept apart?', 'Every page is weighed against what is already known: the employer, the place, the age, the field of work. Strangers are set aside, and a doubtful page becomes a question to you, with what speaks for it and what against it.'],
        ['Who learns which names we look at?', '{who}'],
        ['How do colleagues share a case?', 'As an evidence package, a report or an <a href="/gotha/docs/export-people-and-networks/">export</a> to a spreadsheet or a graph. Personal details go in only if you tick them. {access}'],
      ],
      ask: 'What is the first name in your case?',
    },
    cyber: {
      title: 'OSINT for cyber threat intelligence · Gotha',
      description: 'OSINT for cyber threat intelligence: look-alike domains, phishing letters, certificates, breaches, and the accounts and companies behind them. Open data only.',
      h1: 'One letter away from your name',
      lead: 'Before the false invoice comes the false domain. Gotha finds the names that look like yours, shows which of them can receive mail, and follows the certificate, the account and the company behind them.',
      demo: 'See a domain check in the demo',
      scene: {
        title: '32 names, one campaign',
        text: [
          'In September 2024 the FBI took over 32 domains. Some were one ending away from a real newspaper, like tagesspiegel[.]co and lemonde[.]ltd.',
          'The agents had customer files and payments. The public books of the internet had noted some of the same ties, free for anybody to read and exact to the second.',
        ],
        go: 'Find the ties step by step',
        photos: [],
        papers: [
          {
            label: 'The affidavit, 4 September 2024',
            alt: 'The top of a court paper: United States of America versus Certain Domains, filed under seal, affidavit in support of seizure warrant. The first paragraph speaks of the seizure of 32 internet domains used for influence campaigns referred to as Doppelganger.',
          },
          {
            label: 'The certificates of lemonde[.]ltd in the public log',
            alt: 'A list of certificates for lemonde.ltd with the start dates marked: April and June 2023, then nothing until 4 September 2024, when the FBI had the name.',
          },
        ],
        line: [
          ['1 second', 'between the registrations of sueddeutsche[.]co and tagesspiegel[.]co'],
          ['3 seconds', 'between grenzezank[.]com and lexomnium[.]com, bought with one payment'],
          ['20:10 to 20:13', 'the minutes in which 18 certificates for three of the names were renewed'],
          ['4 September 2024', 'the day on which all nine names of our lesson got a new certificate. It was the FBI’s'],
        ],
        credit: 'US Department of Justice, public domain, cut. Certificates: crt.sh, marked by us.',
      },
      creed: [
        'An attack is prepared in public',
        'A domain has to be registered. A certificate has to be issued, and the public logs take note of it. A mail server has to be named. An account needs a past.',
        'None of this is secret, and hardly anybody watches it. Gotha reads it from outside, as the other side does, and then takes the step that a feed does not take: from the technical trace to the people and the companies.',
      ],
      uses: {
        title: 'From an indicator to a name',
        items: [
          ['Look-alike domains', 'Registered names that differ from yours by a letter or two, and which of them receive mail.'],
          ['Phishing letters', 'The signature, the way through the servers, the link that leads elsewhere. The letter is read and not stored.'],
          ['Domains, IP addresses, wallets', 'Age, hosting, certificates and neighbours of a domain, Tor exits, and wallets that OFAC has listed.'],
          ['The person behind an account', 'One username on more than 80 sites, and what an account said of itself years ago.'],
          ['Breaches and ransomware', 'Published breaches and the claims of ransomware groups that name a company.'],
          ['Suppliers', 'The open side of a vendor: forged mail, forgotten portals, names that somebody could take over.'],
        ],
      },
      detail: {
        title: 'One username is enough to begin',
        text: [
          'Whoever registers a false domain has an account somewhere, and accounts have a past. Follow one of them from the username to its owner, to what it said of itself ten years ago, and to a letter that does not come from where it claims.',
        ],
        go: 'One owner or two?',
        exhibits: [],
        credit: '',
      },
      shot: {
        title: 'What an attacker sees of you',
        text: [
          'Mail that anybody can forge. A portal from 2019 that still answers. A double of your domain with a mailbox. Gotha reads all of it from open data and the public page.',
          'Each point says what can happen, what helps, and where to see it for yourself. Send it to the person who can close the gap.',
        ],
        alt: 'The security page of Solar Altiplano in Gotha: forged letters are only counted, sites that belong to the company, and three domains that look like its own, two of them able to receive mail',
        go: 'How to read the page Security',
      },
      questions: {
        title: 'Questions before the next campaign',
        items: [
          'Which of our doubles can receive mail tonight?',
          'What else stands on this certificate?',
          'What was this account called last year?',
          'Which supplier can be forged?',
        ],
      },
      desks: {
        title: 'Who opens it',
        items: [
          ['Threat intelligence', 'Turns a domain or a username into a picture of who is behind it.'],
          ['Incident response', 'Reads the letter and the domain while the case is still warm.'],
          ['Brand protection', 'Knows the doubles before the customers do.'],
          ['Third-party risk', 'Looks at a supplier as an attacker would.'],
        ],
      },
      sources: [
        ['Domains', 'Registration data, DNS, certificate logs, hosting, earlier versions of a site.'],
        ['Mail', 'DMARC, SPF and DKIM, the signature of a letter and the way it came.'],
        ['Incidents', 'Published breaches of Have I Been Pwned, claims of ransomware groups.'],
        ['Accounts', 'Public profiles on more than 80 sites, posts, earlier names.'],
        ['Money and companies', 'Crypto wallets, sanctions lists, company registries of 20 countries and territories. <a href="/gotha/sources/">By country</a>.'],
      ],
      faq: [
        ['Does Gotha scan the systems it looks at?', 'It reads open data: DNS, certificate logs, registration data, public pages and published lists. No ports are scanned and nothing is tried out, so a supplier or a competitor can be looked at as well. The lesson on <a href="/gotha/courses/how-to-see-what-a-company-exposes-online/">what a company exposes online</a> shows the method by hand.'],
        ['How are look-alike domains found?', 'Gotha forms the names that are easily mistaken for yours, by a doubled letter, a swapped letter or a figure in place of one, and asks which of them are registered and which receive mail. It marks those that share a certificate, and looks for them again when a <a href="/gotha/docs/check-an-email/">letter</a> comes in.'],
        ['Can it watch a domain?', 'Yes. The check of a company on record is repeated every 30 days, or as often as you choose, and a new double, breach or claim comes up under <a href="/gotha/docs/history-and-changes/">What\'s new</a>. A Telegram bot of your own can tell you that something was found.'],
        ['How do findings get into our tools?', 'As a spreadsheet, as plain tables, or as a graph for Gephi, yEd and Cytoscape. See <a href="/gotha/docs/export-people-and-networks/">Export</a>.'],
        ['Is it an alternative to Maltego?', 'For many jobs, yes: link analysis, domains, accounts and companies, with a source for every line. <a href="/blog/maltego-alternatives/">Maltego alternatives</a> sorts the tools by the job, ours among them. {access}'],
      ],
      ask: 'What does your domain look like from outside?',
    },
    banking: {
      title: 'OSINT for banks: KYB, AML, beneficial owners · Gotha',
      description: 'OSINT for banks: see who stands behind a 24% holding, screen clients against six official lists every day, and keep the proof for compliance, credit and audit.',
      h1: '44.95 percent is a number somebody chose',
      lead: 'Where the rule says 50, a stake ends at 44.95. Where the law asks at 25, it ends at 24. Gotha looks behind every shareholder, shows where the lines meet, and holds the names against the sanctions lists every day.',
      demo: 'Read a report in the demo',
      scene: {
        title: 'Blocked, and on no list',
        text: [
          'The largest alumina refinery in the European Union stands on the Shannon, in the west of Ireland. On 6 April 2018 it was blocked under American sanctions. Whoever searched the list for its name found nothing.',
          'Its owner had been listed, and the owner held all of it. A search by name ends at the name. A chain of owners goes on.',
        ],
        go: 'Do the sums step by step',
        photos: [
          {
            label: 'Aughinish, Ireland, 28 June 2018',
            alt: 'A satellite view of an estuary at low tide. A refinery with white and rust-red buildings stands on a point of land, a long jetty runs out from it, and south of it lie large red basins among green fields.',
          },
        ],
        papers: [
          {
            label: 'The rule: guidance of the US Treasury, 2014',
            alt: 'A paragraph of a printed guidance. Any entity owned in the aggregate, directly or indirectly, 50 percent or more by one or more blocked persons is itself considered to be a blocked person, regardless of whether the entity itself is listed.',
          },
          {
            label: 'The deal: letter of the Treasury to Congress, 19 December 2018',
            alt: 'Four printed lines. The stake in En+ will be reduced from approximately 70 percent to 44.95 percent, and it cannot be increased in the future.',
          },
        ],
        line: [
          ['6 April 2018', 'Rusal goes on the list. Its refinery does not, and is blocked all the same'],
          ['50 percent', 'From this stake on a company counts as blocked, named or not'],
          ['44.95 percent', 'The stake that remains at the top of the chain after the deal'],
          ['27 January 2019', 'Rusal comes off the list, and the refinery is free'],
        ],
        credit: 'Contains modified Copernicus Sentinel data 2018, cut and brightened. Papers: US Treasury, public domain, marked by us.',
      },
      creed: [
        'The client filled in the form',
        'The chart of the structure comes from the client. So do the list of owners, the purpose of the account and the name of the director. Whoever asks only the client gets the answer of the client.',
        'Gotha asks everybody else: the registers of other countries, the courts, the contract registers, the offshore papers, the press in the language of the place. Then you hold two versions, and the difference between them is where your questions begin.',
      ],
      uses: {
        title: 'From onboarding to the credit committee',
        items: [
          ['KYB and onboarding', 'Who the company is, who runs it and who owns it, from the register and not from the brochure.'],
          ['Beneficial owners', 'The owners behind the owners, up to three steps, and the one person in whom several of them meet.'],
          ['Sanctions, every day', 'All clients on record against six lists, once a day. A new entry is waiting for you in the morning.'],
          ['Credit decisions', 'Lawsuits over unpaid bills, overdue accounts, fines and the mood of the press, before the committee meets.'],
          ['Politically exposed clients', 'Positions, family, companies, gifts and property for those who need a longer look.'],
          ['Invoice and transfer fraud', 'The letter with the new account number: who signed it, and whose domain it really is.'],
        ],
      },
      detail: {
        title: 'A name is not a match',
        text: [
          'A man wanted to buy a car and was told that he stood on a terrorist list. He did not. Somebody had compared first and last names and nothing else. In the end the case had 8,185 people in it.',
          'Gotha compares the year of birth, the country, the number in the register and the address, and says what fits and what does not. A weak match becomes a question to you.',
          'It does so every day, with all six lists. A yearly review sleeps for 364.',
        ],
        go: 'How changes are found',
        exhibits: [
          {
            label: 'US Supreme Court, TransUnion v. Ramirez, 25 June 2021',
            alt: 'A paragraph of a judgment. One sentence is marked: TransUnion did not compare any data other than first and last names. It goes on that the product generated many false positives.',
          },
        ],
        credit: 'Public domain, marked by us. <a href="/gotha/courses/how-to-tell-two-people-with-the-same-name-apart/">How to tell two people with one name apart</a>.',
      },
      shot: {
        title: 'A level that two analysts would both reach',
        text: [
          'Fixed rules set the level of risk, so the same findings always give the same result. Every one of them has a number, and the number leads to the source.',
          'The analysis is written from these numbered facts. A sentence without one does not stay. What was not checked is named as well, and the questions to ask the client are ready for the meeting.',
        ],
        alt: 'Part of a due diligence report in Gotha: two suppliers sued over late payments, a fine, and an analysis whose sentences cite numbered facts',
        go: 'Read the whole report',
      },
      questions: {
        title: 'Questions before the account is opened',
        items: [
          'Who owns the 24 percent that nobody asked about?',
          'Which of our clients share this director?',
          'Has the borrower been in court over unpaid bills?',
          'What has happened since the last review?',
        ],
      },
      desks: {
        title: 'Who opens it',
        items: [
          ['Onboarding', 'Knows the structure before the client explains it.'],
          ['Compliance', 'Hears of a new listing within a day.'],
          ['Credit', 'Reads what the balance sheet of the borrower leaves out.'],
          ['Internal audit', 'Follows a decision back to the page it rested on.'],
        ],
      },
      sources: [
        ['Owners', 'Registries of 20 countries and territories, the LEI index, persons with significant control in the United Kingdom, beneficial owners in Estonia. <a href="/gotha/sources/">By country</a>.'],
        ['Sanctions', 'The UN, the US, the EU, the United Kingdom and Canada, US export control, and with a key OpenSanctions.'],
        ['Disputes', 'US court opinions, notices and settlements of US agencies, offshore leaks.'],
        ['Business', 'Public contracts, recalls, filings at the SEC, overdue accounts where a register marks them.'],
        ['Press', 'News in the language of the country, each article weighed by who says it.'],
      ],
      faq: [
        ['Which sanctions lists are checked, and how often?', 'Six: {lists}. They are downloaded whole and compared with all your records once a day, in your own copy. What was not there the day before stands under <a href="/gotha/docs/history-and-changes/">What\'s new</a>.'],
        ['Where do the beneficial owners come from?', 'From the registers that publish them, such as those of the United Kingdom and Estonia, from parents and subsidiaries in the LEI index, and from documents that you <a href="/gotha/docs/read-a-document/">give Gotha to read</a>. The table of <a href="/blog/beneficial-ownership-register-by-country/">ownership registers by country</a> shows where the door is open.'],
        ['How does a level of risk come about?', 'By fixed rules from the findings: a listing, a closed company, a lawsuit, a fine, overdue accounts. <a href="/gotha/docs/due-diligence-report/">The report</a> names every finding with its source, so the level can be traced and defended.'],
        ['What happens when a name matches by chance?', 'Gotha compares the year of birth, the country, the number in the register and the address, and says what fits and what does not. A weak match becomes a question to you and not an alarm. Your answer is remembered.'],
        ['What can we show an auditor?', 'The report as a PDF, the <a href="/gotha/docs/hand-over-the-evidence/">evidence package</a> with the saved pages, and the list of everything that was searched, by day. {access}'],
      ],
      ask: 'Which client would you look at again?',
    },
    insurance: {
      title: 'OSINT for insurance: claims and underwriting · Gotha',
      description: 'OSINT for insurers: find claims that share a director, an office or a photo, date the picture of the damage, and know a company before you write the policy.',
      h1: 'Every loss has a witness',
      lead: 'A satellite over the canal, the clock in a camera, a date in a register. Gotha puts the claim beside the public record and shows where the two part ways.',
      demo: 'See hidden links in the demo',
      scene: {
        title: 'Three versions of one morning',
        text: [
          'For six days the Ever Given lay across the Suez Canal. On the morning of 29 March 2021 she was afloat, said a shipping agent. She had turned, said the canal authority. She was not afloat, said her owner.',
          'At 10:41 a satellite went over. It had no interest in the matter, and its picture is free.',
        ],
        go: 'Measure the picture yourself',
        photos: [
          {
            label: 'The canal near Suez',
            alt: 'A satellite picture of the Suez Canal between dark green fields and bright desert. A long ship with white containers lies across it from bank to bank.',
          },
          { label: '24 March 2021', alt: 'The ship from close above, across the canal from bank to bank, with rows of containers visible' },
          {
            label: '29 March, 10:41',
            alt: 'The same place five days later. The stern of the ship has moved away from the western bank, the bow still touches the eastern one.',
          },
        ],
        papers: [],
        line: [
          ['07:31', 'A news site reports that the ship is afloat'],
          ['102 metres', 'from the stern to the shore, says the canal authority'],
          ['10:41', 'The picture: 106 metres, and the bow still at the bank'],
          ['15:05', 'The ship comes free, says the accident report two years later'],
        ],
        credit: 'Contains modified Copernicus Sentinel data 2021, brightened. The ship is 400 metres long.',
      },
      creed: [
        'Every claim arrives alone',
        'One file, one adjuster, one loss. Taken alone, each of them is plausible. A ring lives on that: it counts on nobody laying the files side by side.',
        'Gotha lays them side by side. A director who returns, an office that four companies share, a phone number, a camera: what appears twice comes to the top, with the page on which it was found. Honest clients are paid sooner, because you know where to look.',
      ],
      uses: {
        title: 'From the proposal to the payout',
        items: [
          ['Claims that belong together', 'Companies and people from different files that share a director, an address, a phone number or an account.'],
          ['Pictures of the damage', 'When a photo was taken and with which camera, and whether one of your records already has it.'],
          ['Underwriting', 'Owners, lawsuits, fines, recalls and the press for a company, before the premium is set.'],
          ['Ghost brokers', 'A website from last month, an account without a past, a company that no register knows.'],
          ['Aircraft, yachts, buildings', 'Who owns the thing that is insured, since when, and through which company.'],
          ['The file for the lawyer', 'Facts, pages, pictures and checksums in one package that opens without Gotha.'],
        ],
      },
      detail: {
        title: 'The camera said 05:30. The sun said 11:33',
        text: [
          'The shadow is that of the Eiffel Tower. By the file it is half past five in the morning of 17 December 2005, and at that hour Paris would be dark. The clock in the camera was six hours slow, as if it had just come over from New York.',
          'A photo brings a file along, and the file often knows the day, the camera and the city. Gotha reads them, and a shadow tests them. Then the damage has a date, and you can put it beside the day on which the policy began.',
          'The camera has a number, too. When two claims from two cities were photographed with the same one, somebody has to explain it.',
        ],
        go: 'What a picture file says',
        exhibits: [{ alt: 'Paris from above. A wide shadow falls across the houses, and almost in line with it a single tall building stands on the horizon.' }],
        credit: 'Photo: Brian Jeffery Beggerly, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>, cut. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">How the hour was found</a>.',
      },
      shot: {
        title: 'The caption says one thing, the shadow another',
        text: [
          'Where the file is silent, the picture still speaks. A quay, four yachts and a round building fix the place. The length of a shadow fixes the hour.',
        ],
        alt: 'A photo in three steps in Gotha',
        go: 'How a place is found',
      },
      questions: {
        title: 'Questions before the money leaves',
        items: [
          'Which other claims know this address?',
          'Was this roof already broken in spring?',
          'Who owned the company a month before the fire?',
          'Since when does this broker exist?',
        ],
      },
      desks: {
        title: 'Who opens it',
        items: [
          ['Special investigations', 'Sees the ring behind single claims, and can show every tie.'],
          ['Claims', 'Checks a company, a photo or a letter in minutes, and pays what is clear.'],
          ['Underwriting', 'Knows owners, disputes and fines before naming a price.'],
          ['Portfolio and reinsurance', 'Hears when an insured company changes hands, is sued or is listed.'],
        ],
      },
      sources: [
        ['Companies', 'Registries of 20 countries and territories with directors, owners and dates. <a href="/gotha/sources/">By country</a>.'],
        ['Disputes', 'US court opinions, regulators, recalls of food, drugs and devices, the press in the language of the country.'],
        ['Pictures', 'The file of a photo, the number of the camera, words on the picture, shadow and sun, satellite maps.'],
        ['Traces', 'The age of a website, its certificates, accounts, phone numbers, signatures of letters.'],
        ['Possessions', 'Eight registers of aircraft, ships of Canada, deeds and tax rolls in the United States, land of companies in France.'],
      ],
      faq: [
        ['How does Gotha connect two claims?', 'Put the companies and people of each claim on record, or let Gotha <a href="/gotha/docs/read-a-document/">read the documents</a>. It looks them up in registers and on the web, and compares everything they have: directors, addresses, phone numbers, accounts, certificates, pictures. What they share comes up under <a href="/gotha/docs/hidden-links/">Hidden links</a>.'],
        ['Can one tell when a photo of the damage was taken?', 'Often. The original file holds the time, the camera and its number, and sometimes the place. After a messenger these are gone, and the <a href="/gotha/docs/where-a-photo-was-taken/">shadow and the surroundings</a> take over. Ask for the original, and keep the checksum.'],
        ['Is it for underwriting as well?', 'Yes. A <a href="/gotha/docs/due-diligence-report/">report</a> on a company takes seconds once the checks are made: owners, sanctions, courts, regulators, recalls and press, with a level set by fixed rules and questions to ask before you sign.'],
        ['Does it see changes during the term?', 'Every record is compared with the sanctions lists each day, and the other free checks are made again every 30 days. A new owner, a lawsuit or a contract comes up by itself.'],
        ['Where does it run?', '{access}'],
      ],
      ask: 'Which claim keeps coming back to you?',
    },
  },
};

export default en;
