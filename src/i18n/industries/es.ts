import type { IndustryWords } from './en';

/** The words of the pages under /gotha/industries/ in Spanish. English (en.ts) sets the shape. */
const es: IndustryWords = {
  shared: {
    lists: 'las listas de las Naciones Unidas, Estados Unidos, la Unión Europea, el Reino Unido y Canadá, y la lista unificada de control de exportaciones de Estados Unidos',
    access: 'Gotha se abre en el navegador, y cada persona tiene una copia propia. En Mac funciona también como aplicación, con las fichas como archivos en esa computadora. El acceso se da previa solicitud, y la <a href="/gotha/demo/">demo</a> está abierta a todos.',
    who: 'Las listas de sanciones y siete de los ocho registros de aeronaves se descargan enteros y se consultan en su propia copia, así que quienes los publican no se enteran de lo que usted pregunta. Los registros en línea y los buscadores reciben el nombre que usted busca. Los textos los lee el modelo de lenguaje que usted mismo conecta.',
  },
  ui: {
    reads: 'Lo que Gotha lee por usted',
    faq: 'Preguntas que nos hacen',
    method: 'Pruebe el método por su cuenta',
    note: 'Las lecciones están en inglés.',
    others: 'Otros oficios, los mismos registros',
    credit: 'Foto del petrolero: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, recortada. Plataforma de lanzamiento: Agencia Nacional de Inteligencia Geoespacial de Estados Unidos. Las vistas desde el espacio contienen datos modificados de Copernicus Sentinel de 2018, 2021 y 2024.',
  },
  hub: {
    title: 'OSINT por sectores: gobierno, policía y banca · Gotha',
    description: 'Cómo usan OSINT con Gotha seis sectores: administración pública, defensa y seguridad nacional, policía, inteligencia de ciberamenazas, banca y seguros.',
    h1: 'Seis oficios, una pregunta',
    lead: '¿Quién está detrás del nombre? Un ministerio lo pregunta antes de pagar; un banco, antes de prestar; un investigador, cuando ya todo ha salido mal. Gotha les responde a todos con registros públicos y con pruebas.',
    demo: 'Entrar en la demo',
    creed: [
      'El registro es el mismo. El motivo para abrirlo, no',
      'Una empresa con un solo administrador es un licitante para el ministerio, un prestatario para el banco y una pista para el investigador. Los tres abren el mismo registro. Lo que cambia es la pregunta siguiente, y la prisa por tener una respuesta.',
      'Por eso cada una de estas páginas empieza con un caso real y después muestra qué comprobaciones lo resuelven, qué fuentes leen y qué puede entregar usted al final.',
    ],
    matrix: {
      title: 'Qué registros abre primero cada oficio',
      head: 'Registros',
      first: 'se abren primero',
      also: 'se leen también',
      rows: [
        'Registros mercantiles y dueños',
        'Sanciones y control de exportaciones',
        'Contratos, subvenciones, lobby',
        'Tribunales, reguladores, prensa',
        'Aeronaves, barcos e inmuebles',
        'Dominios, correo, filtraciones',
        'Cuentas y publicaciones',
        'Fotos y lugares',
      ],
    },
    steps: {
      title: 'Una misma manera de trabajar para los seis',
      items: [
        ['Preguntar', 'Un nombre, un número de registro, un dominio, una foto, un correo. Todo cabe en una sola casilla, que le dice qué va a pasar después.'],
        ['Comprobar', 'Diez comprobaciones avanzan a la vez: registros, sanciones, tribunales, prensa, filtraciones offshore. Los homónimos quedan aparte.'],
        ['Conectar', 'Dueños, consejos de administración, direcciones, dinero y familia forman una sola red, también donde nadie ha puesto el vínculo por escrito.'],
        ['Entregar', 'Un informe con hechos numerados, o un paquete con todas las páginas que los respaldan. Se abre sin Gotha.'],
      ],
    },
    asks: {
      title: 'Lo que pregunta una organización antes de empezar',
      items: [
        ['Una copia propia', 'Cada persona que inicia sesión tiene su base de datos, sus archivos y sus claves, protegidos por una contraseña y, si lo desea, por un código del teléfono.'],
        ['En el navegador o en Mac', 'En el navegador no hay nada que instalar. En Mac, las fichas son archivos en su propia computadora, y un solo archivo las lleva de un lado al otro.'],
        ['Las listas, en casa', 'Las listas oficiales de sanciones se descargan enteras y se cotejan en su copia, así que quienes las publican no se enteran de a quién investiga usted.'],
        ['Su modelo de lenguaje', 'Usted conecta el modelo que prefiera y decide qué lee. Los registros, las listas de sanciones y las comprobaciones periódicas son gratuitos.'],
        ['Con las pruebas incluidas', 'Cada hecho tiene una fuente, una copia fechada y las palabras en que se apoya. Cada búsqueda queda anotada, también la que no encontró nada.'],
        ['Y de ahí, a otras herramientas', 'Informes en PDF, pruebas en un archivo ZIP, fichas en una hoja de cálculo, redes para Gephi, yEd y Cytoscape.'],
      ],
    },
    ask: '¿Cuál es su oficio?',
  },
  pages: {
    government: {
      title: 'OSINT para gobiernos y contratación pública · Gotha',
      description: 'Revise licitantes, dueños y conflictos de interés antes de que se mueva el dinero público. Registros, contratos, lobby y sanciones, con pruebas para auditoría.',
      h1: 'El dinero público deja rastro',
      lead: 'Quién licita, de quién es el licitante y quién se sienta a ambos lados de la mesa. Gotha es un software de OSINT que lee registros mercantiles, registros de contratos y prensa, y dibuja los vínculos entre un presupuesto y las personas que hay detrás.',
      demo: 'Ver vínculos ocultos en la demo',
      scene: {
        title: 'Un pago con tarjeta, 1108 colchones',
        text: [
          'En enero de 2025, un municipio del norte de Brasil pagó con tarjeta 1,6 millones de reales a un mayorista de alimentos. Vista por sí sola, la línea de la tabla federal parece un escándalo.',
          'El contrato está en otro registro. Era para alimentos, jabón y ropa de cama, destinados a familias afectadas por lluvias fuertes. Cada registro sabe una parte, y solo juntos cuentan la historia.',
        ],
        go: 'Seguir el pago paso a paso',
        photos: [
          {
            label: 'São Miguel do Guamá, Brasil, 18 de julio de 2024',
            bar: '2 km',
            alt: 'Imagen satelital de una ciudad de tejados rojos junto a un río marrón que serpentea por una selva de color verde oscuro',
          },
        ],
        papers: [
          {
            label: 'El contrato: cestas de alimentos, kits de limpieza e higiene y ropa de cama para familias afectadas por lluvias fuertes',
            alt: 'La primera cláusula de un contrato en portugués. Enumera cestas de alimentos, kits de limpieza, kits de higiene y ropa de cama para las familias del municipio afectadas por lluvias fuertes.',
          },
          {
            label: 'Su segunda página: 1108 colchones a 415 reales',
            alt: 'Cinco líneas de una lista en letra de máquina de escribir, con colchones, mantas, fundas de almohada, sábanas y almohadas, sus cantidades y sus precios',
          },
        ],
        line: [
          ['29 de noviembre de 2024', 'La licitación prevé pagar 2.484.967 reales'],
          ['3 de enero de 2025', 'El contrato dice 1.896.054'],
          ['17 de enero de 2025', 'La tarjeta paga 1.593.082'],
          ['302.972 reales', 'La diferencia entre las dos últimas cifras, y la siguiente pregunta'],
        ],
        credit: 'Contiene datos modificados de Copernicus Sentinel de 2024. Documentos: Portal da Transparência y PNCP, el registro de contratos públicos de Brasil.',
      },
      creed: [
        'Una licitación amañada es perfecta sobre el papel',
        'Tres ofertas, tres membretes, tres firmas. En la carpeta todo está en orden, porque la carpeta se hizo para que alguien la mirara. Lo que la delata está en otra parte: en un registro mercantil a dos países de distancia, en una lista antigua de administradores, en un anuncio de boda.',
        'Gotha pone todo eso sobre una misma mesa cuando todavía se puede detener el contrato. De cada vínculo muestra dónde está escrito, para que la pregunta al licitante se pueda hacer en voz alta.',
      ],
      uses: {
        title: 'De la primera oferta a la auditoría final',
        items: [
          ['Licitantes antes de adjudicar', 'Dueños, consejos de administración, tribunales, sanciones y prensa de cada licitante, en un informe para cada uno.'],
          ['Ofertas que se conocen', 'El administrador, la dirección, el teléfono o la cuenta se repiten en dos ofertas que no deberían tener nada en común.'],
          ['Conflictos de interés', 'Cargos en consejos, participaciones, regalos y lazos familiares de quienes deciden, cada cosa con su fuente.'],
          ['Subvenciones y contratos', 'Lo que un beneficiario ya ha obtenido: adjudicaciones federales de Estados Unidos desde 2007, licitaciones en la UE, contratos en el Reino Unido.'],
          ['Declaraciones patrimoniales', 'Aeronaves, barcos e inmuebles de una persona, y de las empresas que los tienen en su lugar.'],
          ['El expediente para el auditor', 'Cada hecho con su cita, su página guardada y su fecha, en un solo paquete que se abre sin Gotha.'],
        ],
      },
      detail: {
        title: '89.054 empresas tras una misma puerta',
        text: [
          'Dos licitantes con esta dirección quizá no tengan en común más que un buzón. Dos licitantes que comparten un granero en Devon tienen algo que explicar.',
          'Gotha compara los administradores, las direcciones, las cuentas y los certificados de todos los que participan en una licitación, y una coincidencia rara pesa más que una corriente. Lo que queda arriba del todo merece una pregunta al licitante.',
        ],
        go: 'Cómo se encuentran los vínculos ocultos',
        exhibits: [
          { label: 'Shelton Street, Londres', alt: 'La planta baja, de color morado oscuro, de una casa de ladrillo en una calle estrecha, con una puerta negra' },
          {
            label: 'Empresas activas en los números 71 a 75 de Shelton Street, 31 de diciembre de 2026',
            alt: 'Una búsqueda en el registro británico: 89.054 resultados. Solo se pueden mostrar 10.000.',
          },
          {
            label: 'GOV.UK, 24 de septiembre de 2026',
            alt: 'Un comunicado de prensa: siete empresas vinculadas, cerradas tras una investigación del Insolvency Service con Companies House. Las empresas no parecían tener relación hasta que una investigación conjunta reveló dudas similares sobre su conducta.',
          },
        ],
        credit: 'Foto: Maggie Jones, dominio público, recortada. La casa de las empresas está en el otro extremo de la calle. Registro: Companies House. Comunicado: <a href="https://www.gov.uk/government/news/seven-linked-companies-shut-down-after-insolvency-service-investigation-with-companies-house">GOV.UK</a>, Open Government Licence v3.0.',
      },
      shot: {
        title: 'Después, ponga la declaración junto al mapa',
        text: [
          'En nuestro ejemplo, un viceministro declara un apartamento de 84 metros cuadrados. En el registro de la propiedad de Francia consta una villa junto al mar, comprada por una empresa por 18,4 millones de euros.',
          'Detrás de la empresa hay un holding en las Islas Vírgenes Británicas, y detrás del holding, la hija del viceministro, estudiante. Cada paso tiene su fuente, y la parcela está marcada sobre una foto aérea real.',
        ],
        alt: 'La página Property (inmuebles) de Gotha: una villa junto al mar en una foto aérea con el contorno de su parcela y, al lado, la cadena de dueños, desde una empresa y un holding hasta la hija de un viceministro',
        go: 'Ver la historia completa, hallazgo a hallazgo',
      },
      questions: {
        title: 'Preguntas para la víspera de la firma',
        items: [
          '¿Qué dos licitantes comparten dirección?',
          '¿Quién estaba en el consejo antes del cambio de nombre?',
          '¿Quién compró el terreno antes de que se anunciara la carretera?',
          '¿Quién ganó la última vez, y a quiénes les ganó?',
        ],
      },
      desks: {
        title: 'Quién abre Gotha',
        items: [
          ['Contratación pública', 'Revisa a cada licitante mientras la licitación sigue abierta.'],
          ['Auditoría', 'Va de una línea del presupuesto hasta el último dueño.'],
          ['Integridad', 'Contrasta una declaración con los registros de empresas, inmuebles y aeronaves.'],
          ['Subvenciones', 'Examina a un beneficiario antes del primer pago y recibe un aviso cuando algo cambia.'],
        ],
      },
      sources: [
        ['Contratos', 'USAspending, TED para la Unión Europea, Contracts Finder para el Reino Unido, SECOP II para Colombia.'],
        ['Empresas', 'Registros de 20 países y territorios y el índice LEI mundial. <a href="/gotha/sources/">Todos, por país</a>.'],
        ['Influencia', 'Declaraciones de lobby y donaciones de campaña de Estados Unidos, regalos a miembros de la Cámara de los Comunes y LittleSis.'],
        ['Bienes', 'Ocho registros de aeronaves, los barcos de Canadá, las escrituras de Nueva York, los padrones fiscales de varios estados de Estados Unidos, los terrenos de las empresas en Francia.'],
        ['Señales de alerta', 'Listas de sanciones, tribunales y reguladores de Estados Unidos, filtraciones offshore y la prensa en el idioma del país.'],
      ],
      faq: [
        ['¿Cómo encuentra Gotha vínculos entre licitantes?', 'Introduzca a los licitantes como empresas y deje que Gotha lea sus registros, sus sitios web y la prensa. Después compara administradores, direcciones, teléfonos, cuentas y certificados, y reúne en <a href="/gotha/docs/hidden-links/">Hidden links</a> (vínculos ocultos) todas las parejas que comparten algo, cada una con su peso y su fuente. Una coincidencia rara pesa más que una corriente.'],
        ['¿Qué países abarca?', 'Registros mercantiles de 20 países y territorios, desde el Reino Unido, Francia y Noruega hasta Brasil, Singapur y Taiwán, además del índice LEI para todo el mundo. La prensa se busca en el idioma del país. La página <a href="/gotha/sources/">Registros</a> dice qué publica cada uno.'],
        ['¿Sirve para examinar a cargos públicos?', 'Sí. Reúne cargos, empresas, participaciones, regalos e inmuebles, y sigue la <a href="/gotha/docs/influence/">influencia</a> en torno a una persona. Con una clave de OpenSanctions dice además quién se considera persona expuesta políticamente (PEP).'],
        ['¿Resistirá el resultado una auditoría?', 'Cada hecho lleva su fuente, una copia fechada de la página y las palabras en que se apoya. La lista de búsquedas muestra también dónde no se encontró nada. Un auditor puede seguir el trabajo sin tener que preguntarle a quien lo hizo.'],
        ['¿Qué hace falta para empezar?', 'El nombre de una empresa o su número. {access}'],
      ],
      ask: '¿Qué licitación abriría primero?',
    },
    defence: {
      title: 'OSINT para defensa y seguridad nacional · Gotha',
      description: 'OSINT para defensa y seguridad nacional: dueños de proveedores, control de exportaciones, sanciones, aeronaves, influencia extranjera. Cada paso, documentado.',
      h1: 'El dueño del dueño de su proveedor',
      lead: 'La pieza viene de un país amigo. El dinero que hay detrás quizá venga de otro. Gotha sigue a proveedores, dueños y aeronaves a través de las fronteras, y coteja cada nombre del camino con las listas de sanciones y de control de exportaciones.',
      demo: 'Abrir una red en la demo',
      scene: {
        title: 'Un chip británico, un dueño en Shanghái',
        text: [
          'Nexperia fabrica chips pequeños y baratos, para cafeteras y para automóviles. Cuando dejaron de llegar, en el otoño de 2025, Honda paró una fábrica en México.',
          'Algunos empiezan su vida cerca de Mánchester. ¿Quién controla la empresa de allí? Nadie, dice el registro británico. Un tribunal de Ámsterdam y un informe anual en chino tienen una respuesta más larga.',
        ],
        go: 'Seguir al dueño paso a paso',
        photos: [
          {
            label: 'El chip, en una cafetera',
            alt: 'Una placa de circuito verde con pulsadores y pequeños chips negros. Unas letras blancas dicen espresso, encendido y apagado, aroma, vapor y agua.',
          },
          { label: 'Nimega', alt: 'Una torre de oficinas oscura, con una leve curva a media altura, bajo un cielo azul' },
          { label: 'Hong Kong', alt: 'Una torre de oficinas altísima, rematada en una punta dorada, sobre una ciudad portuaria envuelta en bruma' },
        ],
        papers: [
          {
            label: 'Companies House sobre Nexperia UK, 31 de diciembre de 2026',
            alt: 'Una anotación del registro británico: la empresa sabe, o tiene motivos razonables para creer, que no hay ninguna persona ni entidad jurídica que deba inscribirse como titular del control sobre ella.',
          },
          {
            label: 'Tribunal de Apelación de Ámsterdam, octubre de 2025: Yuching es la única accionista de Nexperia Holding, y Yuching es de Wingtech',
            alt: 'Un párrafo de una resolución en neerlandés. Están marcadas las palabras que dicen que Yuching es la única accionista de Nexperia Holding y que todas las acciones de Yuching están, de forma indirecta, en manos de Wingtech.',
          },
        ],
        line: [
          ['Hazel Grove', 'Nexperia UK Ltd. Su registro no nombra a ningún dueño'],
          ['Nimega', 'Nexperia B.V. y, por encima, Nexperia Holding'],
          ['Hong Kong', 'Yuching Holding Ltd. En octubre de 2025, un tribunal puso sus votos en manos de un administrador judicial'],
          ['Shanghái', 'Wingtech Technology, <a href="https://www.nexperia.com/about/news-events/press-releases/Nexperia-s-response-on-announcement-of-US-Government-regarding-Wingtech">incluida en la Entity List de Estados Unidos</a> en diciembre de 2024'],
        ],
        credit: 'Fotos, todas recortadas, nuestras versiones bajo las mismas licencias: Raimond Spekking, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; Michielverbeek, CC BY-SA 4.0; Baycrest, <a href="https://creativecommons.org/licenses/by-sa/2.5/">CC BY-SA 2.5</a>. Marcas nuestras.',
      },
      creed: [
        'El nombre de la lista nunca firma el pedido',
        'Una empresa que está en una lista sabe que su nombre está quemado. Por eso el pedido llega de una comercializadora recién creada; el pago, de un tercer país; y la firma, de un administrador del que nadie ha oído hablar. Cada uno de ellos pasa el control.',
        'Hay cosas más difíciles de cambiar: un dueño, el número de serie de una aeronave, el certificado de un sitio web, las pocas personas que van de consejo en consejo. Ahí es donde mira Gotha.',
      ],
      uses: {
        title: 'De la pieza de repuesto a la pista de despegue',
        items: [
          ['Cadenas de suministro', 'De quién es el proveedor, de quién es su dueño y si alguno de ellos está en una lista. Se buscan uno tras otro, a través de las fronteras.'],
          ['Control de exportaciones', 'Usuarios finales e intermediarios, cotejados cada día con las listas de control de exportaciones de Estados Unidos y con las listas de sanciones de cinco autoridades.'],
          ['Influencia extranjera', 'Lobby, donaciones, regalos, puestos en consejos: quién paga, quién habla y qué une a los dos.'],
          ['Aeronaves', 'Ocho registros, uno al lado del otro. Una matrícula nueva no esconde un avión viejo.'],
          ['Dónde se tomó una foto', 'Una sombra, la altura del sol y un mapa satelital convierten una foto en un punto sobre el terreno.'],
          ['Su propio lado de la valla', 'Lo que los sitios web y el correo de un contratista le enseñan a cualquiera que mire.'],
        ],
      },
      detail: {
        title: 'Una plataforma de lanzamiento quemada, y sin fecha',
        text: [
          'En agosto de 2019, un presidente de Estados Unidos publicó esta foto de una plataforma de lanzamiento en Irán. No dijo cuándo se había tomado. La sombra de un mástil sí lo dice: entre las 09:35 y las 10:00, hora universal. En esos días, un satélite estuvo en el lugar preciso una sola vez, el 29 de agosto a las 09:44.',
          'En Gotha, una sombra son tres clics: la punta, la base y el final. Indique el lugar y el día, y le dirá a qué horas estuvo el sol a esa altura. Si no lo estuvo nunca, el día o el lugar están mal.',
        ],
        go: 'Hora y lugar a partir de una sombra',
        exhibits: [
          {
            alt: 'Una plataforma de lanzamiento redonda en un desierto, vista desde arriba. Una parte está ennegrecida por el fuego, unos rótulos señalan vehículos dañados y una torre dañada, y unos mástiles delgados proyectan su sombra.',
          },
        ],
        credit: 'Agencia Nacional de Inteligencia Geoespacial de Estados Unidos, dominio público. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Cómo se averiguó la hora</a>.',
      },
      shot: {
        title: 'Las mismas empresas, en un mapa',
        text: [
          'Las empresas de una investigación, cada una en su lugar, sobre imágenes de satélite. Que varias se junten en un pueblo pequeño dice algo que ninguna tabla habría dicho.',
          'Pulse un nombre para abrir su ficha. Las personas tienen su propio mapa.',
        ],
        alt: 'La página Map (mapa) de Gotha: ocho empresas de una investigación en sus lugares de América del Norte, América del Sur y Europa, sobre imágenes de satélite, con una lista junto al mapa',
        go: 'Abrir el mapa en la demo',
      },
      questions: {
        title: 'Preguntas que no caben en un buscador',
        items: [
          '¿De quién es la única planta que fabrica esta pieza?',
          '¿En qué consejo coinciden estos dos proveedores?',
          '¿Bajo qué bandera volaba antes esta aeronave?',
          '¿Quién le pagó al instituto que escribió el informe?',
        ],
      },
      desks: {
        title: 'Quién abre Gotha',
        items: [
          ['Seguridad de la cadena de suministro', 'Conoce a los dueños de un proveedor antes del contrato y se entera cuando cambian.'],
          ['Control de exportaciones', 'Revisa al usuario final y a la empresa que está en medio.'],
          ['Influencia extranjera', 'Sigue el dinero y los cargos desde una fundación hasta sus donantes.'],
          ['Analistas de OSINT', 'Parten de un nombre, una foto o una matrícula y llegan a un expediente que otros pueden comprobar.'],
        ],
      },
      sources: [
        ['Listas', 'Sanciones de la ONU, Estados Unidos, la UE, el Reino Unido y Canadá, y la Consolidated Screening List de Estados Unidos para el control de exportaciones.'],
        ['Empresas', 'Registros de 20 países y territorios, y el índice LEI con matrices y filiales. <a href="/gotha/sources/">Por país</a>.'],
        ['Aeronaves y barcos', 'Ocho registros de aeronaves, los barcos de Canadá y los que figuran en las listas de sanciones estadounidenses y británicas.'],
        ['Influencia', 'Declaraciones de lobby de Estados Unidos, donaciones de campaña, el registro de intereses de la Cámara de los Comunes, LittleSis.'],
        ['Terreno', 'Mapas satelitales de todo el mundo, la posición del sol en cada lugar y cada minuto, y las palabras que aparecen en una foto.'],
      ],
      faq: [
        ['¿Quién se entera de los nombres que buscamos?', '{who}'],
        ['¿Qué listas se consultan, y con qué frecuencia?', 'Seis: {lists}. La última reúne varias listas de los Departamentos de Comercio y de Estado, como la Entity List. Gotha coteja cada ficha con las seis una vez al día.'],
        ['¿Hasta dónde sigue Gotha a los dueños?', 'Los dueños de una empresa se buscan uno tras otro, hasta tres pasos, allí donde un registro los publica. El índice LEI añade matrices y filiales de todo el mundo. Desde ahí, usted continúa con un clic a partir de cualquier nombre, como en la lección sobre <a href="/gotha/courses/how-to-follow-a-company-owner-abroad/">cómo seguir a un dueño en el extranjero</a>.'],
        ['¿Podemos usar los resultados en otras herramientas?', 'Sí. Las fichas y las conexiones salen como hoja de cálculo, como tablas simples o como grafo para Gephi, yEd y Cytoscape. Vea <a href="/gotha/docs/export-people-and-networks/">Export</a> (exportar).'],
        ['¿Dónde funciona?', '{access}'],
      ],
      ask: '¿A qué proveedor conoce solo de nombre?',
    },
    police: {
      title: 'Software OSINT para policía y fuerzas de seguridad · Gotha',
      description: 'OSINT para policía: personas, empresas, cuentas, fotos y billeteras cripto en una cronología, con páginas guardadas, sumas de verificación y búsquedas anotadas.',
      h1: 'El caso está en las fechas',
      lead: 'Un sitio web registrado de noche. Una empresa con un solo administrador. Un barco que cambia de nombre. Cada cosa consta en un registro distinto. Gotha las pone en una misma línea de tiempo y guarda la prueba de cada punto.',
      demo: 'Ver una investigación en la demo',
      scene: {
        title: 'Cinco nombres, un número',
        text: [
          'En enero de 2026, la Marina francesa detuvo un petrolero entre España y Marruecos. La orden que obliga a todos a mantenerse a 500 metros no dice en ningún momento cómo se llama el barco. Da su número.',
          'Los nombres, las banderas y los dueños cambian. El número es el mismo desde el astillero hasta el desguace, y cada cambio tiene una fecha que alguien anotó.',
        ],
        go: 'Seguir el barco paso a paso',
        photos: [
          {
            label: 'Róterdam, 8 de febrero de 2018',
            alt: 'Un gran petrolero azul y blanco visto desde atrás en un atracadero, con el nombre HS Tosca en la popa. A su lado hay una barcaza pequeña, y en la otra orilla, unas grúas.',
          },
        ],
        papers: [
          {
            label: 'Orden del prefecto marítimo del Mediterráneo, 23 de enero de 2026',
            alt: 'El artículo 1 de una orden en francés. Prohíbe navegar, fondear, bucear y bañarse a menos de 500 metros del barco con la referencia IMO 9288851. El número está marcado.',
          },
          {
            label: 'El mismo número en la popa, ocho años antes',
            alt: 'La popa azul de un petrolero con tres líneas en letras blancas: HS Tosca, Valletta, IMO 9288851',
          },
        ],
        line: [
          ['Octubre de 2004', 'HS Tosca, más tarde con bandera de Malta'],
          ['Diciembre de 2018', 'Carlton, Islas Marshall'],
          ['Julio de 2022', 'Carl. Liberia, Gabón, Barbados'],
          ['Abril de 2025', 'Grinch. Comoras, una bandera en duda'],
          ['Mayo de 2026', 'Transformer, Rusia'],
        ],
        credit: 'Foto: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, recortada, nuestra versión bajo la misma licencia. Nombres y banderas: VesselFinder. Marcas nuestras.',
      },
      creed: [
        'La gente olvida. Los registros guardan la fecha',
        'Un testigo recuerda que fue en primavera. El registro de dominios recuerda el dos de marzo. Un sospechoso nunca ha oído hablar de la empresa. El registro mercantil lo tiene como administrador durante once semanas.',
        'Buena parte de un caso está hoy a la vista de todos, repartida por cientos de sitios que no saben nada unos de otros. Gotha la reúne, le pone fecha y la ordena, y hechos que nadie había relacionado quedan uno al lado del otro.',
      ],
      uses: {
        title: 'De un nombre al expediente para el juez',
        items: [
          ['Cuentas', 'Un nombre de usuario en más de 80 sitios, y dos perfiles frente a frente: ¿un dueño o dos?'],
          ['Fraude y sociedades pantalla', 'Empresas que comparten un administrador, una dirección, un teléfono o un certificado, aunque nadie lo haya puesto por escrito.'],
          ['Billeteras de criptomonedas', 'Una dirección de Bitcoin, Ethereum o TRON: qué contiene, cuándo se usó y si la OFAC nombra a su dueño.'],
          ['Fotos', 'El día, la cámara y las palabras de la imagen, y el lugar donde la sombra encaja.'],
          ['Correos sospechosos', 'Quién firmó de verdad un correo, por dónde llegó y qué no encaja en él.'],
          ['Bienes', 'Aeronaves, barcos e inmuebles de una persona, y de las empresas que los tienen en su lugar.'],
        ],
      },
      detail: {
        title: 'El tribunal preguntó de dónde salía la copia',
        text: [
          'De las condiciones de una casa de subastas dependían 142.000 dólares, y la página había desaparecido de su sitio web. Ante los jueces llegaron dos copias. Rechazaron las dos, porque nadie podía decir de primera mano de dónde venían.',
          'Pulse un botón en el navegador, y Gotha guarda la página que tiene abierta: su imagen, sus palabras, la dirección, la hora y una suma de verificación SHA-256. La frase que usted haya marcado llega como cita.',
          'Al final, todo el caso sale en un solo paquete que se abre en cualquier computadora. Un fiscal lee el hecho, la página que lo respalda y el camino que llevó hasta allí.',
        ],
        go: 'Qué contiene el paquete',
        exhibits: [
          {
            label: 'Tribunal de Apelaciones de Estados Unidos para el Quinto Circuito, 20 de enero de 2022',
            alt: 'Un párrafo de una sentencia. Hay dos pasajes marcados: no hubo testimonio que autenticara la página web archivada, y un archivo privado de internet no llega a ser una fuente cuya exactitud no pueda cuestionarse razonablemente.',
          },
        ],
        credit: 'Dominio público, marcas nuestras. <a href="/gotha/courses/how-to-save-a-web-page-as-evidence/">El caso, y cómo guardar una página</a>.',
      },
      shot: {
        title: 'Le preguntarán dónde no miró',
        text: [
          'Cada búsqueda queda anotada con su lugar, su hora y su motivo. También las vacías: 24 lugares donde no había nada son parte de la respuesta.',
          'Las llamadas y las visitas a un archivo entran en la misma lista, y así el trabajo de meses se lee de una sola vez.',
        ],
        alt: 'La lista What was searched (qué se buscó) en la ficha de Elena Márquez en Gotha: 32 búsquedas, 8 con resultado y 24 sin él, y un botón para descargar la lista como tabla',
        go: 'Cómo se anotan las búsquedas',
      },
      questions: {
        title: 'Preguntas de la primera hora de un caso',
        items: [
          '¿Cómo se llamaba esta cuenta hace un año?',
          '¿Qué empresa apareció la semana en que se fue el dinero?',
          '¿Dónde estaba él cuando tomó esta foto?',
          '¿Quién es administrador de las dos empresas?',
        ],
      },
      desks: {
        title: 'Quién abre Gotha',
        items: [
          ['Delitos económicos', 'Ve qué empresas, direcciones y personas forman parte de una misma trama.'],
          ['Ciberdelincuencia', 'Parte de un dominio, una billetera o un nombre de usuario y llega a un nombre y apellido.'],
          ['Recuperación de activos', 'Encuentra lo que está a nombre de una empresa o de un pariente.'],
          ['Fiscalía', 'Recibe los hechos con sus páginas, en un orden que se puede leer en voz alta.'],
        ],
      },
      sources: [
        ['Cuentas', 'Perfiles públicos en más de 80 sitios, versiones anteriores de un perfil, publicaciones y sus imágenes.'],
        ['Empresas', 'Registros de 20 países y territorios, filtraciones offshore, sentencias de tribunales de Estados Unidos. <a href="/gotha/sources/">Por país</a>.'],
        ['Web', 'La antigüedad de un dominio, sus certificados y los otros sitios a los que está unido, direcciones IP y nodos de salida de Tor.'],
        ['Dinero', 'Bitcoin, Ethereum y TRON, contratos públicos, listas de sanciones.'],
        ['Bienes', 'Ocho registros de aeronaves, los barcos de Canadá, escrituras y padrones fiscales de Estados Unidos, los terrenos de las empresas en Francia.'],
      ],
      faq: [
        ['¿Cómo se conservan las pruebas de fuentes abiertas?', 'Como una copia de la página, con su imagen, su texto, la dirección, la hora y una suma de verificación SHA-256. La suma cambia en cuanto cambia una sola letra, así que cualquiera puede comprobar más tarde si la copia sigue siendo la misma. <a href="/gotha/docs/hand-over-the-evidence/">El paquete</a> explica cómo hacerlo en Mac, en Windows y en Linux.'],
        ['¿Puede Gotha guardar páginas que exigen una cuenta?', 'Usted abre la página en su propio navegador, y <a href="/gotha/docs/save-a-page-as-evidence/">un botón</a> se la entrega a Gotha. Funciona en X, LinkedIn, Instagram y Facebook como en cualquier otro sitio.'],
        ['¿Cómo se distingue a los homónimos?', 'Cada página se contrasta con lo que ya se sabe: el empleador, el lugar, la edad, la profesión. Los desconocidos se apartan, y una página dudosa se convierte en una pregunta para usted, con lo que habla a favor y lo que habla en contra.'],
        ['¿Quién se entera de los nombres que buscamos?', '{who}'],
        ['¿Cómo se comparte un caso entre colegas?', 'Como paquete de pruebas, como informe o <a href="/gotha/docs/export-people-and-networks/">exportado</a> a una hoja de cálculo o a un grafo. Los datos personales solo se incluyen si usted los marca. {access}'],
      ],
      ask: '¿Cuál es el primer nombre de su caso?',
    },
    cyber: {
      title: 'OSINT para inteligencia de ciberamenazas (CTI) · Gotha',
      description: 'OSINT para ciberinteligencia: dominios parecidos, correos de phishing, certificados, filtraciones, y las cuentas y empresas que hay detrás. Solo datos abiertos.',
      h1: 'A una letra de su nombre',
      lead: 'Antes de la factura falsa llega el dominio falso. Gotha encuentra los nombres que se parecen al suyo, muestra cuáles pueden recibir correo y sigue el certificado, la cuenta y la empresa que hay detrás.',
      demo: 'Ver un dominio comprobado en la demo',
      scene: {
        title: '32 nombres, una campaña',
        text: [
          'En septiembre de 2024, el FBI tomó el control de 32 dominios. Algunos solo se distinguían de un periódico real por la terminación, como tagesspiegel[.]co y lemonde[.]ltd.',
          'Los agentes tenían fichas de clientes y pagos. Los libros públicos de internet habían anotado algunos de esos mismos vínculos, con exactitud de segundos y gratis para quien quiera leerlos.',
        ],
        go: 'Encontrar los vínculos paso a paso',
        photos: [],
        papers: [
          {
            label: 'La declaración jurada, 4 de septiembre de 2024',
            alt: 'El encabezado de un documento judicial: Estados Unidos de América contra ciertos dominios, presentado bajo secreto, declaración jurada en apoyo de una orden de incautación. El primer párrafo habla de la incautación de 32 dominios de internet usados en campañas de influencia conocidas como Doppelganger.',
          },
          {
            label: 'Los certificados de lemonde[.]ltd en el registro público',
            alt: 'Una lista de certificados de lemonde.ltd con las fechas de inicio marcadas: abril y junio de 2023, y después nada hasta el 4 de septiembre de 2024, cuando el nombre ya estaba en manos del FBI.',
          },
        ],
        line: [
          ['1 segundo', 'entre el registro de sueddeutsche[.]co y el de tagesspiegel[.]co'],
          ['3 segundos', 'entre grenzezank[.]com y lexomnium[.]com, comprados con un mismo pago'],
          ['20:10 a 20:13', 'los minutos en que se renovaron 18 certificados de tres de los nombres'],
          ['4 de septiembre de 2024', 'el día en que los nueve nombres de nuestra lección recibieron un certificado nuevo. Era del FBI'],
        ],
        credit: 'Departamento de Justicia de Estados Unidos, dominio público, recortado. Certificados: crt.sh, marcas nuestras.',
      },
      creed: [
        'Los ataques se preparan en público',
        'Un dominio hay que registrarlo. Un certificado hay que emitirlo, y los registros públicos toman nota. Un servidor de correo hay que nombrarlo. Una cuenta necesita un pasado.',
        'Nada de esto es secreto, y casi nadie lo vigila. Gotha lo lee desde fuera, como lo hace el otro bando, y después da el paso que un feed no da: de la huella técnica a las personas y las empresas.',
      ],
      uses: {
        title: 'De un indicador a un nombre',
        items: [
          ['Dominios parecidos', 'Nombres registrados que se distinguen del suyo por una o dos letras, y cuáles de ellos reciben correo.'],
          ['Correos de phishing', 'La firma, el recorrido por los servidores, el enlace que lleva a otra parte. El correo se lee y no se guarda.'],
          ['Dominios, direcciones IP, billeteras', 'Antigüedad, alojamiento, certificados y vecinos de un dominio, nodos de salida de Tor y billeteras que la OFAC ha puesto en su lista.'],
          ['La persona detrás de una cuenta', 'Un nombre de usuario en más de 80 sitios, y lo que una cuenta decía de sí misma hace años.'],
          ['Filtraciones y ransomware', 'Filtraciones publicadas y reivindicaciones de grupos de ransomware que nombran a una empresa.'],
          ['Proveedores', 'La cara visible de un proveedor: correo falsificado, portales olvidados, nombres de los que alguien podría apoderarse.'],
        ],
      },
      detail: {
        title: 'Basta un nombre de usuario para empezar',
        text: [
          'Quien registra un dominio falso tiene una cuenta en alguna parte, y las cuentas tienen un pasado. Siga una de ellas desde el nombre de usuario hasta su dueño, hasta lo que decía de sí misma hace diez años y hasta un correo que no viene de donde dice venir.',
        ],
        go: '¿Un dueño o dos?',
        exhibits: [],
        credit: '',
      },
      shot: {
        title: 'Lo que un atacante ve de usted',
        text: [
          'Correo que cualquiera puede falsificar. Un portal de 2019 que todavía responde. Un doble de su dominio con buzón propio. Gotha lo lee todo en los datos abiertos y en la página pública.',
          'Cada punto dice qué puede pasar, qué lo remedia y dónde verlo con sus propios ojos. Envíeselo a quien pueda cerrar la brecha.',
        ],
        alt: 'La página Security (seguridad) de Solar Altiplano en Gotha: los correos falsificados solo se cuentan, hay sitios que pertenecen a la empresa y tres dominios que se parecen al suyo, dos de ellos capaces de recibir correo',
        go: 'Cómo leer la página Security',
      },
      questions: {
        title: 'Preguntas antes de la próxima campaña',
        items: [
          '¿Cuáles de nuestros dobles pueden recibir correo esta noche?',
          '¿Qué más figura en este certificado?',
          '¿Cómo se llamaba esta cuenta el año pasado?',
          '¿A qué proveedor se puede suplantar?',
        ],
      },
      desks: {
        title: 'Quién abre Gotha',
        items: [
          ['Inteligencia de amenazas', 'Convierte un dominio o un nombre de usuario en un retrato de quien está detrás.'],
          ['Respuesta a incidentes', 'Lee el correo y el dominio mientras el caso todavía está caliente.'],
          ['Protección de marca', 'Conoce a los dobles antes que los clientes.'],
          ['Riesgo de terceros', 'Mira a un proveedor como lo haría un atacante.'],
        ],
      },
      sources: [
        ['Dominios', 'Datos de registro, DNS, registros de certificados, alojamiento, versiones anteriores de un sitio.'],
        ['Correo', 'DMARC, SPF y DKIM, la firma de un correo y el camino que siguió.'],
        ['Incidentes', 'Filtraciones publicadas en Have I Been Pwned, reivindicaciones de grupos de ransomware.'],
        ['Cuentas', 'Perfiles públicos en más de 80 sitios, publicaciones, nombres anteriores.'],
        ['Dinero y empresas', 'Billeteras de criptomonedas, listas de sanciones, registros mercantiles de 20 países y territorios. <a href="/gotha/sources/">Por país</a>.'],
      ],
      faq: [
        ['¿Escanea Gotha los sistemas que examina?', 'Lee datos abiertos: DNS, registros de certificados, datos de registro de dominios, páginas públicas y listas publicadas. No se escanean puertos ni se prueba nada, así que también se puede examinar a un proveedor o a un competidor. La lección sobre <a href="/gotha/courses/how-to-see-what-a-company-exposes-online/">lo que una empresa deja a la vista en internet</a> muestra el método a mano.'],
        ['¿Cómo se encuentran los dominios parecidos?', 'Gotha forma los nombres que se confunden fácilmente con el suyo, con una letra repetida, una letra cambiada o una cifra en lugar de una letra, y pregunta cuáles están registrados y cuáles reciben correo. Marca los que comparten un certificado, y vuelve a buscarlos cuando llega un <a href="/gotha/docs/check-an-email/">correo</a>.'],
        ['¿Puede vigilar un dominio?', 'Sí. La comprobación de una empresa que ya tiene ficha se repite cada 30 días, o con la frecuencia que usted elija, y lo nuevo, sea un doble, una filtración o una reivindicación, aparece en <a href="/gotha/docs/history-and-changes/">What\'s new</a> (novedades). Un bot de Telegram propio puede avisarle de que se encontró algo.'],
        ['¿Cómo llegan los hallazgos a nuestras herramientas?', 'Como hoja de cálculo, como tablas simples o como grafo para Gephi, yEd y Cytoscape. Vea <a href="/gotha/docs/export-people-and-networks/">Export</a> (exportar).'],
        ['¿Es una alternativa a Maltego?', 'Para muchas tareas, sí: análisis de vínculos, dominios, cuentas y empresas, con una fuente para cada línea. El artículo <a href="/blog/maltego-alternatives/">Alternativas a Maltego</a> ordena las herramientas por tarea, la nuestra entre ellas. {access}'],
      ],
      ask: '¿Cómo se ve su dominio desde fuera?',
    },
    banking: {
      title: 'OSINT para bancos: KYB, AML, beneficiarios finales · Gotha',
      description: 'OSINT para bancos: vea quién está detrás de un 24%, coteje clientes cada día con seis listas oficiales y guarde pruebas para cumplimiento, crédito y auditoría.',
      h1: 'Nadie llega al 44,95% por casualidad',
      lead: 'Donde la regla dice 50, una participación termina en 44,95. Donde la ley pregunta a partir de 25, se queda en 24. Gotha mira detrás de cada accionista, muestra dónde se juntan las líneas y coteja los nombres con las listas de sanciones todos los días.',
      demo: 'Leer un informe en la demo',
      scene: {
        title: 'Bloqueada, y en ninguna lista',
        text: [
          'La mayor refinería de alúmina de la Unión Europea está a orillas del Shannon, en el oeste de Irlanda. El 6 de abril de 2018 quedó bloqueada por las sanciones estadounidenses. Quien buscó su nombre en la lista no encontró nada.',
          'El que estaba en la lista era su dueño, y la refinería era suya por completo. Una búsqueda por nombre termina en el nombre. Una cadena de dueños sigue más allá.',
        ],
        go: 'Hacer las cuentas paso a paso',
        photos: [
          {
            label: 'Aughinish, Irlanda, 28 de junio de 2018',
            alt: 'Vista satelital de un estuario con marea baja. En una punta de tierra hay una refinería de edificios blancos y rojizos, de ella sale un largo muelle, y al sur se extienden grandes balsas rojas entre campos verdes.',
          },
        ],
        papers: [
          {
            label: 'La regla: guía del Tesoro de Estados Unidos, 2014',
            alt: 'Un párrafo de una guía impresa. Toda entidad que pertenezca en conjunto, de forma directa o indirecta, en un 50 por ciento o más a una o varias personas bloqueadas se considera también bloqueada, figure o no la propia entidad en la lista.',
          },
          {
            label: 'El acuerdo: carta del Tesoro al Congreso, 19 de diciembre de 2018',
            alt: 'Cuatro líneas impresas. La participación en En+ se reducirá de aproximadamente el 70 por ciento al 44,95 por ciento, y no podrá aumentar en el futuro.',
          },
        ],
        line: [
          ['6 de abril de 2018', 'Rusal entra en la lista. Su refinería no, y queda bloqueada de todos modos'],
          ['50%', 'A partir de esta participación, una empresa se considera bloqueada, esté su nombre en la lista o no'],
          ['44,95%', 'La participación que queda en lo alto de la cadena después del acuerdo'],
          ['27 de enero de 2019', 'Rusal sale de la lista, y la refinería queda libre'],
        ],
        credit: 'Contiene datos modificados de Copernicus Sentinel de 2018, imagen recortada y aclarada. Documentos: Tesoro de Estados Unidos, dominio público, marcas nuestras.',
      },
      creed: [
        'El formulario lo completó el cliente',
        'El esquema de la estructura viene del cliente. También la lista de dueños, la finalidad de la cuenta y el nombre del administrador. Quien solo le pregunta al cliente recibe la respuesta del cliente.',
        'Gotha les pregunta a todos los demás: los registros de otros países, los tribunales, los registros de contratos, los papeles offshore, la prensa en el idioma del lugar. Entonces usted tiene dos versiones, y sus preguntas empiezan en la diferencia entre ellas.',
      ],
      uses: {
        title: 'Del alta del cliente al comité de crédito',
        items: [
          ['KYB y alta de clientes', 'Quién es la empresa, quién la dirige y de quién es, según el registro y no según el folleto.'],
          ['Beneficiarios finales', 'Los dueños detrás de los dueños, hasta tres pasos, y la persona en la que coinciden varios de ellos.'],
          ['Sanciones, todos los días', 'Todos los clientes con ficha, cotejados con seis listas una vez al día. Si hay una inclusión nueva, le espera por la mañana.'],
          ['Decisiones de crédito', 'Demandas por facturas sin pagar, cuentas anuales fuera de plazo, multas y el tono de la prensa, antes de que se reúna el comité.'],
          ['Personas expuestas políticamente', 'Cargos, familia, empresas, regalos e inmuebles de los clientes que piden una mirada más detenida.'],
          ['Fraude en facturas y transferencias', 'El correo con el nuevo número de cuenta: quién lo firmó y de quién es en realidad el dominio.'],
        ],
      },
      detail: {
        title: 'Llamarse igual no es ser el mismo',
        text: [
          'Un hombre quiso comprar un auto y le dijeron que figuraba en una lista de terroristas. No era así. Alguien había comparado nombres y apellidos, y nada más. Al final, en el caso había 8185 personas.',
          'Gotha compara el año de nacimiento, el país, el número de registro y la dirección, y dice qué coincide y qué no. Una coincidencia débil se convierte en una pregunta para usted.',
          'Lo hace todos los días, con las seis listas. Una revisión anual duerme los otros 364.',
        ],
        go: 'Cómo se detectan los cambios',
        exhibits: [
          {
            label: 'Corte Suprema de Estados Unidos, TransUnion v. Ramirez, 25 de junio de 2021',
            alt: 'Un párrafo de una sentencia. Hay una frase marcada: TransUnion no comparó ningún dato aparte de los nombres y los apellidos. El texto añade que el producto generó muchos falsos positivos.',
          },
        ],
        credit: 'Dominio público, marcas nuestras. <a href="/gotha/courses/how-to-tell-two-people-with-the-same-name-apart/">Cómo distinguir a dos personas con el mismo nombre</a>.',
      },
      shot: {
        title: 'Dos analistas, el mismo nivel de riesgo',
        text: [
          'El nivel de riesgo sale de reglas fijas, así que los mismos hallazgos dan siempre el mismo resultado. Cada hallazgo tiene un número, y el número lleva a la fuente.',
          'El análisis se escribe a partir de esos hechos numerados. Una frase sin número no se queda. También se nombra lo que no se revisó, y las preguntas para el cliente están listas para la reunión.',
        ],
        alt: 'Parte de un informe de due diligence en Gotha: la demanda de dos proveedores por pagos atrasados, una multa y un análisis cuyas frases citan hechos numerados',
        go: 'Leer el informe completo',
      },
      questions: {
        title: 'Preguntas antes de abrir la cuenta',
        items: [
          '¿De quién es el 24% por el que nadie preguntó?',
          '¿Cuáles de nuestros clientes tienen a este mismo administrador?',
          '¿Ha estado el prestatario en los tribunales por facturas sin pagar?',
          '¿Qué ha pasado desde la última revisión?',
        ],
      },
      desks: {
        title: 'Quién abre Gotha',
        items: [
          ['Alta de clientes', 'Conoce la estructura antes de que el cliente la explique.'],
          ['Cumplimiento', 'Se entera de una inclusión nueva en las listas en el plazo de un día.'],
          ['Crédito', 'Lee lo que el balance del prestatario no cuenta.'],
          ['Auditoría interna', 'Sigue una decisión hasta la página en que se apoyó.'],
        ],
      },
      sources: [
        ['Dueños', 'Registros de 20 países y territorios, el índice LEI, las personas con control significativo del Reino Unido, los beneficiarios finales de Estonia. <a href="/gotha/sources/">Por país</a>.'],
        ['Sanciones', 'La ONU, Estados Unidos, la UE, el Reino Unido y Canadá, el control de exportaciones de Estados Unidos y, con una clave, OpenSanctions.'],
        ['Litigios', 'Sentencias de tribunales de Estados Unidos, avisos y acuerdos de agencias estadounidenses, filtraciones offshore.'],
        ['Negocio', 'Contratos públicos, productos retirados del mercado, documentos presentados ante la SEC, cuentas anuales fuera de plazo donde un registro las señala.'],
        ['Prensa', 'Noticias en el idioma del país, cada artículo ponderado según quién lo dice.'],
      ],
      faq: [
        ['¿Qué listas de sanciones se consultan, y con qué frecuencia?', 'Seis: {lists}. Se descargan enteras y se comparan con todas sus fichas una vez al día, en su propia copia. Lo que el día anterior no estaba aparece en <a href="/gotha/docs/history-and-changes/">What\'s new</a> (novedades).'],
        ['¿De dónde salen los beneficiarios finales, o titulares reales?', 'De los registros que los publican, como los del Reino Unido y Estonia, de las matrices y filiales del índice LEI y de los documentos que usted <a href="/gotha/docs/read-a-document/">le dé a leer a Gotha</a>. La tabla de <a href="/blog/beneficial-ownership-register-by-country/">registros de beneficiarios finales por país</a> muestra dónde está abierta la puerta.'],
        ['¿Cómo se determina el nivel de riesgo?', 'Con reglas fijas, a partir de los hallazgos: la inclusión en una lista, una empresa cerrada, una demanda, una multa, cuentas fuera de plazo. <a href="/gotha/docs/due-diligence-report/">El informe</a> nombra cada hallazgo con su fuente, así que el nivel se puede rastrear y defender.'],
        ['¿Qué pasa cuando un nombre coincide por casualidad?', 'Gotha compara el año de nacimiento, el país, el número de registro y la dirección, y dice qué coincide y qué no. Una coincidencia débil se convierte en una pregunta para usted, no en una alarma. Su respuesta queda guardada.'],
        ['¿Qué podemos mostrarle a un auditor?', 'El informe en PDF, el <a href="/gotha/docs/hand-over-the-evidence/">paquete de pruebas</a> con las páginas guardadas y la lista de todo lo que se buscó, día por día. {access}'],
      ],
      ask: '¿Qué cliente volvería a revisar?',
    },
    insurance: {
      title: 'OSINT para seguros: fraude, siniestros y suscripción · Gotha',
      description: 'OSINT para aseguradoras: encuentre siniestros que comparten administrador, oficina o foto, feche la imagen de los daños y conozca la empresa antes de la póliza.',
      h1: 'Todo siniestro tiene su testigo',
      lead: 'Un satélite sobre el canal, el reloj de una cámara, una fecha en un registro. Gotha pone la reclamación junto a los registros públicos y muestra en qué punto se separan.',
      demo: 'Ver vínculos ocultos en la demo',
      scene: {
        title: 'Tres versiones de una misma mañana',
        text: [
          'Durante seis días, el Ever Given estuvo atravesado en el canal de Suez. La mañana del 29 de marzo de 2021 estaba a flote, dijo un agente marítimo. Había girado, dijo la autoridad del canal. No estaba a flote, dijo su dueño.',
          'A las 10:41 pasó un satélite por encima. No tenía ningún interés en el asunto, y su imagen es gratuita.',
        ],
        go: 'Mida usted la imagen',
        photos: [
          {
            label: 'El canal cerca de Suez',
            alt: 'Imagen satelital del canal de Suez entre campos de color verde oscuro y un desierto claro. Un barco largo con contenedores blancos lo cruza de orilla a orilla.',
          },
          { label: '24 de marzo de 2021', alt: 'El barco visto de cerca desde arriba, atravesado en el canal de orilla a orilla, con las filas de contenedores a la vista' },
          {
            label: '29 de marzo, 10:41',
            alt: 'El mismo lugar cinco días después. La popa del barco se ha apartado de la orilla occidental; la proa sigue tocando la oriental.',
          },
        ],
        papers: [],
        line: [
          ['07:31', 'Un sitio de noticias informa de que el barco está a flote'],
          ['102 metros', 'de la popa a la orilla, dice la autoridad del canal'],
          ['10:41', 'La imagen: 106 metros, y la proa todavía en la orilla'],
          ['15:05', 'El barco queda libre, dice el informe del accidente dos años después'],
        ],
        credit: 'Contiene datos modificados de Copernicus Sentinel de 2021, imagen aclarada. El barco mide 400 metros de largo.',
      },
      creed: [
        'Cada siniestro llega solo',
        'Un expediente, un tramitador, un daño. Por separado, todos son verosímiles. De eso vive una red de fraude: cuenta con que nadie ponga los expedientes uno al lado del otro.',
        'Gotha los pone uno al lado del otro. Un administrador que reaparece, una oficina que comparten cuatro empresas, un teléfono, una cámara: lo que sale dos veces pasa al primer lugar, con la página en que se encontró. Los clientes honrados cobran antes, porque usted sabe dónde mirar.',
      ],
      uses: {
        title: 'De la solicitud a la indemnización',
        items: [
          ['Siniestros que van juntos', 'Empresas y personas de expedientes distintos que comparten un administrador, una dirección, un teléfono o una cuenta.'],
          ['Fotos de los daños', 'Cuándo se tomó una foto y con qué cámara, y si ya está en alguna de sus fichas.'],
          ['Suscripción', 'Dueños, demandas, multas, productos retirados del mercado y prensa de una empresa, antes de fijar la prima.'],
          ['Corredores fantasma', 'Un sitio web del mes pasado, una cuenta sin historial, una empresa que ningún registro conoce.'],
          ['Aeronaves, yates, edificios', 'De quién es el bien asegurado, desde cuándo y a través de qué empresa.'],
          ['El expediente para el abogado', 'Hechos, páginas, imágenes y sumas de verificación en un solo paquete que se abre sin Gotha.'],
        ],
      },
      detail: {
        title: 'Para la cámara eran las 05:30. Para el sol, las 11:33',
        text: [
          'La sombra es la de la Torre Eiffel. Según el archivo, son las cinco y media de la mañana del 17 de diciembre de 2005, y a esa hora París estaría a oscuras. El reloj de la cámara iba seis horas atrasado, como si acabara de llegar de Nueva York.',
          'Una foto trae consigo un archivo, y el archivo muchas veces sabe el día, la cámara y la ciudad. Gotha lee esos datos, y una sombra los pone a prueba. Entonces los daños tienen fecha, y usted puede compararla con el día en que empezó la póliza.',
          'También la cámara tiene un número. Cuando dos siniestros de dos ciudades se fotografiaron con la misma, alguien tiene que explicarlo.',
        ],
        go: 'Lo que dice el archivo de una foto',
        exhibits: [{ alt: 'París desde arriba. Una sombra ancha cae sobre las casas y, casi en línea con ella, se alza en el horizonte un único edificio alto.' }],
        credit: 'Foto: Brian Jeffery Beggerly, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>, recortada. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Cómo se averiguó la hora</a>.',
      },
      shot: {
        title: 'El pie de foto dice una cosa; la sombra, otra',
        text: [
          'Donde el archivo calla, la imagen todavía habla. Un muelle, cuatro yates y un edificio redondo fijan el lugar. La longitud de una sombra fija la hora.',
        ],
        alt: 'Una foto en tres pasos en Gotha',
        go: 'Cómo se encuentra un lugar',
      },
      questions: {
        title: 'Preguntas antes de que salga el dinero',
        items: [
          '¿En qué otros siniestros aparece esta dirección?',
          '¿Este techo ya estaba roto en primavera?',
          '¿De quién era la empresa un mes antes del incendio?',
          '¿Desde cuándo existe este corredor?',
        ],
      },
      desks: {
        title: 'Quién abre Gotha',
        items: [
          ['Investigación de fraudes', 'Ve la red que hay detrás de siniestros sueltos y puede mostrar cada vínculo.'],
          ['Siniestros', 'Comprueba una empresa, una foto o un correo en minutos, y paga lo que está claro.'],
          ['Suscripción', 'Conoce dueños, litigios y multas antes de dar un precio.'],
          ['Cartera y reaseguro', 'Se entera cuando una empresa asegurada cambia de manos, recibe una demanda o entra en una lista.'],
        ],
      },
      sources: [
        ['Empresas', 'Registros de 20 países y territorios con administradores, dueños y fechas. <a href="/gotha/sources/">Por país</a>.'],
        ['Litigios', 'Sentencias de tribunales de Estados Unidos, reguladores, alimentos, medicamentos y dispositivos médicos retirados del mercado, la prensa en el idioma del país.'],
        ['Imágenes', 'El archivo de una foto, el número de la cámara, las palabras de la imagen, la sombra y el sol, mapas satelitales.'],
        ['Huellas', 'La antigüedad de un sitio web, sus certificados, cuentas, teléfonos, firmas de correos.'],
        ['Bienes', 'Ocho registros de aeronaves, los barcos de Canadá, escrituras y padrones fiscales de Estados Unidos, los terrenos de las empresas en Francia.'],
      ],
      faq: [
        ['¿Cómo relaciona Gotha dos siniestros?', 'Cree una ficha para las empresas y las personas de cada siniestro, o deje que Gotha <a href="/gotha/docs/read-a-document/">lea los documentos</a>. Las busca en los registros y en la web, y compara todo lo que tienen: administradores, direcciones, teléfonos, cuentas, certificados, imágenes. Lo que comparten aparece en <a href="/gotha/docs/hidden-links/">Hidden links</a> (vínculos ocultos).'],
        ['¿Se puede saber cuándo se tomó una foto de los daños?', 'Muchas veces. El archivo original guarda la hora, la cámara y su número, y a veces el lugar. Cuando la foto ha pasado por una aplicación de mensajería, esos datos ya no están, y toman el relevo la <a href="/gotha/docs/where-a-photo-was-taken/">sombra y el entorno</a>. Pida el original y conserve la suma de verificación.'],
        ['¿Sirve también para la suscripción?', 'Sí. Un <a href="/gotha/docs/due-diligence-report/">informe</a> sobre una empresa tarda segundos una vez hechas las comprobaciones: dueños, sanciones, tribunales, reguladores, productos retirados del mercado y prensa, con un nivel de riesgo que sale de reglas fijas y preguntas que conviene hacer antes de firmar.'],
        ['¿Detecta cambios durante la vigencia de la póliza?', 'Cada ficha se coteja todos los días con las listas de sanciones, y las demás comprobaciones gratuitas se repiten cada 30 días. Un dueño nuevo, una demanda o un contrato salen a la luz por sí solos.'],
        ['¿Dónde funciona?', '{access}'],
      ],
      ask: '¿Qué siniestro no se le va de la cabeza?',
    },
  },
  lessons: {
    'how-to-search-government-spending-in-another-language': [
      'Cómo encontrar un pago público en un idioma que no lee',
      'Un alcalde de Brasil, una empresa de alimentos y un pago con tarjeta que encontraron 13 equipos. Un ejercicio de OSINT con datos abiertos en portugués, que también aclara para qué era el dinero.',
    ],
    'companies-registered-at-the-same-address': [
      'Cuándo una dirección o un administrador en común unen de verdad a dos empresas',
      'Unas 89.000 empresas comparten un edificio de Londres. Un ejercicio para distinguir un vínculo real entre dos empresas de una casualidad, y para dibujarlo de modo que otros puedan comprobarlo.',
    ],
    'ofac-50-percent-rule-example': [
      'Las listas de sanciones y la regla del 50%, con un ejemplo real',
      'Una refinería de Irlanda quedó bloqueada aunque ninguna lista la nombraba. Cómo seguir una participación a través de varias empresas, sumar varios dueños y comprobar un nombre.',
    ],
    'strange-aircraft-on-flightradar24': [
      'Cuando una aeronave en el mapa es otra cosa',
      'Seis aeronaves, suspendidas entre 50 y 150 pies sobre el mar, frente a China. Un ejercicio de OSINT con datos reales: averigüe qué son y compare su página con la nuestra.',
    ],
    'how-to-find-out-who-owns-a-ship': [
      'Cómo saber de quién es un barco y quién prestó el dinero',
      'Un petrolero ha tenido cinco nombres y un solo número. Un ejercicio para seguir ese número hasta una empresa británica, y hasta quien tuvo el barco como garantía de una deuda.',
    ],
    'how-to-save-a-web-page-as-evidence': [
      'Cómo guardar una página web para que siga valiendo el año que viene',
      'Un tribunal de Estados Unidos rechazó una página web impresa porque nadie podía dar fe de ella. Un ejercicio de OSINT para guardar páginas, calcular su hash y encontrar lo que cambió.',
    ],
    'how-to-trace-a-bitcoin-payment': [
      'Cómo rastrear un pago en bitcoin',
      'Cuentas famosas de Twitter prometieron duplicarle sus bitcoins. Cuente lo que entró, siga lo que salió y descubra en qué punto deja de ayudarle un libro público.',
    ],
    'how-to-find-when-a-photo-was-taken': [
      'Cómo averiguar cuándo se tomó una foto',
      'En 2019, Donald Trump publicó una foto de una plataforma de lanzamiento quemada y no dijo cuándo se había tomado. Un ejercicio de OSINT con sombras, un mapa y un satélite.',
    ],
    'how-to-find-out-who-is-behind-a-website': [
      'Cómo averiguar quién está detrás de un sitio web',
      'El FBI vinculó 32 sitios web a una misma campaña. Un ejercicio para rehacer una parte con registros públicos y gratuitos, y para distinguir un vínculo real de una casualidad.',
    ],
    'how-to-read-email-headers': [
      'Cómo leer el encabezado de un correo',
      'En abril de 2025 llegó una estafa con una firma válida de Google. Un ejercicio de OSINT para leer el encabezado de un correo: quién escribió cada línea y dónde estuvo esperando el mensaje.',
    ],
    'how-to-see-what-a-company-exposes-online': [
      'Cómo ver lo que una empresa deja a la vista en internet',
      'Registros de certificados, registros TXT, ofertas de empleo y las propiedades de un PDF. Un ejercicio de OSINT para enumerar lo que muestra una organización, sin tocar sus sistemas.',
    ],
    'how-to-check-if-an-image-is-ai-generated': [
      'Cómo comprobar si una imagen la hizo una IA',
      'Cuatro imágenes: unas son fotografías y otras las hizo un programa. Un ejercicio de OSINT para comprobar el lugar y el día antes de preguntarle a un detector.',
    ],
  },
};

export default es;
