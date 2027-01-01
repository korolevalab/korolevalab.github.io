/** The words of the pages under /gotha/industries/ in French. English (en.ts) sets the shape. */
import type { IndustryWords } from './en';

const fr: IndustryWords = {
  shared: {
    lists: 'les listes des Nations unies, des États-Unis, de l’Union européenne, du Royaume-Uni et du Canada, et les listes américaines de contrôle des exportations',
    access: 'Gotha s’ouvre dans le navigateur, et chacun a sa propre copie. Sur Mac, c’est aussi une application, et les fiches sont alors des fichiers sur cet ordinateur. L’accès se fait sur demande, et la <a href="/gotha/demo/">démo</a> est ouverte à tous.',
    who: 'Les listes de sanctions et sept des huit registres d’avions sont téléchargés en entier et consultés dans votre propre copie\u00a0: ceux qui les publient n’apprennent rien de votre question. Les registres interrogés en direct et les services de recherche reçoivent le nom que vous cherchez. Les textes sont lus par le modèle de langage que vous connectez vous-même.',
  },
  ui: {
    reads: 'Ce que Gotha lit pour vous',
    faq: 'Les questions qu’on nous pose',
    method: 'Essayez la méthode vous-même',
    note: 'Les leçons sont en anglais.',
    others: 'Autres métiers, mêmes registres',
    credit: 'Photo du pétrolier\u00a0: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, recadrée. Pas de tir\u00a0: National Geospatial-Intelligence Agency des États-Unis. Les vues depuis l’espace contiennent des données Copernicus Sentinel modifiées de 2018, 2021 et 2024.',
  },
  hub: {
    title: 'OSINT par secteur\u00a0: État, police, banque, assurance · Gotha',
    description: 'Comment six secteurs utilisent l’OSINT avec Gotha\u00a0: secteur public, défense et sécurité nationale, police, renseignement cyber, banque et assurance.',
    h1: 'Six métiers, une question',
    lead: 'Qui se trouve derrière le nom\u00a0? Un ministère le demande avant de payer, une banque avant de prêter, un enquêteur quand tout a déjà mal tourné. Gotha leur répond à tous à partir des sources publiques, preuves à l’appui.',
    demo: 'Entrer dans la démo',
    creed: [
      'Les registres sont les mêmes. La raison de les ouvrir, non',
      'Une société à dirigeant unique est un candidat à un marché pour l’un, un emprunteur pour l’autre, une piste pour le troisième. Tous ouvrent le même registre. Ce qui change, c’est la question d’après, et l’urgence de la réponse.',
      'Chaque page commence donc par un cas réel, puis montre quelles vérifications y répondent, quelles sources elles lisent et ce que vous pouvez remettre à la fin.',
    ],
    matrix: {
      title: 'Ce que chaque métier ouvre en premier',
      head: 'Sources',
      first: 'consulté en premier',
      also: 'consulté aussi',
      rows: [
        'Registres d’entreprises et propriétaires',
        'Sanctions et contrôle des exportations',
        'Marchés publics, subventions, lobbying',
        'Tribunaux, régulateurs, presse',
        'Avions, navires et terres',
        'Domaines, e-mails, fuites de données',
        'Comptes et publications',
        'Photos et lieux',
      ],
    },
    steps: {
      title: 'Une méthode, la même pour tous',
      items: [
        ['Demander', 'Un nom, un numéro de société, un domaine, une photo, un e-mail. Un seul champ accepte tout et annonce ce qui va se passer.'],
        ['Vérifier', 'Dix vérifications avancent côte à côte\u00a0: registres, sanctions, tribunaux, presse, fuites offshore. Les homonymes sont écartés.'],
        ['Relier', 'Propriétaires, conseils d’administration, adresses, argent et famille forment un seul réseau, même là où personne n’a consigné le lien.'],
        ['Remettre', 'Un rapport aux faits numérotés, ou un dossier avec toutes les pages qui se trouvent derrière. Il s’ouvre sans Gotha.'],
      ],
    },
    asks: {
      title: 'Ce qu’une organisation demande avant de commencer',
      items: [
        ['Une copie à soi', 'Chaque personne qui se connecte a sa base de données, ses fichiers et ses clés, derrière un mot de passe et, si vous le souhaitez, un code de votre téléphone.'],
        ['Dans le navigateur ou sur Mac', 'Dans le navigateur, rien à installer. Sur Mac, les fiches sont des fichiers sur votre propre ordinateur, et un seul fichier les fait passer de l’un à l’autre.'],
        ['Les listes à domicile', 'Les listes officielles de sanctions sont téléchargées en entier et comparées dans votre copie\u00a0: ceux qui les publient n’apprennent pas qui vous regardez.'],
        ['Votre modèle de langage', 'Vous connectez le modèle de votre choix et vous choisissez ce qu’il lit. Les registres, les listes de sanctions et les vérifications régulières sont gratuits.'],
        ['Preuves comprises', 'Chaque fait a une source, une copie datée et les mots sur lesquels il repose. Chaque recherche est consignée, même celle qui n’a rien trouvé.'],
        ['Vers vos autres outils', 'Les rapports en PDF, les preuves en archive ZIP, les fiches en tableur, les réseaux pour Gephi, yEd et Cytoscape.'],
      ],
    },
    ask: 'Quel métier est le vôtre\u00a0?',
  },
  pages: {
    government: {
      title: 'OSINT pour le secteur public et les marchés publics · Gotha',
      description: 'Vérifiez candidats, propriétaires et conflits d’intérêts avant que l’argent public ne parte\u00a0: registres, marchés, lobbying, sanctions, et preuves pour l’audit.',
      h1: 'L’argent public laisse des traces',
      lead: 'Qui répond à l’appel d’offres, à qui appartient le candidat, et qui siège des deux côtés de la table. Gotha est un logiciel d’OSINT\u00a0: il lit les registres d’entreprises, les registres de marchés publics et la presse, et dessine les liens entre un budget et les personnes qui se trouvent derrière.',
      demo: 'Voir les liens cachés dans la démo',
      scene: {
        title: 'Un paiement par carte, 1\u00a0108 matelas',
        text: [
          'En janvier 2025, une ville du nord du Brésil a payé par carte 1,6 million de reais à un grossiste alimentaire. Prise seule, la ligne du tableau fédéral a tout d’un scandale.',
          'Le contrat se trouve dans un autre registre. Il portait sur de la nourriture, du savon et de la literie pour des familles, après de fortes pluies. Chaque document connaît une partie de l’histoire. Il les faut tous pour la raconter.',
        ],
        go: 'Suivre le paiement étape par étape',
        photos: [
          {
            label: 'São Miguel do Guamá, Brésil, 18 juillet 2024',
            bar: '2 km',
            alt: 'Une image satellite d’une ville aux toits rouges, au bord d’une rivière brune qui serpente dans une forêt vert sombre',
          },
        ],
        papers: [
          {
            label: 'Le contrat\u00a0: paniers alimentaires, kits de nettoyage et d’hygiène et literie, pour des familles touchées par de fortes pluies',
            alt: 'La première clause d’un contrat en portugais. Elle énumère des paniers alimentaires, des kits de nettoyage, des kits d’hygiène et de la literie pour les familles de la ville touchées par de fortes pluies.',
          },
          {
            label: 'Sa deuxième page\u00a0: 1\u00a0108 matelas à 415 reais',
            alt: 'Cinq lignes d’une liste en caractères de machine à écrire\u00a0: matelas, couvertures, taies d’oreiller, draps et oreillers, avec les quantités et les prix',
          },
        ],
        line: [
          ['29 novembre 2024', 'L’appel d’offres prévoit de payer 2\u00a0484\u00a0967 reais'],
          ['3 janvier 2025', 'Le contrat dit 1\u00a0896\u00a0054'],
          ['17 janvier 2025', 'La carte paie 1\u00a0593\u00a0082'],
          ['302\u00a0972 reais', 'L’écart entre les deux derniers montants, et la prochaine question'],
        ],
        credit: 'Contient des données Copernicus Sentinel modifiées de 2024. Documents\u00a0: Portal da Transparência et PNCP, le registre des marchés publics du Brésil.',
      },
      creed: [
        'Un marché truqué est impeccable sur le papier',
        'Trois offres, trois en-têtes, trois signatures. Tout est en ordre dans le dossier, car le dossier a été fait pour être regardé. Ce qui le trahit se trouve ailleurs\u00a0: dans un registre du commerce deux pays plus loin, dans une vieille liste d’administrateurs, dans un faire-part de mariage.',
        'Gotha réunit ces lieux sur une même table, tant que le contrat peut encore être arrêté. Pour chaque lien, il montre où c’est écrit. La question au candidat peut donc être posée à voix haute.',
      ],
      uses: {
        title: 'De la première offre au dernier contrôle',
        items: [
          ['Les candidats avant l’attribution', 'Propriétaires, organes de direction, tribunaux, sanctions et presse pour chaque candidat, dans un rapport à part.'],
          ['Les offres qui se connaissent', 'Le même dirigeant, la même adresse, le même téléphone ou le même compte dans deux offres qui ne devraient rien avoir en commun.'],
          ['Conflits d’intérêts', 'Les mandats, les participations, les cadeaux et les liens de famille de ceux qui décident, chacun avec sa source.'],
          ['Subventions et marchés', 'Ce qu’un bénéficiaire a déjà obtenu\u00a0: contrats et subventions fédéraux des États-Unis depuis 2007, marchés dans l’UE, contrats au Royaume-Uni.'],
          ['Déclarations de patrimoine', 'Les avions, les navires et les terres d’une personne, et des sociétés qui les détiennent à sa place.'],
          ['Le dossier pour l’auditeur', 'Chaque fait avec sa citation, sa page enregistrée et le jour, dans un seul dossier qui s’ouvre sans Gotha.'],
        ],
      },
      detail: {
        title: '89\u00a0054 sociétés derrière une seule porte',
        text: [
          'Deux candidats domiciliés à cette adresse n’ont peut-être en commun qu’une boîte aux lettres. Deux candidats qui partagent une grange dans le Devon ont des explications à donner.',
          'Gotha compare les dirigeants, les adresses, les comptes et les certificats de tous les participants à un appel d’offres, et un point commun rare pèse plus qu’un point commun banal. Ce qui reste en haut de la liste mérite une question au candidat.',
        ],
        go: 'Comment Gotha trouve les liens cachés',
        exhibits: [
          { label: 'Shelton Street, Londres', alt: 'Le rez-de-chaussée violet foncé d’une maison de brique dans une rue étroite, avec une porte noire' },
          {
            label: 'Sociétés actives du 71 au 75 Shelton Street, 31 décembre 2026',
            alt: 'Une recherche dans le registre britannique\u00a0: 89\u00a0054 résultats. Seuls 10\u00a0000 peuvent être affichés.',
          },
          {
            label: 'GOV.UK, 24 septembre 2026',
            alt: 'Un communiqué de presse\u00a0: sept sociétés liées entre elles ont été fermées après une enquête de l’Insolvency Service avec Companies House. Elles semblaient sans rapport, jusqu’à ce qu’une enquête commune révèle des soupçons semblables sur leur conduite.',
          },
        ],
        credit: 'Photo\u00a0: Maggie Jones, domaine public, recadrée. La maison aux sociétés se trouve à l’autre bout de la rue. Registre\u00a0: Companies House. Communiqué\u00a0: <a href="https://www.gov.uk/government/news/seven-linked-companies-shut-down-after-insolvency-service-investigation-with-companies-house">GOV.UK</a>, Open Government Licence v3.0.',
      },
      shot: {
        title: 'Puis confrontez la déclaration à la carte',
        text: [
          'Dans notre exemple, un vice-ministre déclare un seul appartement de 84 mètres carrés. Le registre foncier français connaît une villa au bord de la mer, achetée par une société pour 18,4 millions d’euros.',
          'Derrière la société, il y a une holding aux îles Vierges britanniques, et derrière la holding, la fille du vice-ministre, étudiante. Chaque étape a sa source, et la parcelle est posée sur une vraie photo aérienne.',
        ],
        alt: 'La page Property (biens) de Gotha\u00a0: une villa au bord de la mer sur une photo aérienne, avec le contour de sa parcelle, et à côté la chaîne des propriétaires, d’une société et d’une holding jusqu’à la fille d’un vice-ministre',
        go: 'Voir toute l’histoire, trouvaille par trouvaille',
      },
      questions: {
        title: 'Les questions à poser la veille de la signature',
        items: [
          'Quels sont les deux candidats qui partagent une adresse\u00a0?',
          'Qui siégeait au conseil avant le changement de nom\u00a0?',
          'Qui a acheté le terrain avant l’annonce de la route\u00a0?',
          'Qui a gagné la dernière fois, et face à qui\u00a0?',
        ],
      },
      desks: {
        title: 'Qui s’en sert',
        items: [
          ['Commande publique', 'Vérifie chaque candidat tant que l’appel d’offres est encore ouvert.'],
          ['Audit', 'Remonte d’une ligne du budget jusqu’au dernier propriétaire.'],
          ['Probité', 'Confronte une déclaration aux registres des sociétés, des terres et des avions.'],
          ['Service des subventions', 'Examine un bénéficiaire avant le premier versement, et apprend quand quelque chose change.'],
        ],
      },
      sources: [
        ['Marchés', 'USAspending, TED pour l’Union européenne, Contracts Finder pour le Royaume-Uni, SECOP II pour la Colombie.'],
        ['Sociétés', 'Les registres de 20 pays et territoires et l’index mondial des LEI. <a href="/gotha/sources/">Tous, pays par pays</a>.'],
        ['Influence', 'Les déclarations de lobbying et les dons électoraux aux États-Unis, les cadeaux aux membres de la Chambre des communes, et LittleSis.'],
        ['Biens', 'Huit registres d’avions, les navires du Canada, les actes de vente de New York, les rôles fonciers d’États américains, le foncier des sociétés en France.'],
        ['Alertes', 'Les listes de sanctions, les tribunaux et les régulateurs américains, les fuites offshore, et la presse dans la langue du pays.'],
      ],
      faq: [
        ['Comment Gotha trouve-t-il des liens entre les candidats\u00a0?', 'Saisissez les candidats comme sociétés et laissez Gotha lire leurs registres, leurs sites et la presse. Il compare ensuite les dirigeants, les adresses, les numéros de téléphone, les comptes et les certificats, et présente chaque paire qui partage quelque chose sous <a href="/gotha/docs/hidden-links/">Hidden links</a> (liens cachés), avec un poids et une source. Un point commun rare pèse plus qu’un point commun banal.'],
        ['Quels pays couvre-t-il\u00a0?', 'Les registres d’entreprises de 20 pays et territoires, du Royaume-Uni, de la France et de la Norvège au Brésil, à Singapour et à Taïwan, et l’index des LEI pour le monde entier. La presse est consultée dans la langue du pays. La page <a href="/gotha/sources/">Registres</a> dit ce que publie chacun.'],
        ['Peut-il s’intéresser à des responsables publics\u00a0?', 'Oui. Il réunit les fonctions, les sociétés, les participations, les cadeaux et les biens, et suit l’<a href="/gotha/docs/influence/">influence</a> autour d’une personne. Avec une clé OpenSanctions, il dit aussi qui compte parmi les personnes politiquement exposées.'],
        ['Le résultat tiendra-t-il face à un audit\u00a0?', 'Chaque fait porte sa source, une copie datée de la page et les mots sur lesquels il repose. La liste des recherches montre aussi où rien n’a été trouvé. Un auditeur peut suivre le travail sans interroger la personne qui l’a fait.'],
        ['De quoi a-t-on besoin pour commencer\u00a0?', 'Du nom d’une société ou de son numéro. {access}'],
      ],
      ask: 'Quel appel d’offres ouvririez-vous en premier\u00a0?',
    },
    defence: {
      title: 'OSINT pour la défense et la sécurité nationale · Gotha',
      description: 'Logiciel d’OSINT pour la défense\u00a0: à qui appartient un fournisseur, contrôle des exportations, sanctions, avions, influence étrangère, chaque étape consignée.',
      h1: 'Le quatrième nom derrière le fournisseur',
      lead: 'La pièce vient d’un pays ami. L’argent qui se trouve derrière vient peut-être d’un autre. Gotha suit les fournisseurs, les propriétaires et les avions par-delà les frontières, et confronte chaque nom rencontré en chemin aux listes de sanctions et de contrôle des exportations.',
      demo: 'Ouvrir un réseau dans la démo',
      scene: {
        title: 'Une puce britannique, un propriétaire à Shanghai',
        text: [
          'Nexperia fabrique de petites puces bon marché, pour les machines à café et pour les voitures. Quand elles ont cessé d’arriver, à l’automne 2025, Honda a arrêté une usine au Mexique.',
          'Certaines commencent leur vie près de Manchester. Qui contrôle la société installée là-bas\u00a0? Personne, dit le registre britannique. Une cour d’Amsterdam et un rapport annuel en chinois ont une réponse plus longue.',
        ],
        go: 'Remonter jusqu’au propriétaire étape par étape',
        photos: [
          {
            label: 'La puce, dans une machine à café',
            alt: 'Un circuit imprimé vert avec des boutons-poussoirs et de petites puces noires. Des lettres blanches indiquent en anglais\u00a0: espresso, marche et arrêt, arôme, vapeur et eau.',
          },
          { label: 'Nimègue', alt: 'Une tour de bureaux sombre, légèrement coudée en son milieu, sous un ciel bleu' },
          { label: 'Hong Kong', alt: 'Une très haute tour de bureaux au sommet doré et pointu, au-dessus d’une ville portuaire dans la brume' },
        ],
        papers: [
          {
            label: 'Companies House à propos de Nexperia UK, 31 décembre 2026',
            alt: 'Une inscription du registre britannique\u00a0: la société sait, ou a des motifs raisonnables de croire, qu’elle n’a ni personne ni entité juridique pertinente à déclarer au registre.',
          },
          {
            label: 'Cour d’appel d’Amsterdam, octobre 2025\u00a0: Yuching est l’unique actionnaire de Nexperia Holding, et Wingtech détient Yuching',
            alt: 'Un paragraphe d’une décision en néerlandais. Les mots surlignés disent que Yuching est l’unique actionnaire de Nexperia Holding et que toutes les actions de Yuching sont détenues indirectement par Wingtech.',
          },
        ],
        line: [
          ['Hazel Grove', 'Nexperia UK Ltd. Le registre ne nomme aucun propriétaire'],
          ['Nimègue', 'Nexperia B.V., et au-dessus Nexperia Holding'],
          ['Hong Kong', 'Yuching Holding Ltd. En octobre 2025, une cour a confié ses droits de vote à un administrateur'],
          ['Shanghai', 'Wingtech Technology, <a href="https://www.nexperia.com/about/news-events/press-releases/Nexperia-s-response-on-announcement-of-US-Government-regarding-Wingtech">ajoutée à l’Entity List américaine</a> en décembre 2024'],
        ],
        credit: 'Photos, toutes recadrées, nos versions sous les mêmes licences\u00a0: Raimond Spekking, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>\u00a0; Michielverbeek, CC BY-SA 4.0\u00a0; Baycrest, <a href="https://creativecommons.org/licenses/by-sa/2.5/">CC BY-SA 2.5</a>. Surligné par nos soins.',
      },
      creed: [
        'Personne n’expédie sous le nom qui est sur la liste',
        'Une société inscrite sur une liste sait que son nom est grillé. La commande vient donc d’une jeune maison de négoce, le paiement d’un pays tiers, et la signature d’un dirigeant dont personne n’a entendu parler. Pris séparément, chacun passe.',
        'Certaines choses sont plus difficiles à changer\u00a0: un propriétaire, le numéro de série d’un avion, le certificat d’un site, les quelques personnes qui vont de conseil en conseil. C’est là que Gotha regarde.',
      ],
      uses: {
        title: 'De la pièce détachée à la piste d’envol',
        items: [
          ['Chaînes d’approvisionnement', 'À qui appartient le fournisseur, à qui appartient son propriétaire, et si l’un d’eux figure sur une liste. L’un après l’autre, par-delà les frontières.'],
          ['Contrôle des exportations', 'Les utilisateurs finaux et les intermédiaires face aux listes américaines de contrôle des exportations et aux listes de sanctions de cinq autorités, de nouveau chaque jour.'],
          ['Influence étrangère', 'Lobbying, dons, cadeaux, sièges dans les conseils\u00a0: qui paie, qui parle, et ce qui lie les deux.'],
          ['Avions', 'Huit registres côte à côte. Une nouvelle immatriculation ne cache pas une vieille cellule.'],
          ['Où une photo a été prise', 'Une ombre, la hauteur du soleil et une carte satellite font d’une photo un lieu sur le terrain.'],
          ['De votre côté de la clôture', 'Ce que les sites et la messagerie d’un sous-traitant montrent à quiconque regarde.'],
        ],
      },
      detail: {
        title: 'Un pas de tir brûlé, aucune date',
        text: [
          'En août 2019, un président américain a publié cette image d’un pas de tir en Iran. Il n’a pas dit quand elle avait été prise. L’ombre d’un mât le dit\u00a0: entre 9\u00a0h\u00a035 et 10\u00a0h\u00a000, temps universel. Ces jours-là, un satellite ne s’est trouvé au bon endroit qu’une seule fois, le 29 août à 9\u00a0h\u00a044.',
          'Dans Gotha, une ombre demande trois clics\u00a0: le sommet, le pied et le bout. Indiquez le lieu et le jour, et il dit à quelles heures le soleil était à cette hauteur. Si cela n’est jamais arrivé, c’est que le jour ou le lieu est faux.',
        ],
        go: 'L’heure et le lieu d’après une ombre',
        exhibits: [
          {
            alt: 'Un pas de tir rond dans un désert, vu d’en haut. Une partie est noircie par le feu, des étiquettes signalent des véhicules et une tour endommagés, et de minces mâts projettent leur ombre.',
          },
        ],
        credit: 'National Geospatial-Intelligence Agency des États-Unis, domaine public. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Comment l’heure a été trouvée</a>.',
      },
      shot: {
        title: 'Les mêmes sociétés, sur une carte',
        text: [
          'Les sociétés d’une même enquête, chacune à sa place, sur des images satellite. Un groupe serré dans une petite ville dit ce qu’aucun tableau n’aurait dit.',
          'Cliquez sur un nom pour ouvrir sa fiche. Les personnes ont leur propre carte.',
        ],
        alt: 'La page Map (carte) de Gotha\u00a0: huit sociétés d’une même enquête, à leur place en Amérique du Nord, en Amérique du Sud et en Europe, sur des images satellite, avec une liste à côté de la carte',
        go: 'Ouvrir la carte dans la démo',
      },
      questions: {
        title: 'Les questions qui n’entrent pas dans un moteur de recherche',
        items: [
          'À qui appartient la seule usine qui fabrique cette pièce\u00a0?',
          'Dans quel conseil ces deux fournisseurs se retrouvent-ils\u00a0?',
          'Sous quel pavillon cet avion volait-il auparavant\u00a0?',
          'Qui a payé l’institut qui a écrit le rapport\u00a0?',
        ],
      },
      desks: {
        title: 'Qui s’en sert',
        items: [
          ['Sécurité des approvisionnements', 'Connaît les propriétaires d’un fournisseur avant le contrat, et apprend quand ils changent.'],
          ['Contrôle des exportations', 'Vérifie l’utilisateur final et la société entre les deux.'],
          ['Influence étrangère', 'Suit l’argent et les sièges, d’une fondation à ses donateurs.'],
          ['Analystes OSINT', 'Partent d’un nom, d’une image ou d’une immatriculation et arrivent à un dossier que d’autres peuvent vérifier.'],
        ],
      },
      sources: [
        ['Listes', 'Les sanctions de l’ONU, des États-Unis, de l’UE, du Royaume-Uni et du Canada, et la Consolidated Screening List américaine pour le contrôle des exportations.'],
        ['Sociétés', 'Les registres de 20 pays et territoires, et l’index des LEI avec maisons mères et filiales. <a href="/gotha/sources/">Pays par pays</a>.'],
        ['Avions et navires', 'Huit registres d’avions, les navires du Canada, et ceux qui figurent sur les listes de sanctions américaines et britanniques.'],
        ['Influence', 'Les déclarations de lobbying et les dons électoraux aux États-Unis, le registre des intérêts de la Chambre des communes, LittleSis.'],
        ['Terrain', 'Des cartes satellite du monde entier, le soleil pour chaque lieu et chaque minute, et les mots sur une image.'],
      ],
      faq: [
        ['Qui saura quels noms nous cherchons\u00a0?', '{who}'],
        ['Quelles listes sont vérifiées, et à quel rythme\u00a0?', 'Six\u00a0: {lists}. La sixième réunit des listes des départements du Commerce et d’État, comme l’Entity List. Gotha compare chaque fiche aux six, une fois par jour.'],
        ['Jusqu’où Gotha remonte-t-il la chaîne des propriétaires\u00a0?', 'Les propriétaires d’une société sont recherchés l’un après l’autre, sur trois niveaux au plus, partout où un registre les publie. L’index des LEI y ajoute les maisons mères et les filiales dans le monde entier. De là, vous repartez de n’importe quel nom d’un seul clic, comme dans la leçon sur <a href="/gotha/courses/how-to-follow-a-company-owner-abroad/">la piste d’un propriétaire à l’étranger</a>.'],
        ['Peut-on exploiter les résultats dans d’autres outils\u00a0?', 'Oui. Les fiches et les liens sortent sous forme de tableur, de tableaux simples ou de graphe pour Gephi, yEd et Cytoscape. Voir <a href="/gotha/docs/export-people-and-networks/">la page sur l’export</a>.'],
        ['Où fonctionne-t-il\u00a0?', '{access}'],
      ],
      ask: 'Quel fournisseur ne connaissez-vous que de nom\u00a0?',
    },
    police: {
      title: 'Logiciel d’OSINT pour la police et les enquêteurs · Gotha',
      description: 'OSINT pour la police\u00a0: personnes, sociétés, comptes, photos et portefeuilles crypto sur une chronologie, avec pages enregistrées, sommes de contrôle et journal.',
      h1: 'Tout est dans les dates',
      lead: 'Un site enregistré dans la nuit. Une société à dirigeant unique. Un navire qui change de nom. Chacun figure dans son propre registre. Gotha les aligne sur une seule chronologie et garde la preuve derrière chaque point.',
      demo: 'Voir une enquête dans la démo',
      scene: {
        title: 'Cinq noms, un numéro',
        text: [
          'En janvier 2026, la marine française a intercepté un pétrolier entre l’Espagne et le Maroc. L’arrêté qui tient tout le monde à 500 mètres de lui ne dit nulle part comment il s’appelle. Il donne son numéro.',
          'Les noms, les pavillons et les propriétaires changent. Le numéro reste, du chantier naval à la casse, et chaque changement a une date que quelqu’un a notée.',
        ],
        go: 'Suivre le navire étape par étape',
        photos: [
          {
            label: 'Rotterdam, 8 février 2018',
            alt: 'Un grand pétrolier bleu et blanc vu de l’arrière, à quai, avec le nom HS Tosca sur la poupe. Une petite barge est amarrée à côté, des grues se dressent sur l’autre rive.',
          },
        ],
        papers: [
          {
            label: 'Arrêté du préfet maritime de la Méditerranée, 23 janvier 2026',
            alt: 'L’article 1er d’un arrêté français. La navigation, le mouillage, la plongée et la baignade sont interdits à moins de 500 mètres du navire référencé IMO 9288851. Le numéro est surligné.',
          },
          {
            label: 'Le même numéro sur sa poupe, huit ans plus tôt',
            alt: 'La poupe bleue d’un pétrolier avec trois lignes en lettres blanches\u00a0: HS Tosca, Valletta, IMO 9288851',
          },
        ],
        line: [
          ['Octobre 2004', 'HS Tosca, plus tard sous pavillon maltais'],
          ['Décembre 2018', 'Carlton, îles Marshall'],
          ['Juillet 2022', 'Carl. Liberia, Gabon, Barbade'],
          ['Avril 2025', 'Grinch. Comores, un pavillon mis en doute'],
          ['Mai 2026', 'Transformer, Russie'],
        ],
        credit: 'Photo\u00a0: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, recadrée, notre version sous la même licence. Noms et pavillons\u00a0: VesselFinder. Surligné par nos soins.',
      },
      creed: [
        'Les gens oublient. Les registres gardent la date',
        'Un témoin se souvient que c’était au printemps. Le registre des domaines se souvient du 2 mars. Un suspect n’a jamais entendu parler de la société. D’après le registre du commerce, il en a été le dirigeant pendant onze semaines.',
        'Une grande partie d’une affaire est aujourd’hui à la vue de tous, dispersée sur des centaines de sites qui ne savent rien les uns des autres. Gotha la réunit, la date et la met en ordre, et des événements que personne n’avait rapprochés se retrouvent côte à côte.',
      ],
      uses: {
        title: 'D’un nom au dossier pour le tribunal',
        items: [
          ['Comptes', 'Un nom d’utilisateur sur plus de 80 sites, et deux profils côte à côte\u00a0: un propriétaire, ou deux\u00a0?'],
          ['Fraude et sociétés écrans', 'Des sociétés qui partagent un dirigeant, une adresse, un numéro de téléphone ou un certificat, bien que personne ne l’ait consigné.'],
          ['Portefeuilles crypto', 'Une adresse Bitcoin, Ethereum ou TRON\u00a0: ce qu’elle contient, quand elle a servi, et si l’OFAC nomme son propriétaire.'],
          ['Photos', 'Le jour, l’appareil et les mots sur l’image, et le lieu où l’ombre concorde.'],
          ['E-mails suspects', 'Qui a vraiment signé un e-mail, par où il est passé, et ce qui n’y colle pas.'],
          ['Patrimoine', 'Les avions, les navires et les terres d’une personne, et des sociétés qui les détiennent à sa place.'],
        ],
      },
      detail: {
        title: 'La cour a demandé d’où venait la copie',
        text: [
          '142\u00a0000 dollars dépendaient des conditions d’une maison de ventes aux enchères, et la page avait disparu de son site. Deux copies ont été présentées aux juges. Ils ont écarté les deux, car personne ne pouvait dire de première main d’où elles venaient.',
          'Cliquez sur un bouton dans le navigateur, et Gotha conserve la page que vous avez ouverte\u00a0: son image, ses mots, l’adresse, l’heure et une somme de contrôle SHA-256. La phrase que vous avez surlignée est jointe comme citation.',
          'À la fin, toute l’affaire part dans un seul dossier qui s’ouvre sur n’importe quel ordinateur. Un procureur y lit le fait, la page qui se trouve derrière et le chemin qui y a mené.',
        ],
        go: 'Ce que contient le dossier',
        exhibits: [
          {
            label: 'Cour d’appel des États-Unis pour le cinquième circuit, 20 janvier 2022',
            alt: 'Un paragraphe d’une décision en anglais. Deux passages sont surlignés\u00a0: aucun témoignage n’authentifiait la page web archivée, et une archive internet privée n’est pas une source dont l’exactitude ne peut raisonnablement être mise en doute.',
          },
        ],
        credit: 'Domaine public, surligné par nos soins. <a href="/gotha/courses/how-to-save-a-web-page-as-evidence/">L’affaire, et comment enregistrer une page</a>.',
      },
      shot: {
        title: 'On vous demandera où vous n’avez pas cherché',
        text: [
          'Chaque recherche est notée avec son lieu, son heure et sa raison. Les recherches vides aussi\u00a0: 24 endroits où il n’y avait rien font partie de la réponse.',
          'Un appel téléphonique ou une visite aux archives va dans la même liste. Le travail de plusieurs mois se lit ainsi d’un trait.',
        ],
        alt: 'La liste What was searched (ce qui a été cherché) sur la fiche d’Elena Márquez dans Gotha\u00a0: 32 recherches, dont 8 avec un résultat et 24 sans, et un bouton pour télécharger la liste sous forme de tableau',
        go: 'Comment le journal est tenu',
      },
      questions: {
        title: 'Les questions de la première heure',
        items: [
          'Comment s’appelait ce compte il y a un an\u00a0?',
          'Quelle société est apparue la semaine où l’argent est parti\u00a0?',
          'Où se tenait-il quand il a pris cette photo\u00a0?',
          'Qui est dirigeant des deux sociétés\u00a0?',
        ],
      },
      desks: {
        title: 'Qui s’en sert',
        items: [
          ['Délinquance financière', 'Voit quelles sociétés, quelles adresses et quelles personnes appartiennent au même montage.'],
          ['Cybercriminalité', 'Part d’un domaine, d’un portefeuille ou d’un nom d’utilisateur et arrive à un nom.'],
          ['Avoirs criminels', 'Retrouve ce qui est détenu par l’intermédiaire d’une société ou d’un proche.'],
          ['Parquet', 'Reçoit les faits avec leurs pages, dans un ordre qui se lit à voix haute.'],
        ],
      },
      sources: [
        ['Comptes', 'Les profils publics sur plus de 80 sites, les versions antérieures d’un profil, les publications et leurs images.'],
        ['Sociétés', 'Les registres de 20 pays et territoires, les fuites offshore, les décisions des tribunaux américains. <a href="/gotha/sources/">Pays par pays</a>.'],
        ['Web', 'L’âge d’un domaine, ses certificats et ses autres sites, les adresses IP et les nœuds de sortie Tor.'],
        ['Argent', 'Bitcoin, Ethereum et TRON, les marchés publics, les listes de sanctions.'],
        ['Biens', 'Huit registres d’avions, les navires du Canada, les actes de vente et les rôles fonciers aux États-Unis, le foncier des sociétés en France.'],
      ],
      faq: [
        ['Comment sont conservées les preuves issues de sources ouvertes\u00a0?', 'Sous la forme d’une copie de la page, avec une image, son texte, l’adresse, l’heure et une somme de contrôle SHA-256. Une seule lettre change, et la somme de contrôle change aussi\u00a0: chacun peut donc vérifier plus tard que la copie est la même. <a href="/gotha/docs/hand-over-the-evidence/">Le dossier</a> explique comment faire sur Mac, sous Windows et sous Linux.'],
        ['Gotha peut-il enregistrer des pages qui exigent un compte\u00a0?', 'Vous ouvrez la page dans votre propre navigateur, et <a href="/gotha/docs/save-a-page-as-evidence/">un seul bouton</a> la remet à Gotha. Cela marche sur X, LinkedIn, Instagram et Facebook comme sur n’importe quel autre site.'],
        ['Comment les homonymes sont-ils distingués\u00a0?', 'Chaque page est confrontée à ce que l’on sait déjà\u00a0: l’employeur, le lieu, l’âge, le domaine d’activité. Les inconnus sont écartés, et une page douteuse devient une question pour vous, avec ce qui parle pour elle et ce qui parle contre.'],
        ['Qui saura quels noms nous cherchons\u00a0?', '{who}'],
        ['Comment partager une affaire entre collègues\u00a0?', 'Sous forme de dossier de preuves, de rapport ou d’<a href="/gotha/docs/export-people-and-networks/">export</a> vers un tableur ou un graphe. Les données personnelles n’y entrent que si vous les cochez. {access}'],
      ],
      ask: 'Quel est le premier nom de votre affaire\u00a0?',
    },
    cyber: {
      title: 'OSINT et renseignement sur les cybermenaces (CTI) · Gotha',
      description: 'OSINT pour la CTI\u00a0: domaines ressemblants, e-mails de phishing, certificats, fuites et, derrière, les comptes et les sociétés. Données ouvertes uniquement.',
      h1: 'À une lettre de votre nom',
      lead: 'Avant la fausse facture vient le faux domaine. Gotha trouve les noms qui ressemblent au vôtre, montre lesquels peuvent recevoir du courrier, et remonte le fil jusqu’au certificat, au compte et à la société qui se trouvent derrière.',
      demo: 'Voir la vérification d’un domaine dans la démo',
      scene: {
        title: '32 noms, une seule campagne',
        text: [
          'En septembre 2024, le FBI a pris le contrôle de 32 domaines. Certains ne différaient d’un vrai journal que par leur extension, comme tagesspiegel[.]co et lemonde[.]ltd.',
          'Les agents avaient des fichiers clients et des paiements. Les registres publics d’internet avaient noté une partie des mêmes liens, gratuitement lisibles par tous et exacts à la seconde.',
        ],
        go: 'Retrouver les liens étape par étape',
        photos: [],
        papers: [
          {
            label: 'L’affidavit, 4 septembre 2024',
            alt: 'Le haut d’un document judiciaire en anglais\u00a0: les États-Unis d’Amérique contre certains domaines, déposé sous scellés, affidavit à l’appui d’un mandat de saisie. Le premier paragraphe parle de la saisie de 32 domaines internet utilisés pour des campagnes d’influence désignées sous le nom de Doppelganger.',
          },
          {
            label: 'Les certificats de lemonde[.]ltd dans le registre public',
            alt: 'Une liste de certificats pour lemonde.ltd, avec les dates de début surlignées\u00a0: avril et juin 2023, puis plus rien jusqu’au 4 septembre 2024, quand le nom était aux mains du FBI.',
          },
        ],
        line: [
          ['1 seconde', 'entre l’enregistrement de sueddeutsche[.]co et celui de tagesspiegel[.]co'],
          ['3 secondes', 'entre grenzezank[.]com et lexomnium[.]com, achetés en un seul paiement'],
          ['De 20\u00a0h\u00a010 à 20\u00a0h\u00a013', 'les minutes où 18 certificats pour trois de ces noms ont été renouvelés'],
          ['4 septembre 2024', 'le jour où les neuf noms de notre leçon ont tous reçu un nouveau certificat. C’était celui du FBI'],
        ],
        credit: 'Département de la Justice des États-Unis, domaine public, recadré. Certificats\u00a0: crt.sh, surlignés par nos soins.',
      },
      creed: [
        'Une attaque se prépare en public',
        'Un domaine, il faut l’enregistrer. Un certificat, il faut le faire émettre, et les journaux publics en prennent note. Un serveur de messagerie, il faut le déclarer. Et un compte a besoin d’un passé.',
        'Rien de tout cela n’est secret, et presque personne ne regarde. Gotha le lit de l’extérieur, comme le fait le camp d’en face, puis franchit le pas qu’un flux d’indicateurs ne franchit pas\u00a0: de la trace technique aux personnes et aux sociétés.',
      ],
      uses: {
        title: 'D’un indicateur à un nom',
        items: [
          ['Domaines ressemblants', 'Quels noms enregistrés ne diffèrent du vôtre que d’une lettre ou deux, et lesquels reçoivent du courrier.'],
          ['E-mails de phishing', 'La signature, le chemin par les serveurs, le lien qui mène ailleurs. L’e-mail est lu et n’est pas conservé.'],
          ['Domaines, adresses IP, portefeuilles', 'L’âge, l’hébergement, les certificats et les voisins d’un domaine, les nœuds de sortie Tor, et les portefeuilles inscrits par l’OFAC.'],
          ['La personne derrière un compte', 'Un nom d’utilisateur sur plus de 80 sites, et ce qu’un compte disait de lui-même il y a des années.'],
          ['Fuites et rançongiciels', 'Les fuites de données publiées et les revendications de groupes de rançongiciels qui nomment une société.'],
          ['Fournisseurs', 'La face visible d’un prestataire\u00a0: des e-mails falsifiables, des portails oubliés, des noms que quelqu’un pourrait reprendre.'],
        ],
      },
      detail: {
        title: 'Un nom d’utilisateur suffit pour commencer',
        text: [
          'Celui qui enregistre un faux domaine a un compte quelque part, et les comptes ont un passé. Suivez l’un d’eux, du nom d’utilisateur à son propriétaire, à ce qu’il disait de lui-même il y a dix ans, et à un e-mail qui ne vient pas d’où il le prétend.',
        ],
        go: 'Un propriétaire, ou deux\u00a0?',
        exhibits: [],
        credit: '',
      },
      shot: {
        title: 'Ce qu’un attaquant voit de vous',
        text: [
          'Des e-mails que n’importe qui peut falsifier. Un portail de 2019 qui répond encore. Un sosie de votre domaine, avec une boîte de réception. Gotha lit tout cela dans les données ouvertes et sur la page publique.',
          'Chaque point dit ce qui peut arriver, ce qui aide et où le constater vous-même. Envoyez-le à la personne qui peut combler la faille.',
        ],
        alt: 'La page de sécurité de Solar Altiplano dans Gotha\u00a0: des e-mails falsifiés qui sont seulement comptés, les sites qui appartiennent à la société et trois domaines qui ressemblent au sien, dont deux capables de recevoir du courrier',
        go: 'Comment lire la page Security (sécurité)',
      },
      questions: {
        title: 'Les questions avant la prochaine campagne',
        items: [
          'Lesquels de nos sosies peuvent recevoir du courrier ce soir\u00a0?',
          'Qu’y a-t-il d’autre sur ce certificat\u00a0?',
          'Comment s’appelait ce compte l’an dernier\u00a0?',
          'De quel fournisseur peut-on usurper l’adresse\u00a0?',
        ],
      },
      desks: {
        title: 'Qui s’en sert',
        items: [
          ['Threat intelligence', 'Tire d’un domaine ou d’un nom d’utilisateur le portrait de ceux qui se trouvent derrière.'],
          ['Réponse à incident', 'Lit l’e-mail et le domaine tant que l’affaire est encore chaude.'],
          ['Protection de la marque', 'Connaît les sosies avant que les clients ne les découvrent.'],
          ['Gestion des risques tiers', 'Regarde un fournisseur comme le ferait un attaquant.'],
        ],
      },
      sources: [
        ['Domaines', 'Les données d’enregistrement, le DNS, les journaux de certificats, l’hébergement, les versions antérieures d’un site.'],
        ['E-mails', 'DMARC, SPF et DKIM, la signature d’un e-mail et le chemin qu’il a pris.'],
        ['Incidents', 'Les fuites publiées par Have I Been Pwned, les revendications de groupes de rançongiciels.'],
        ['Comptes', 'Les profils publics sur plus de 80 sites, les publications, les anciens noms.'],
        ['Argent et sociétés', 'Les portefeuilles crypto, les listes de sanctions, les registres d’entreprises de 20 pays et territoires. <a href="/gotha/sources/">Pays par pays</a>.'],
      ],
      faq: [
        ['Gotha scanne-t-il les systèmes qu’il examine\u00a0?', 'Il lit des données ouvertes\u00a0: DNS, journaux de certificats, données d’enregistrement, pages publiques et listes publiées. Aucun port n’est scanné et rien n’est essayé. On peut donc examiner aussi un fournisseur ou un concurrent. La leçon sur <a href="/gotha/courses/how-to-see-what-a-company-exposes-online/">ce qu’une entreprise expose en ligne</a> montre la méthode à la main.'],
        ['Comment les domaines ressemblants sont-ils trouvés\u00a0?', 'Gotha forme les noms que l’on confond facilement avec le vôtre, par une lettre doublée, une lettre échangée ou un chiffre à la place d’une lettre, puis demande lesquels sont enregistrés et lesquels reçoivent du courrier. Il signale ceux qui partagent un certificat, et les cherche de nouveau quand un <a href="/gotha/docs/check-an-email/">e-mail</a> arrive.'],
        ['Peut-il surveiller un domaine\u00a0?', 'Oui. La vérification d’une société dont vous avez la fiche est relancée tous les 30 jours, ou aussi souvent que vous le voulez, et un nouveau sosie, une fuite ou une revendication apparaît sous <a href="/gotha/docs/history-and-changes/">What’s new</a> (nouveautés). Votre propre bot Telegram peut vous dire que quelque chose a été trouvé.'],
        ['Comment les résultats arrivent-ils dans nos outils\u00a0?', 'Sous forme de tableur, de tableaux simples ou de graphe pour Gephi, yEd et Cytoscape. Voir <a href="/gotha/docs/export-people-and-networks/">la page sur l’export</a>.'],
        ['Est-ce une alternative à Maltego\u00a0?', 'Pour beaucoup de tâches, oui\u00a0: analyse des liens, domaines, comptes et sociétés, avec une source pour chaque ligne. Notre article sur les <a href="/blog/maltego-alternatives/">alternatives à Maltego</a> classe les outils selon le travail à faire, le nôtre compris. {access}'],
      ],
      ask: 'À quoi ressemble votre domaine, vu de l’extérieur\u00a0?',
    },
    banking: {
      title: 'OSINT et banque\u00a0: KYB, AML, bénéficiaires effectifs · Gotha',
      description: 'Voyez qui est derrière une part de 24\u00a0%, filtrez vos clients chaque jour sur six listes officielles et gardez la preuve pour la LCB-FT, le crédit et l’audit.',
      h1: 'On ne tombe pas sur 44,95\u00a0% par hasard',
      lead: 'Là où la règle dit 50, une participation s’arrête à 44,95. Là où la loi interroge à partir de 25, elle s’arrête à 24. Gotha regarde derrière chaque actionnaire, montre où les lignes se rejoignent et confronte chaque jour les noms aux listes de sanctions.',
      demo: 'Lire un rapport dans la démo',
      scene: {
        title: 'Bloquée, et sur aucune liste',
        text: [
          'La plus grande raffinerie d’alumine de l’Union européenne se trouve au bord du Shannon, dans l’ouest de l’Irlande. Le 6 avril 2018, elle a été bloquée en vertu des sanctions américaines. Quiconque cherchait son nom dans la liste ne trouvait rien.',
          'Son propriétaire, lui, y avait été inscrit, et il la détenait tout entière. Une recherche par nom s’arrête au nom. Une chaîne de propriétaires continue.',
        ],
        go: 'Faire le calcul étape par étape',
        photos: [
          {
            label: 'Aughinish, Irlande, 28 juin 2018',
            alt: 'Une vue satellite d’un estuaire à marée basse. Une raffinerie aux bâtiments blancs et rouille occupe une pointe de terre, une longue jetée en part, et au sud s’étendent de grands bassins rouges parmi des champs verts.',
          },
        ],
        papers: [
          {
            label: 'La règle\u00a0: lignes directrices du Trésor américain, 2014',
            alt: 'Un paragraphe de lignes directrices imprimées, en anglais. Toute entité détenue au total à 50\u00a0% ou plus, directement ou indirectement, par une ou plusieurs personnes bloquées est elle-même considérée comme une personne bloquée, qu’elle figure ou non sur la liste.',
          },
          {
            label: 'L’accord\u00a0: lettre du Trésor au Congrès, 19 décembre 2018',
            alt: 'Quatre lignes imprimées, en anglais. La participation dans En+ sera ramenée d’environ 70\u00a0% à 44,95\u00a0%, et elle ne pourra pas être augmentée à l’avenir.',
          },
        ],
        line: [
          ['6 avril 2018', 'Rusal entre sur la liste. Sa raffinerie n’y est pas, et elle est bloquée quand même'],
          ['50\u00a0%', 'À partir de cette part, une société est considérée comme bloquée, nommée ou non'],
          ['44,95\u00a0%', 'La part qui reste en haut de la chaîne après l’accord'],
          ['27 janvier 2019', 'Rusal sort de la liste, et la raffinerie est libre'],
        ],
        credit: 'Contient des données Copernicus Sentinel modifiées de 2018, recadrées et éclaircies. Documents\u00a0: Trésor américain, domaine public, surlignés par nos soins.',
      },
      creed: [
        'C’est le client qui a rempli le formulaire',
        'L’organigramme vient du client. La liste des propriétaires, l’objet du compte et le nom du dirigeant aussi. Qui n’interroge que le client obtient la réponse du client.',
        'Gotha interroge tous les autres\u00a0: les registres des autres pays, les tribunaux, les registres de marchés publics, les papiers offshore, la presse dans la langue du lieu. Vous avez alors deux versions, et c’est dans l’écart entre elles que commencent vos questions.',
      ],
      uses: {
        title: 'De l’entrée en relation au comité de crédit',
        items: [
          ['KYB et entrée en relation', 'Ce qu’est la société, qui la dirige et à qui elle appartient, d’après le registre et non d’après la plaquette.'],
          ['Bénéficiaires effectifs', 'Les propriétaires derrière les propriétaires, sur trois niveaux au plus, et la personne vers laquelle plusieurs d’entre eux convergent.'],
          ['Les sanctions, chaque jour', 'Toutes vos fiches clients face à six listes, une fois par jour. Une nouvelle inscription vous attend le matin.'],
          ['Décisions de crédit', 'Les procès pour factures impayées, les comptes annuels en retard, les amendes et l’humeur de la presse, avant la réunion du comité.'],
          ['Clients politiquement exposés', 'Les fonctions, la famille, les sociétés, les cadeaux et les biens de ceux qui demandent un examen plus long.'],
          ['Fraude à la facture et au virement', 'L’e-mail avec le nouveau numéro de compte\u00a0: qui l’a signé, et à qui appartient vraiment le domaine.'],
        ],
      },
      detail: {
        title: 'Même nom ne veut pas dire même personne',
        text: [
          'Un homme voulait acheter une voiture, et on lui a dit qu’il figurait sur une liste de terroristes. Il n’y figurait pas. On avait comparé les prénoms et les noms, et rien d’autre. À la fin, l’affaire concernait 8\u00a0185 personnes.',
          'Gotha compare l’année de naissance, le pays, le numéro au registre et l’adresse, et dit ce qui concorde et ce qui ne concorde pas. Une correspondance faible devient une question pour vous.',
          'Il le fait chaque jour, avec les six listes. Une revue annuelle, elle, dort 364 jours.',
        ],
        go: 'Comment les changements sont repérés',
        exhibits: [
          {
            label: 'Cour suprême des États-Unis, TransUnion v. Ramirez, 25 juin 2021',
            alt: 'Un paragraphe d’une décision en anglais. Une phrase est surlignée\u00a0: TransUnion ne comparait aucune autre donnée que les prénoms et les noms. La suite dit que le produit générait de nombreux faux positifs.',
          },
        ],
        credit: 'Domaine public, surligné par nos soins. <a href="/gotha/courses/how-to-tell-two-people-with-the-same-name-apart/">Comment distinguer deux personnes qui portent le même nom</a>.',
      },
      shot: {
        title: 'Deux analystes arriveraient au même niveau de risque',
        text: [
          'Des règles fixes déterminent le niveau de risque\u00a0: les mêmes constats donnent donc toujours le même résultat. Chaque constat a un numéro, et le numéro mène à la source.',
          'L’analyse est écrite à partir de ces faits numérotés. Une phrase qui n’en cite aucun ne reste pas. Ce qui n’a pas été vérifié est nommé aussi, et les questions à poser au client sont prêtes pour le rendez-vous.',
        ],
        alt: 'Extrait d’un rapport de due diligence dans Gotha\u00a0: deux fournisseurs ont saisi la justice pour retards de paiement, une amende, et une analyse dont les phrases citent des faits numérotés',
        go: 'Lire tout le rapport',
      },
      questions: {
        title: 'Les questions avant d’ouvrir le compte',
        items: [
          'À qui sont les 24\u00a0% sur lesquels personne n’a posé de question\u00a0?',
          'Lesquels de nos clients ont ce dirigeant en commun\u00a0?',
          'L’emprunteur est-il passé en justice pour des factures impayées\u00a0?',
          'Que s’est-il passé depuis la dernière revue\u00a0?',
        ],
      },
      desks: {
        title: 'Qui s’en sert',
        items: [
          ['Entrée en relation', 'Connaît la structure avant que le client ne l’explique.'],
          ['Conformité', 'Apprend une nouvelle inscription sur une liste en un jour au plus.'],
          ['Crédit', 'Lit ce que le bilan de l’emprunteur passe sous silence.'],
          ['Audit interne', 'Remonte d’une décision à la page sur laquelle elle reposait.'],
        ],
      },
      sources: [
        ['Propriétaires', 'Les registres de 20 pays et territoires, l’index des LEI, les personnes exerçant un contrôle significatif au Royaume-Uni, les bénéficiaires effectifs en Estonie. <a href="/gotha/sources/">Pays par pays</a>.'],
        ['Sanctions', 'L’ONU, les États-Unis, l’UE, le Royaume-Uni et le Canada, le contrôle américain des exportations et, avec une clé, OpenSanctions.'],
        ['Litiges', 'Les décisions des tribunaux américains, les avis et les transactions des agences américaines, les fuites offshore.'],
        ['Activité', 'Les marchés publics, les rappels de produits, les documents déposés auprès de la SEC, les comptes annuels en retard là où un registre les signale.'],
        ['Presse', 'L’actualité dans la langue du pays, chaque article pesé selon qui parle.'],
      ],
      faq: [
        ['Quelles listes de sanctions sont vérifiées, et à quel rythme\u00a0?', 'Six\u00a0: {lists}. Elles sont téléchargées en entier et comparées à toutes vos fiches une fois par jour, dans votre propre copie. Ce qui n’y était pas la veille apparaît sous <a href="/gotha/docs/history-and-changes/">What’s new</a> (nouveautés).'],
        ['D’où viennent les bénéficiaires effectifs\u00a0?', 'Des registres qui les publient, comme ceux du Royaume-Uni et de l’Estonie, des maisons mères et filiales de l’index des LEI, et des documents que vous <a href="/gotha/docs/read-a-document/">donnez à lire à Gotha</a>. Le tableau des <a href="/blog/beneficial-ownership-register-by-country/">registres des bénéficiaires effectifs par pays</a> montre où la porte est ouverte.'],
        ['Comment se forme un niveau de risque\u00a0?', 'Par des règles fixes, à partir des constats\u00a0: une inscription sur une liste, une société fermée, un procès, une amende, des comptes annuels en retard. <a href="/gotha/docs/due-diligence-report/">Le rapport</a> nomme chaque constat avec sa source. Le niveau peut donc être retracé, et défendu.'],
        ['Que se passe-t-il quand un nom correspond par hasard\u00a0?', 'Gotha compare l’année de naissance, le pays, le numéro au registre et l’adresse, et dit ce qui concorde et ce qui ne concorde pas. Une correspondance faible devient une question pour vous, et non une alerte. Votre réponse est retenue.'],
        ['Que pouvons-nous montrer à un auditeur\u00a0?', 'Le rapport en PDF, le <a href="/gotha/docs/hand-over-the-evidence/">dossier de preuves</a> avec les pages enregistrées, et la liste de tout ce qui a été cherché, jour par jour. {access}'],
      ],
      ask: 'Sur quel client reviendriez-vous\u00a0?',
    },
    insurance: {
      title: 'OSINT pour l’assurance\u00a0: sinistres et souscription · Gotha',
      description: 'OSINT et assurance\u00a0: repérez les sinistres liés par un dirigeant, un bureau ou une photo, datez l’image des dommages, connaissez la société avant de signer.',
      h1: 'Chaque sinistre a son témoin',
      lead: 'Un satellite au-dessus du canal, l’horloge d’un appareil photo, une date dans un registre. Gotha pose la déclaration de sinistre à côté des sources publiques et montre où les deux divergent.',
      demo: 'Voir les liens cachés dans la démo',
      scene: {
        title: 'Trois versions d’une même matinée',
        text: [
          'Pendant six jours, l’Ever Given a barré le canal de Suez. Le matin du 29 mars 2021, il était à flot, disait un agent maritime. Il avait pivoté, disait l’autorité du canal. Il n’était pas à flot, disait son propriétaire.',
          'À 10\u00a0h\u00a041, un satellite est passé. Il n’avait aucun intérêt dans l’affaire, et son image est gratuite.',
        ],
        go: 'Mesurez l’image vous-même',
        photos: [
          {
            label: 'Le canal près de Suez',
            alt: 'Une image satellite du canal de Suez entre des champs vert foncé et un désert clair. Un long navire chargé de conteneurs blancs le barre d’une rive à l’autre.',
          },
          { label: '24 mars 2021', alt: 'Le navire vu d’en haut, de près, en travers du canal d’une rive à l’autre, avec ses rangées de conteneurs visibles' },
          {
            label: '29 mars, 10\u00a0h\u00a041',
            alt: 'Le même endroit cinq jours plus tard. La poupe du navire s’est éloignée de la rive ouest, la proue touche encore la rive est.',
          },
        ],
        papers: [],
        line: [
          ['7\u00a0h\u00a031', 'Un site d’information annonce que le navire est à flot'],
          ['102 mètres', 'de la poupe à la rive, dit l’autorité du canal'],
          ['10\u00a0h\u00a041', 'L’image\u00a0: 106 mètres, et la proue encore contre la rive'],
          ['15\u00a0h\u00a005', 'Le navire se dégage, dit le rapport d’accident deux ans plus tard'],
        ],
        credit: 'Contient des données Copernicus Sentinel modifiées de 2021, éclaircies. Le navire mesure 400 mètres de long.',
      },
      creed: [
        'Chaque sinistre arrive seul',
        'Un dossier, un gestionnaire, un sinistre. Pris à part, chacun est plausible. Un réseau de fraude en vit\u00a0: il parie que personne ne posera les dossiers côte à côte.',
        'Gotha les pose côte à côte. Un dirigeant qui revient, un bureau que quatre sociétés partagent, un numéro de téléphone, un appareil photo\u00a0: ce qui apparaît deux fois remonte en tête, avec la page où cela a été trouvé. Les clients honnêtes sont indemnisés plus tôt, parce que vous savez où regarder.',
      ],
      uses: {
        title: 'De la proposition à l’indemnisation',
        items: [
          ['Les sinistres qui vont ensemble', 'Des sociétés et des personnes de dossiers différents qui partagent un dirigeant, une adresse, un numéro de téléphone ou un compte.'],
          ['Les photos des dommages', 'Quand une photo a été prise et avec quel appareil, et si l’une de vos fiches la contient déjà.'],
          ['Souscription', 'Les propriétaires, les procès, les amendes, les rappels de produits et la presse d’une société, avant de fixer la prime.'],
          ['Courtiers fantômes', 'Un site du mois dernier, un compte sans passé, une société qu’aucun registre ne connaît.'],
          ['Avions, yachts, bâtiments', 'À qui appartient le bien assuré, depuis quand, et à travers quelle société.'],
          ['Le dossier pour l’avocat', 'Les faits, les pages, les images et les sommes de contrôle dans un seul dossier qui s’ouvre sans Gotha.'],
        ],
      },
      detail: {
        title: 'L’appareil disait 5\u00a0h\u00a030. Le soleil disait 11\u00a0h\u00a033',
        text: [
          'L’ombre est celle de la tour Eiffel. D’après le fichier, il est cinq heures et demie du matin, le 17 décembre 2005, et à cette heure-là Paris serait dans le noir. L’horloge de l’appareil retardait de six heures, comme si elle arrivait tout juste de New York.',
          'Une photo apporte son fichier avec elle, et le fichier connaît souvent le jour, l’appareil et la ville. Gotha les lit, et une ombre les met à l’épreuve. Les dommages ont alors une date, que vous pouvez placer à côté du jour où le contrat a pris effet.',
          'L’appareil a aussi un numéro. Quand deux sinistres de deux villes ont été photographiés avec le même, quelqu’un doit l’expliquer.',
        ],
        go: 'Ce que dit le fichier d’une image',
        exhibits: [{ alt: 'Paris vu d’en haut. Une large ombre tombe sur les immeubles, et presque dans son axe une seule haute tour se dresse à l’horizon.' }],
        credit: 'Photo\u00a0: Brian Jeffery Beggerly, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>, recadrée. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Comment l’heure a été trouvée</a>.',
      },
      shot: {
        title: 'La légende dit une chose, l’ombre une autre',
        text: [
          'Là où le fichier se tait, l’image parle encore. Un quai, quatre yachts et un bâtiment rond fixent le lieu. La longueur d’une ombre fixe l’heure.',
        ],
        alt: 'Une photo en trois étapes dans Gotha',
        go: 'Comment on trouve un lieu',
      },
      questions: {
        title: 'Les questions avant que l’argent ne parte',
        items: [
          'Quels autres sinistres connaissent cette adresse\u00a0?',
          'Ce toit était-il déjà abîmé au printemps\u00a0?',
          'À qui était la société un mois avant l’incendie\u00a0?',
          'Depuis quand ce courtier existe-t-il\u00a0?',
        ],
      },
      desks: {
        title: 'Qui s’en sert',
        items: [
          ['Lutte contre la fraude', 'Voit le réseau derrière les sinistres isolés, et peut montrer chaque lien.'],
          ['Gestion des sinistres', 'Vérifie une société, une photo ou un e-mail en quelques minutes, et règle ce qui est clair.'],
          ['Souscription', 'Connaît les propriétaires, les litiges et les amendes avant de donner un prix.'],
          ['Portefeuille et réassurance', 'Apprend quand une société assurée change de mains, est poursuivie en justice ou entre sur une liste.'],
        ],
      },
      sources: [
        ['Sociétés', 'Les registres de 20 pays et territoires, avec dirigeants, propriétaires et dates. <a href="/gotha/sources/">Pays par pays</a>.'],
        ['Litiges', 'Les décisions des tribunaux américains, les régulateurs, les rappels d’aliments, de médicaments et de dispositifs médicaux, la presse dans la langue du pays.'],
        ['Images', 'Le fichier d’une photo, le numéro de l’appareil, les mots sur l’image, l’ombre et le soleil, les cartes satellite.'],
        ['Traces', 'L’âge d’un site, ses certificats, les comptes, les numéros de téléphone, les signatures d’e-mails.'],
        ['Biens', 'Huit registres d’avions, les navires du Canada, les actes de vente et les rôles fonciers aux États-Unis, le foncier des sociétés en France.'],
      ],
      faq: [
        ['Comment Gotha relie-t-il deux sinistres\u00a0?', 'Créez une fiche pour les sociétés et les personnes de chaque sinistre, ou laissez Gotha <a href="/gotha/docs/read-a-document/">lire les documents</a>. Il cherche ces sociétés et ces personnes dans les registres et sur le web, et compare tout ce qu’il sait d’elles\u00a0: dirigeants, adresses, numéros de téléphone, comptes, certificats, images. Ce qu’elles partagent apparaît sous <a href="/gotha/docs/hidden-links/">Hidden links</a> (liens cachés).'],
        ['Peut-on savoir quand une photo des dommages a été prise\u00a0?', 'Souvent. Le fichier d’origine contient l’heure, l’appareil et son numéro, et parfois le lieu. Après un passage par une messagerie, tout cela a disparu, et <a href="/gotha/docs/where-a-photo-was-taken/">l’ombre et les alentours</a> prennent le relais. Demandez l’original, et gardez la somme de contrôle.'],
        ['Sert-il aussi à la souscription\u00a0?', 'Oui. Un <a href="/gotha/docs/due-diligence-report/">rapport</a> sur une société prend quelques secondes une fois les vérifications faites\u00a0: propriétaires, sanctions, tribunaux, régulateurs, rappels et presse, avec un niveau établi par des règles fixes et des questions à poser avant de signer.'],
        ['Voit-il les changements en cours de contrat\u00a0?', 'Chaque fiche est comparée aux listes de sanctions tous les jours, et les autres vérifications gratuites sont relancées tous les 30 jours. Un nouveau propriétaire, un procès ou un contrat apparaît de lui-même.'],
        ['Où fonctionne-t-il\u00a0?', '{access}'],
      ],
      ask: 'Quel dossier ne vous lâche pas\u00a0?',
    },
  },
  lessons: {
    'how-to-search-government-spending-in-another-language': [
      'Trouver un paiement public dans une langue qu’on ne lit pas',
      'Un maire au Brésil, une société alimentaire et un paiement par carte que 13 équipes ont trouvé. Un exercice d’OSINT avec des données ouvertes en portugais, et avec ce que l’argent a payé.',
    ],
    'companies-registered-at-the-same-address': [
      'Quand une adresse ou un dirigeant en commun relie vraiment deux sociétés',
      'Environ 89\u00a0000 sociétés partagent un immeuble à Londres. Un exercice pour distinguer un vrai lien entre deux sociétés d’une coïncidence, et pour le dessiner de façon que d’autres puissent le vérifier.',
    ],
    'ofac-50-percent-rule-example': [
      'Listes de sanctions et règle des 50\u00a0%, avec un cas réel',
      'Une raffinerie en Irlande a été bloquée alors qu’aucune liste ne la nommait. Comment suivre une participation à travers plusieurs sociétés, additionner plusieurs propriétaires et vérifier un nom.',
    ],
    'strange-aircraft-on-flightradar24': [
      'Quand un avion sur la carte est autre chose',
      'Six avions flottent entre 50 et 150 pieds au-dessus de la mer, au large de la Chine. Un exercice d’OSINT avec des données réelles\u00a0: trouvez ce que c’est, puis comparez votre page à la nôtre.',
    ],
    'how-to-find-out-who-owns-a-ship': [
      'Trouver à qui appartient un navire, et qui a prêté l’argent',
      'Un pétrolier a eu cinq noms et un seul numéro. Un exercice pour suivre ce numéro jusqu’à une société britannique, et jusqu’à celui qui tenait le navire en garantie d’une dette.',
    ],
    'how-to-save-a-web-page-as-evidence': [
      'Enregistrer une page web pour qu’elle compte encore l’an prochain',
      'Un tribunal américain a écarté une page web imprimée, parce que personne ne pouvait s’en porter garant. Un exercice d’OSINT pour enregistrer des pages, calculer leur empreinte et trouver ce qui a changé.',
    ],
    'how-to-trace-a-bitcoin-payment': [
      'Suivre un paiement en bitcoins',
      'Des comptes Twitter célèbres promettaient de doubler vos bitcoins. Comptez ce qui est entré, suivez ce qui est sorti, et voyez où un registre public cesse de vous aider.',
    ],
    'how-to-find-when-a-photo-was-taken': [
      'Déterminer quand une photo a été prise',
      'En 2019, Donald Trump a publié l’image d’un pas de tir brûlé, sans dire quand elle avait été prise. Un exercice d’OSINT avec des ombres, une carte et un satellite.',
    ],
    'how-to-find-out-who-is-behind-a-website': [
      'Trouver qui se cache derrière un site web',
      'Le FBI a rattaché 32 sites à une même campagne. Un exercice pour en refaire une partie avec des registres publics gratuits, et pour distinguer un vrai lien d’une coïncidence.',
    ],
    'how-to-read-email-headers': [
      'Lire l’en-tête d’un e-mail',
      'En avril 2025, une arnaque est arrivée avec une signature valable de Google. Un exercice d’OSINT pour lire l’en-tête d’un e-mail\u00a0: qui a écrit quelle ligne, et où le message a attendu.',
    ],
    'how-to-see-what-a-company-exposes-online': [
      'Voir ce qu’une entreprise expose en ligne',
      'Des journaux de certificats, des enregistrements TXT, des offres d’emploi et les propriétés d’un PDF. Un exercice d’OSINT pour dresser la liste de ce qu’une organisation montre, sans toucher à ses systèmes.',
    ],
    'how-to-check-if-an-image-is-ai-generated': [
      'Vérifier si une image a été faite par une IA',
      'Quatre images, des photographies et d’autres faites par un programme. Un exercice d’OSINT pour vérifier le lieu et le jour avant d’interroger un détecteur.',
    ],
  },
};

export default fr;
