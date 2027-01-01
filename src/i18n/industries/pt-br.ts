/** The words of the pages under /gotha/industries/ in Brazilian Portuguese. English (en.ts) sets the shape. */
import type { IndustryWords } from './en';

const pt: IndustryWords = {
  shared: {
    lists: 'as listas das Nações Unidas, dos Estados Unidos, da União Europeia, do Reino Unido e do Canadá, e as listas de controle de exportação dos EUA',
    access: 'O Gotha abre no navegador, e cada pessoa tem a sua própria cópia. No Mac, ele também funciona como aplicativo, com as fichas em arquivos no próprio computador. O acesso é mediante solicitação, e a <a href="/gotha/demo/">demo</a> está aberta a todos.',
    who: 'As listas de sanções e sete dos oito registros de aeronaves são baixados inteiros e pesquisados na sua própria cópia, então quem os publica não fica sabendo o que você procura. Os registros consultados ao vivo e os serviços de busca recebem o nome que você pesquisa. Os textos são lidos pelo modelo de linguagem que você mesmo conecta.',
  },
  ui: {
    reads: 'O que o Gotha lê para você',
    faq: 'Perguntas que nos fazem',
    method: 'Teste o método por conta própria',
    note: 'As lições estão em inglês.',
    others: 'Outras mesas, os mesmos registros',
    credit: 'Foto do petroleiro: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, recortada. Plataforma de lançamento: National Geospatial-Intelligence Agency, EUA. As imagens vistas do espaço contêm dados Copernicus Sentinel modificados de 2018, 2021 e 2024.',
  },
  hub: {
    title: 'OSINT por setor: governo, polícia, bancos · Gotha',
    description: 'Como seis setores usam OSINT com o Gotha: governo, defesa e segurança nacional, polícia, inteligência de ameaças cibernéticas, bancos e seguros.',
    h1: 'Seis mesas, uma pergunta',
    lead: 'Quem está por trás do nome? Um ministério pergunta antes de pagar. Um banco, antes de emprestar. Um investigador, depois que tudo deu errado. O Gotha responde a todos a partir dos registros públicos, com provas.',
    demo: 'Entrar na demo',
    creed: [
      'O registro é o mesmo. O motivo para abri-lo, não',
      'Uma empresa com um só administrador é um licitante para uma mesa, um tomador de crédito para outra e uma pista para a terceira. As três abrem o mesmo registro. O que muda é a pergunta seguinte, e a pressa de quem espera a resposta.',
      'Por isso, cada página daqui começa com um caso real e depois mostra que verificações respondem a ele, que fontes elas leem e o que você pode entregar no fim.',
    ],
    matrix: {
      title: 'Que registros cada mesa abre primeiro',
      head: 'Registros',
      first: 'abre primeiro',
      also: 'também lê',
      rows: [
        'Registros de empresas e donos',
        'Sanções e controle de exportação',
        'Contratos, subsídios, lobby',
        'Tribunais, órgãos reguladores, imprensa',
        'Aeronaves, embarcações e imóveis',
        'Domínios, e-mail, vazamentos',
        'Contas e postagens',
        'Fotos e lugares',
      ],
    },
    steps: {
      title: 'Um só jeito de trabalhar em todas as mesas',
      items: [
        ['Perguntar', 'Um nome, um CNPJ, um domínio, uma foto, um e-mail. Tudo entra no mesmo campo, e ele diz o que vai acontecer em seguida.'],
        ['Verificar', 'Dez verificações correm lado a lado: registros, sanções, tribunais, imprensa, vazamentos offshore. Os homônimos são separados.'],
        ['Conectar', 'Donos, conselhos, endereços, dinheiro e família formam uma só rede, mesmo onde ninguém pôs o vínculo no papel.'],
        ['Entregar', 'Um relatório com fatos numerados, ou um pacote com todas as páginas por trás deles. Ele abre sem o Gotha.'],
      ],
    },
    asks: {
      title: 'O que uma organização pergunta antes de começar',
      items: [
        ['Uma cópia só sua', 'Cada pessoa que entra tem banco de dados, arquivos e chaves próprios, protegidos por uma senha e, se ela quiser, por um código do celular.'],
        ['No navegador ou no Mac', 'No navegador, não há nada para instalar. No Mac, as fichas são arquivos no seu próprio computador, e um único arquivo as leva de um para o outro.'],
        ['As listas ficam em casa', 'As listas oficiais de sanções são baixadas inteiras e comparadas na sua cópia. Quem as publica não fica sabendo quem você pesquisa.'],
        ['O seu modelo de linguagem', 'Você conecta o modelo que preferir e decide o que ele lê. Os registros, as listas de sanções e as verificações periódicas são gratuitos.'],
        ['A prova vem junto', 'Cada fato tem uma fonte, uma cópia datada e as palavras em que se apoia. Toda busca fica anotada, inclusive a que não achou nada.'],
        ['Pronto para outras ferramentas', 'Relatórios em PDF, provas em arquivo ZIP, fichas em planilha, redes para Gephi, yEd e Cytoscape.'],
      ],
    },
    ask: 'Qual é a sua mesa?',
  },
  pages: {
    government: {
      title: 'OSINT para governo e licitações públicas · Gotha',
      description: 'Verifique licitantes, donos e conflitos de interesse antes de o dinheiro público sair. O Gotha lê registros, contratos, lobby e sanções, com provas.',
      h1: 'Dinheiro público deixa rastro',
      lead: 'Quem dá o lance, quem é o dono de quem dá o lance e quem se senta dos dois lados da mesa. O Gotha é um software de OSINT que lê registros de empresas, registros de contratos e a imprensa, e desenha os vínculos entre um orçamento e as pessoas por trás dele.',
      demo: 'Ver vínculos ocultos na demo',
      scene: {
        title: 'Uma compra no cartão, 1.108 colchões',
        text: [
          'Em janeiro de 2025, uma prefeitura do Pará pagou R$\u00a01,6 milhão no cartão a uma distribuidora de alimentos. Vista sozinha, a linha no Portal da Transparência parece um escândalo.',
          'O contrato está em outro lugar, no PNCP. Era para comida, material de higiene e limpeza, colchões e roupa de cama, para famílias atingidas pelas chuvas. Cada base sabe uma parte, e só as duas juntas contam a história.',
        ],
        go: 'Seguir o pagamento passo a passo',
        photos: [
          {
            label: 'São Miguel do Guamá, Pará, 18 de julho de 2024',
            bar: '2 km',
            alt: 'Uma imagem de satélite de uma cidade de telhados vermelhos, à beira de um rio marrom que serpenteia pela floresta verde-escura',
          },
        ],
        papers: [
          {
            label: 'O contrato: cestas básicas e kits de limpeza, higiene pessoal e dormitório, para famílias afetadas por chuvas intensas',
            alt: 'A cláusula primeira de um contrato, com o objeto: aquisição de cestas básicas, kit limpeza, kit higiene pessoal e kit dormitório para as famílias afetadas pelas chuvas intensas no município.',
          },
          {
            label: 'A segunda página: 1.108 colchões a R$\u00a0415',
            alt: 'Cinco linhas de uma lista em letra de máquina de escrever, com colchões, cobertores, fronhas, lençóis e travesseiros, as quantidades e os preços',
          },
        ],
        line: [
          ['29 de novembro de 2024', 'A licitação estima a compra em R$\u00a02.484.967'],
          ['3 de janeiro de 2025', 'O contrato diz R$\u00a01.896.054'],
          ['17 de janeiro de 2025', 'O cartão paga R$\u00a01.593.082'],
          ['R$\u00a0302.972', 'A diferença entre os dois últimos, e a próxima pergunta'],
        ],
        credit: 'Contém dados Copernicus Sentinel modificados de 2024. Documentos: Portal da Transparência e PNCP, o Portal Nacional de Contratações Públicas.',
      },
      creed: [
        'No papel, a licitação de cartas marcadas é perfeita',
        'Três propostas, três papéis timbrados, três assinaturas. Tudo na pasta está em ordem, porque a pasta foi montada para ser vista. O que a denuncia está em outro lugar: em um registro comercial a dois países dali, em uma lista antiga de administradores, em um anúncio de casamento.',
        'O Gotha traz esses lugares para a mesma mesa enquanto ainda dá para barrar o contrato. De cada vínculo, ele mostra onde está escrito, e assim a pergunta ao licitante pode ser feita em voz alta.',
      ],
      uses: {
        title: 'Da primeira proposta à última auditoria',
        items: [
          ['Licitantes, antes da adjudicação', 'Donos, conselhos, processos, sanções e imprensa de cada licitante, em um relatório só dele.'],
          ['Propostas que se conhecem', 'O mesmo administrador, endereço, telefone ou conta em duas propostas que não deveriam ter nada em comum.'],
          ['Conflitos de interesse', 'Conselhos, participações, presentes e laços de família de quem decide, com a fonte de cada um.'],
          ['Subsídios e contratos', 'O que o beneficiário já ganhou: contratos e subsídios federais dos EUA desde 2007, licitações na UE, contratos no Reino Unido.'],
          ['Declarações de bens', 'Aeronaves, embarcações e imóveis de uma pessoa, e das empresas que os têm no lugar dela.'],
          ['O dossiê para o auditor', 'Cada fato com a citação, a página salva e o dia, em um só pacote que abre sem o Gotha.'],
        ],
      },
      detail: {
        title: '89.054 empresas atrás de uma só porta',
        text: [
          'Dois licitantes com este endereço podem não ter nada em comum além da caixa de correio. Já dois licitantes que dividem um celeiro em Devon, no interior da Inglaterra, têm o que explicar.',
          'O Gotha compara os administradores, endereços, contas e certificados de todos os que participam de uma licitação, e uma coincidência rara pesa mais do que uma comum. O que fica no topo merece uma pergunta ao licitante.',
        ],
        go: 'Como os vínculos ocultos são encontrados',
        exhibits: [
          { label: 'Shelton Street, Londres', alt: 'O térreo roxo-escuro de um prédio de tijolos em uma rua estreita, com uma porta preta' },
          {
            label: 'Empresas ativas nos números 71 a 75 da Shelton Street, 31 de dezembro de 2026',
            alt: 'Uma busca no registro britânico: 89.054 resultados. Só 10.000 podem ser exibidos.',
          },
          {
            label: 'GOV.UK, 24 de setembro de 2026',
            alt: 'Um comunicado à imprensa, em inglês: sete empresas ligadas entre si são fechadas após investigação do Insolvency Service com a Companies House. Elas pareciam não ter relação até que uma investigação conjunta revelou suspeitas semelhantes sobre a conduta delas.',
          },
        ],
        credit: 'Foto: Maggie Jones, domínio público, recortada. O prédio das empresas fica na outra ponta da rua. Registro: Companies House. Comunicado: <a href="https://www.gov.uk/government/news/seven-linked-companies-shut-down-after-insolvency-service-investigation-with-companies-house">GOV.UK</a>, Open Government Licence v3.0.',
      },
      shot: {
        title: 'Depois, confronte a declaração de bens com o mapa',
        text: [
          'No nosso exemplo, um vice-ministro declara um apartamento de 84 metros quadrados. No registro de imóveis da França há uma mansão à beira-mar, comprada por uma empresa por €\u00a018,4 milhões.',
          'Por trás da empresa há uma holding nas Ilhas Virgens Britânicas e, por trás da holding, a filha dele, estudante. Cada passo tem a sua fonte, e o terreno está marcado em uma foto aérea de verdade.',
        ],
        alt: 'A página Property no Gotha: uma mansão à beira-mar em uma foto aérea, com o contorno do terreno, e ao lado a cadeia de donos, de uma empresa e uma holding até a filha de um vice-ministro',
        go: 'Ver a história inteira, achado por achado',
      },
      questions: {
        title: 'Perguntas para a véspera da assinatura',
        items: [
          'Quais dois licitantes têm o mesmo endereço?',
          'Quem estava no conselho antes de a empresa mudar de nome?',
          'Quem comprou o terreno antes do anúncio da estrada?',
          'Quem ganhou da última vez, e quem perdeu para ele?',
        ],
      },
      desks: {
        title: 'Quem abre o Gotha',
        items: [
          ['Licitações', 'Confere cada licitante enquanto o certame ainda está aberto.'],
          ['Auditoria', 'Vai de uma linha do orçamento até o último dono.'],
          ['Integridade', 'Confronta uma declaração de bens com registros de empresas, imóveis e aeronaves.'],
          ['Subsídios', 'Examina o beneficiário antes do primeiro repasse e fica sabendo quando algo muda.'],
        ],
      },
      sources: [
        ['Contratos', 'USAspending, TED na União Europeia, Contracts Finder no Reino Unido, SECOP II na Colômbia.'],
        ['Empresas', 'Registros de 20 países e territórios e o índice LEI mundial. <a href="/gotha/sources/">Todos, país por país</a>.'],
        ['Influência', 'Declarações de lobby e doações de campanha nos EUA, presentes a membros da Câmara dos Comuns britânica e a base LittleSis.'],
        ['Bens', 'Oito registros de aeronaves, embarcações do Canadá, escrituras de Nova York, cadastros imobiliários fiscais de estados americanos, terrenos de empresas na França.'],
        ['Alertas', 'Listas de sanções, tribunais e órgãos reguladores dos EUA, vazamentos offshore e a imprensa no idioma do país.'],
      ],
      faq: [
        ['Como o Gotha encontra vínculos entre licitantes?', 'Crie uma ficha de empresa para cada licitante e deixe o Gotha ler os registros, os sites e a imprensa. Depois ele compara administradores, endereços, telefones, contas e certificados e lista em <a href="/gotha/docs/hidden-links/">Hidden links</a> (vínculos ocultos) cada par que tem algo em comum, com um peso e uma fonte. Uma coincidência rara pesa mais do que uma comum.'],
        ['Que países ele cobre?', 'Registros de empresas de 20 países e territórios, do Reino Unido, da França e da Noruega ao Brasil, a Singapura e a Taiwan, e o índice LEI para o mundo todo. A imprensa é pesquisada no idioma do país. A página <a href="/gotha/sources/">Registros</a> diz o que cada um publica.'],
        ['Dá para verificar agentes públicos?', 'Sim. Ele reúne cargos, empresas, participações, presentes e imóveis, e segue a <a href="/gotha/docs/influence/">influência</a> em torno de uma pessoa. Com uma chave da OpenSanctions, também diz quem é considerado pessoa exposta politicamente.'],
        ['O resultado se sustenta em uma auditoria?', 'Cada fato traz a fonte, uma cópia datada da página e as palavras em que se apoia. A lista de buscas mostra também onde nada foi encontrado. Um auditor consegue refazer o caminho sem perguntar a quem fez o trabalho.'],
        ['O que é preciso para começar?', 'O nome de uma empresa ou o número dela, como o CNPJ. {access}'],
      ],
      ask: 'Que licitação você abriria primeiro?',
    },
    defence: {
      title: 'OSINT para defesa e segurança nacional · Gotha',
      description: 'OSINT para defesa e segurança nacional: donos de fornecedores, controle de exportação, sanções, aeronaves, influência estrangeira, com cada passo registrado.',
      h1: 'O quarto nome por trás do fornecedor',
      lead: 'A peça vem de um país amigo. O dinheiro por trás dela pode vir de outro. O Gotha segue fornecedores, donos e aeronaves através das fronteiras e confronta cada nome do caminho com as listas de sanções e de controle de exportação.',
      demo: 'Abrir uma rede na demo',
      scene: {
        title: 'Um chip britânico, um dono em Xangai',
        text: [
          'A Nexperia faz chips pequenos e baratos, para cafeteiras e para carros. Quando eles pararam de chegar, no segundo semestre de 2025, a Honda parou uma fábrica no México.',
          'Alguns deles nascem perto de Manchester. Quem controla a empresa de lá? Ninguém, diz o registro britânico. Um tribunal de Amsterdã e um relatório anual em chinês têm uma resposta mais comprida.',
        ],
        go: 'Seguir o dono passo a passo',
        photos: [
          {
            label: 'O chip, em uma cafeteira',
            alt: 'Uma placa de circuito verde com botões e pequenos chips pretos. Letras brancas dizem espresso, liga e desliga, aroma, vapor e água.',
          },
          { label: 'Nijmegen', alt: 'Uma torre de escritórios escura, com uma leve curva no meio, sob um céu azul' },
          { label: 'Hong Kong', alt: 'Uma torre de escritórios altíssima, com a ponta dourada, acima de uma cidade portuária coberta de névoa' },
        ],
        papers: [
          {
            label: 'A Companies House sobre a Nexperia UK, 31 de dezembro de 2026',
            alt: 'Um trecho do registro britânico, em inglês: a empresa sabe, ou tem motivos razoáveis para crer, que não há nenhuma pessoa física ou jurídica sujeita a registro como sua controladora.',
          },
          {
            label: 'Tribunal de Apelação de Amsterdã, outubro de 2025: a Yuching é a única acionista da Nexperia Holding, e a Wingtech detém a Yuching',
            alt: 'Um parágrafo de uma decisão em holandês. Estão marcadas as palavras que dizem que a Yuching é a única acionista da Nexperia Holding e que todas as ações da Yuching pertencem indiretamente à Wingtech.',
          },
        ],
        line: [
          ['Hazel Grove', 'Nexperia UK Ltd. O registro dela não cita nenhum dono'],
          ['Nijmegen', 'Nexperia B.V. e, acima dela, a Nexperia Holding'],
          ['Hong Kong', 'Yuching Holding Ltd. Em outubro de 2025, um tribunal pôs os votos dela nas mãos de um administrador'],
          ['Xangai', 'Wingtech Technology, <a href="https://www.nexperia.com/about/news-events/press-releases/Nexperia-s-response-on-announcement-of-US-Government-regarding-Wingtech">incluída na Entity List dos EUA</a> em dezembro de 2024'],
        ],
        credit: 'Fotos, todas recortadas, as nossas versões sob as mesmas licenças: Raimond Spekking, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; Michielverbeek, CC BY-SA 4.0; Baycrest, <a href="https://creativecommons.org/licenses/by-sa/2.5/">CC BY-SA 2.5</a>. Marcações nossas.',
      },
      creed: [
        'Ninguém despacha com o nome que está na lista',
        'Uma empresa listada sabe que o nome dela está queimado. Então o pedido vem de uma trading recém-aberta, o pagamento vem de um terceiro país, e quem assina é um administrador de quem ninguém ouviu falar. Cada um deles passa.',
        'Algumas coisas são mais difíceis de trocar: o dono, o número de série de uma aeronave, o certificado de um site, as poucas pessoas que vão de conselho em conselho. É aí que o Gotha procura.',
      ],
      uses: {
        title: 'Da peça de reposição à pista de pouso',
        items: [
          ['Cadeias de suprimentos', 'Quem é o dono do fornecedor, quem é o dono do dono, e se algum deles está em uma lista. Um depois do outro, através das fronteiras.'],
          ['Controle de exportação', 'Usuários finais e intermediários confrontados com as listas de controle de exportação dos EUA e as listas de sanções de cinco autoridades, de novo a cada dia.'],
          ['Influência estrangeira', 'Lobby, doações, presentes, cadeiras em conselhos: quem paga, quem fala e o que liga um ao outro.'],
          ['Aeronaves', 'Oito registros lado a lado. Um prefixo novo não esconde um avião velho.'],
          ['Onde uma imagem foi feita', 'Uma sombra, a altura do sol e um mapa de satélite transformam uma foto em um ponto no terreno.'],
          ['O seu lado da cerca', 'O que os sites e o e-mail de uma empresa contratada mostram a qualquer um que olhe.'],
        ],
      },
      detail: {
        title: 'Uma plataforma de lançamento queimada, e nenhuma data',
        text: [
          'Em agosto de 2019, um presidente americano postou esta imagem de uma plataforma de lançamento no Irã. Ele não disse quando ela foi feita. A sombra de um mastro diz: entre 09:35 e 10:00, hora universal. Naqueles dias, um único satélite passou pelo lugar certo uma única vez, em 29 de agosto, às 09:44.',
          'No Gotha, uma sombra leva três cliques: o topo, o pé e o fim. Informe o lugar e o dia, e ele diz em que horas o sol esteve nessa altura. Se não esteve em nenhuma, o dia ou o lugar está errado.',
        ],
        go: 'A hora e o lugar a partir de uma sombra',
        exhibits: [
          {
            alt: 'Uma plataforma de lançamento redonda em um deserto, vista de cima. Parte dela está preta, queimada, etiquetas apontam para veículos danificados e uma torre danificada, e mastros finos projetam sombras.',
          },
        ],
        credit: 'National Geospatial-Intelligence Agency, EUA, domínio público. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Como a hora foi encontrada</a>.',
      },
      shot: {
        title: 'As mesmas empresas, em um mapa',
        text: [
          'As empresas de uma investigação, cada uma no seu lugar, sobre imagens de satélite. Várias delas na mesma cidadezinha dizem algo que nenhuma tabela teria dito.',
          'Clique em um nome para abrir a ficha. As pessoas têm um mapa só delas.',
        ],
        alt: 'A página Map no Gotha: oito empresas de uma investigação nos seus lugares nas Américas do Norte e do Sul e na Europa, sobre imagens de satélite, com uma lista ao lado do mapa',
        go: 'Abrir o mapa na demo',
      },
      questions: {
        title: 'Perguntas que não cabem em um buscador',
        items: [
          'Quem é o dono da única fábrica que faz esta peça?',
          'Que conselho estes dois fornecedores têm em comum?',
          'Sob que bandeira esta aeronave voava antes?',
          'Quem pagou o instituto que escreveu o relatório?',
        ],
      },
      desks: {
        title: 'Quem abre o Gotha',
        items: [
          ['Segurança da cadeia de suprimentos', 'Conhece os donos de um fornecedor antes do contrato e fica sabendo quando eles mudam.'],
          ['Controle de exportação', 'Verifica o usuário final e a empresa que está no meio do caminho.'],
          ['Influência estrangeira', 'Segue o dinheiro e as cadeiras, de uma fundação até os doadores dela.'],
          ['Analistas de OSINT', 'Partem de um nome, de uma imagem ou de um prefixo e chegam a um dossiê que outros podem conferir.'],
        ],
      },
      sources: [
        ['Listas', 'Sanções da ONU, dos EUA, da UE, do Reino Unido e do Canadá, e a Consolidated Screening List dos EUA para o controle de exportação.'],
        ['Empresas', 'Registros de 20 países e territórios e o índice LEI, com controladoras e subsidiárias. <a href="/gotha/sources/">País por país</a>.'],
        ['Aeronaves e navios', 'Oito registros de aeronaves, as embarcações do Canadá e os navios das listas de sanções americana e britânica.'],
        ['Influência', 'Declarações de lobby dos EUA, doações de campanha, o registro de interesses da Câmara dos Comuns britânica, a base LittleSis.'],
        ['Terreno', 'Mapas de satélite do mundo todo, o sol em cada lugar e a cada minuto, e as palavras em uma imagem.'],
      ],
      faq: [
        ['Quem fica sabendo que nomes pesquisamos?', '{who}'],
        ['Que listas são verificadas, e com que frequência?', 'Seis: {lists}. Essas últimas reúnem listas dos Departamentos de Comércio e de Estado, como a Entity List. O Gotha compara todas as fichas com as seis uma vez por dia.'],
        ['Até onde o Gotha segue os donos?', 'Os donos por trás de uma empresa são procurados um depois do outro, em até três passos, sempre que um registro os publica. O índice LEI acrescenta controladoras e subsidiárias do mundo todo. Dali você segue a partir de qualquer nome com um clique, como na lição sobre <a href="/gotha/courses/how-to-follow-a-company-owner-abroad/">seguir um dono no exterior</a>.'],
        ['Dá para usar os resultados em outras ferramentas?', 'Sim. Fichas e vínculos saem em planilha, em tabelas simples ou como grafo para Gephi, yEd e Cytoscape. Veja <a href="/gotha/docs/export-people-and-networks/">Export</a> (exportar).'],
        ['Onde ele funciona?', '{access}'],
      ],
      ask: 'Que fornecedor você só conhece de nome?',
    },
    police: {
      title: 'Software de OSINT para investigação policial · Gotha',
      description: 'OSINT para a polícia: pessoas, empresas, contas, fotos e carteiras de cripto em uma só linha do tempo, com páginas salvas, códigos hash e registro das buscas.',
      h1: 'O caso está nas datas',
      lead: 'Um site registrado à noite. Uma empresa com um só administrador. Um navio que troca de nome. Cada um está em um registro diferente. O Gotha põe todos na mesma linha do tempo e guarda a prova de cada ponto.',
      demo: 'Ver uma investigação na demo',
      scene: {
        title: 'Cinco nomes, um número',
        text: [
          'Em janeiro de 2026, a Marinha francesa parou um petroleiro entre a Espanha e o Marrocos. A portaria que mantém todo mundo a 500 metros dele em nenhum momento diz como o navio se chama. Diz o número.',
          'Nomes, bandeiras e donos mudam. O número vai do estaleiro ao desmanche, e cada mudança tem uma data que alguém anotou.',
        ],
        go: 'Seguir o navio passo a passo',
        photos: [
          {
            label: 'Roterdã, 8 de fevereiro de 2018',
            alt: 'Um grande petroleiro azul e branco visto de trás, atracado a um píer, com o nome HS Tosca na popa. Uma pequena barcaça está ao lado dele, e há guindastes na outra margem.',
          },
        ],
        papers: [
          {
            label: 'Portaria da prefeitura marítima francesa do Mediterrâneo, 23 de janeiro de 2026',
            alt: 'O artigo 1º de uma portaria em francês. Navegar, ancorar, mergulhar e nadar ficam proibidos em um raio de 500 metros do navio identificado como IMO 9288851. O número está marcado.',
          },
          {
            label: 'O mesmo número na popa, oito anos antes',
            alt: 'A popa azul de um petroleiro com três linhas em letras brancas: HS Tosca, Valletta, IMO 9288851',
          },
        ],
        line: [
          ['Outubro de 2004', 'HS Tosca, mais tarde sob a bandeira de Malta'],
          ['Dezembro de 2018', 'Carlton, Ilhas Marshall'],
          ['Julho de 2022', 'Carl. Libéria, Gabão, Barbados'],
          ['Abril de 2025', 'Grinch. Comores, uma bandeira em dúvida'],
          ['Maio de 2026', 'Transformer, Rússia'],
        ],
        credit: 'Foto: kees torn, <a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a>, recortada, a nossa versão sob a mesma licença. Nomes e bandeiras: VesselFinder. Marcações nossas.',
      },
      creed: [
        'As pessoas esquecem. Os registros guardam a data',
        'Uma testemunha lembra que foi no começo do ano. O registro do domínio lembra que foi em dois de março. Um suspeito nunca ouviu falar da empresa. Na junta comercial, ele aparece como administrador dela por onze semanas.',
        'Boa parte de um caso está hoje à vista de todos, espalhada por centenas de sites que não sabem nada uns dos outros. O Gotha reúne tudo, põe as datas e a ordem, e fatos que ninguém tinha ligado aparecem lado a lado.',
      ],
      uses: {
        title: 'De um nome aos autos do processo',
        items: [
          ['Contas', 'Um nome de usuário em mais de 80 sites, e dois perfis lado a lado: um dono ou dois?'],
          ['Fraude e empresas de fachada', 'Empresas que têm em comum um administrador, um endereço, um telefone ou um certificado, embora ninguém tenha escrito isso.'],
          ['Carteiras de cripto', 'Um endereço de Bitcoin, Ethereum ou TRON: quanto tem, quando foi usado e se a OFAC cita o dono.'],
          ['Fotos', 'O dia, a câmera e as palavras na imagem, e o lugar em que a sombra se encaixa.'],
          ['E-mails suspeitos', 'Quem de fato assinou um e-mail, por onde ele veio e o que nele não bate.'],
          ['Bens', 'Aeronaves, embarcações e imóveis de uma pessoa, e das empresas que os têm no lugar dela.'],
        ],
      },
      detail: {
        title: 'O tribunal perguntou de onde veio a cópia',
        text: [
          'Uma disputa de US$\u00a0142.000 dependia dos termos de uma casa de leilões, e a página tinha sumido do site dela. Duas cópias chegaram aos juízes. Eles recusaram as duas, porque ninguém podia dizer em primeira mão de onde elas vinham.',
          'Aperte um botão no navegador, e o Gotha guarda a página que está aberta: a imagem, as palavras, o endereço, a hora e um código hash SHA-256. A frase que você marcou vem junto, como citação.',
          'No fim, o caso inteiro sai em um só pacote, que abre em qualquer computador. Um promotor lê o fato, a página por trás dele e o caminho que levou até lá.',
        ],
        go: 'O que há no pacote',
        exhibits: [
          {
            label: 'Tribunal de Apelações dos EUA para o Quinto Circuito, 20 de janeiro de 2022',
            alt: 'Um parágrafo de uma decisão, em inglês. Duas passagens estão marcadas: não houve testemunho que autenticasse a página arquivada, e um arquivo privado da internet não chega a ser uma fonte cuja exatidão não possa ser razoavelmente questionada.',
          },
        ],
        credit: 'Domínio público, marcações nossas. <a href="/gotha/courses/how-to-save-a-web-page-as-evidence/">O caso, e como salvar uma página</a>.',
      },
      shot: {
        title: 'Vão perguntar onde você não procurou',
        text: [
          'Cada busca fica anotada com o lugar, a hora e o motivo. As vazias também: 24 lugares onde não havia nada são parte da resposta.',
          'Telefonemas e visitas a um acervo entram na mesma lista, e o trabalho de meses pode ser lido de uma vez só.',
        ],
        alt: 'A lista What was searched (o que foi pesquisado) na ficha de Elena Márquez no Gotha: 32 buscas, 8 delas com resultado e 24 sem, e um botão para baixar a lista como tabela',
        go: 'Como as buscas são anotadas',
      },
      questions: {
        title: 'Perguntas da primeira hora de um caso',
        items: [
          'Como esta conta se chamava há um ano?',
          'Que empresa surgiu na semana em que o dinheiro saiu?',
          'Onde ele estava quando tirou esta foto?',
          'Quem é administrador das duas empresas?',
        ],
      },
      desks: {
        title: 'Quem abre o Gotha',
        items: [
          ['Crimes econômicos', 'Vê que empresas, endereços e pessoas fazem parte do mesmo esquema.'],
          ['Crimes cibernéticos', 'Parte de um domínio, de uma carteira ou de um nome de usuário e chega a um nome.'],
          ['Recuperação de ativos', 'Encontra o que está em nome de uma empresa ou de um parente.'],
          ['Ministério Público', 'Recebe os fatos com as páginas, em uma ordem que pode ser lida em voz alta.'],
        ],
      },
      sources: [
        ['Contas', 'Perfis públicos em mais de 80 sites, versões anteriores de um perfil, postagens e as imagens delas.'],
        ['Empresas', 'Registros de 20 países e territórios, vazamentos offshore, decisões de tribunais dos EUA. <a href="/gotha/sources/">País por país</a>.'],
        ['Web', 'A idade de um domínio, os certificados e os outros sites dele, endereços IP e saídas do Tor.'],
        ['Dinheiro', 'Bitcoin, Ethereum e TRON, contratos públicos, listas de sanções.'],
        ['Bens', 'Oito registros de aeronaves, embarcações do Canadá, escrituras e cadastros imobiliários fiscais nos Estados Unidos, terrenos de empresas na França.'],
      ],
      faq: [
        ['Como se guarda uma prova de fonte aberta?', 'Como uma cópia da página com a imagem, o texto, o endereço, a hora e um código hash SHA-256. O hash muda se uma única letra mudar, então qualquer pessoa pode testar mais tarde se a cópia é a mesma. <a href="/gotha/docs/hand-over-the-evidence/">O pacote</a> explica como fazer isso no Mac, no Windows e no Linux.'],
        ['O Gotha salva páginas que exigem uma conta?', 'Você abre a página no seu próprio navegador, e <a href="/gotha/docs/save-a-page-as-evidence/">um botão</a> a entrega ao Gotha. Isso funciona no X, no LinkedIn, no Instagram e no Facebook como em qualquer outro site.'],
        ['Como os homônimos são separados?', 'Cada página é confrontada com o que já se sabe: o empregador, o lugar, a idade, a área de trabalho. Os estranhos são deixados de lado, e uma página duvidosa vira uma pergunta para você, com o que pesa a favor e o que pesa contra.'],
        ['Quem fica sabendo que nomes pesquisamos?', '{who}'],
        ['Como dividir um caso com colegas?', 'Com um pacote de provas, um relatório ou uma <a href="/gotha/docs/export-people-and-networks/">exportação</a> para planilha ou grafo. Dados pessoais só entram se você os marcar. {access}'],
      ],
      ask: 'Com que nome começa o seu caso?',
    },
    cyber: {
      title: 'OSINT para inteligência de ameaças cibernéticas · Gotha',
      description: 'OSINT para inteligência de ameaças: domínios parecidos, phishing, certificados, vazamentos, e as contas e empresas por trás deles. Só com dados abertos.',
      h1: 'A uma letra do seu nome',
      lead: 'Antes do boleto falso vem o domínio falso. O Gotha encontra os nomes parecidos com o seu, mostra quais deles podem receber e-mails e segue o certificado, a conta e a empresa por trás deles.',
      demo: 'Ver a verificação de um domínio na demo',
      scene: {
        title: '32 nomes, uma campanha',
        text: [
          'Em setembro de 2024, o FBI assumiu o controle de 32 domínios. Alguns só se distinguiam de um jornal de verdade pela terminação, como tagesspiegel[.]co e lemonde[.]ltd.',
          'Os agentes tinham cadastros de clientes e pagamentos. Os livros públicos da internet tinham anotado alguns dos mesmos vínculos, de graça para quem quiser ler e com precisão de segundos.',
        ],
        go: 'Encontrar os vínculos passo a passo',
        photos: [],
        papers: [
          {
            label: 'A declaração juramentada (affidavit), 4 de setembro de 2024',
            alt: 'O alto de um documento judicial, em inglês: Estados Unidos da América contra Certos Domínios, apresentado sob sigilo, declaração juramentada em apoio a um mandado de apreensão. O primeiro parágrafo fala da apreensão de 32 domínios da internet usados em campanhas de influência conhecidas como Doppelganger.',
          },
          {
            label: 'Os certificados de lemonde[.]ltd no log público',
            alt: 'Uma lista de certificados de lemonde.ltd com as datas de início marcadas: abril e junho de 2023, depois nada até 4 de setembro de 2024, quando o nome já estava com o FBI.',
          },
        ],
        line: [
          ['1 segundo', 'entre os registros de sueddeutsche[.]co e tagesspiegel[.]co'],
          ['3 segundos', 'entre grenzezank[.]com e lexomnium[.]com, comprados com um só pagamento'],
          ['20:10 a 20:13', 'os minutos em que foram renovados 18 certificados de três desses nomes'],
          ['4 de setembro de 2024', 'o dia em que os nove nomes da nossa lição ganharam um certificado novo. Era do FBI'],
        ],
        credit: 'Departamento de Justiça dos EUA, domínio público, recortado. Certificados: crt.sh, marcações nossas.',
      },
      creed: [
        'Um ataque se prepara em público',
        'Um domínio precisa ser registrado. Um certificado precisa ser emitido, e os logs públicos tomam nota dele. Um servidor de e-mail precisa ser indicado. Uma conta precisa de um passado.',
        'Nada disso é secreto, e quase ninguém fica de olho. O Gotha lê tudo de fora, como faz o outro lado, e depois dá o passo que um feed não dá: do rastro técnico até as pessoas e as empresas.',
      ],
      uses: {
        title: 'De um indicador a um nome',
        items: [
          ['Domínios parecidos', 'Nomes registrados que diferem do seu em uma ou duas letras, e quais deles recebem e-mails.'],
          ['E-mails de phishing', 'A assinatura, o caminho pelos servidores, o link que leva a outro lugar. O e-mail é lido e não é guardado.'],
          ['Domínios, endereços IP, carteiras', 'A idade, a hospedagem, os certificados e os vizinhos de um domínio, saídas do Tor e carteiras que a OFAC listou.'],
          ['A pessoa por trás de uma conta', 'Um nome de usuário em mais de 80 sites, e o que uma conta dizia de si mesma anos atrás.'],
          ['Vazamentos e ransomware', 'Vazamentos publicados e as reivindicações de grupos de ransomware que citam uma empresa.'],
          ['Fornecedores', 'O lado aberto de um fornecedor: e-mail fácil de falsificar, portais esquecidos, nomes que alguém poderia tomar para si.'],
        ],
      },
      detail: {
        title: 'Um nome de usuário basta para começar',
        text: [
          'Quem registra um domínio falso tem uma conta em algum lugar, e contas têm um passado. Siga uma delas do nome de usuário até o dono, até o que ela dizia de si mesma há dez anos e até um e-mail que não vem de onde diz vir.',
        ],
        go: 'Um dono ou dois?',
        exhibits: [],
        credit: '',
      },
      shot: {
        title: 'O que um atacante vê de você',
        text: [
          'Um e-mail que qualquer um falsifica. Um portal de 2019 que ainda responde. Um sósia do seu domínio com caixa de entrada. O Gotha lê tudo isso em dados abertos e na página pública.',
          'Cada ponto diz o que pode acontecer, o que ajuda e onde conferir com os próprios olhos. Mande para quem pode fechar a brecha.',
        ],
        alt: 'A página de segurança da Solar Altiplano no Gotha: e-mails falsificados são apenas contados, sites que pertencem à empresa e três domínios parecidos com o dela, dois deles capazes de receber e-mails',
        go: 'Como ler a página Security',
      },
      questions: {
        title: 'Perguntas para antes da próxima campanha',
        items: [
          'Quais dos nossos sósias podem receber e-mails esta noite?',
          'O que mais aparece neste certificado?',
          'Como esta conta se chamava no ano passado?',
          'Por qual fornecedor alguém poderia se passar?',
        ],
      },
      desks: {
        title: 'Quem abre o Gotha',
        items: [
          ['Inteligência de ameaças', 'Transforma um domínio ou um nome de usuário em um retrato de quem está por trás.'],
          ['Resposta a incidentes', 'Lê o e-mail e o domínio enquanto o caso ainda está quente.'],
          ['Proteção de marca', 'Fica sabendo dos sósias antes dos clientes.'],
          ['Risco de terceiros', 'Olha para um fornecedor como um atacante olharia.'],
        ],
      },
      sources: [
        ['Domínios', 'Dados de registro, DNS, logs de certificados, hospedagem, versões anteriores de um site.'],
        ['E-mail', 'DMARC, SPF e DKIM, a assinatura de um e-mail e o caminho que ele fez.'],
        ['Incidentes', 'Vazamentos publicados no Have I Been Pwned, reivindicações de grupos de ransomware.'],
        ['Contas', 'Perfis públicos em mais de 80 sites, postagens, nomes anteriores.'],
        ['Dinheiro e empresas', 'Carteiras de cripto, listas de sanções, registros de empresas de 20 países e territórios. <a href="/gotha/sources/">País por país</a>.'],
      ],
      faq: [
        ['O Gotha faz varredura nos sistemas que examina?', 'Ele lê dados abertos: DNS, logs de certificados, dados de registro, páginas públicas e listas publicadas. Nenhuma porta é varrida e nada é testado, então dá para examinar também um fornecedor ou um concorrente. A lição sobre <a href="/gotha/courses/how-to-see-what-a-company-exposes-online/">o que uma empresa expõe na internet</a> mostra como fazer isso à mão.'],
        ['Como os domínios parecidos são encontrados?', 'O Gotha forma os nomes que se confundem facilmente com o seu, com uma letra dobrada, uma letra trocada ou um número no lugar dela, e pergunta quais deles estão registrados e quais recebem e-mails. Ele marca os que têm um certificado em comum e volta a procurá-los quando chega um <a href="/gotha/docs/check-an-email/">e-mail</a>.'],
        ['Ele monitora um domínio?', 'Sim. A verificação de uma empresa que tem ficha se repete a cada 30 dias, ou com a frequência que você escolher, e um novo sósia, vazamento ou reivindicação aparece em <a href="/gotha/docs/history-and-changes/">What\'s new</a> (novidades). Um bot do Telegram só seu pode avisar que algo foi encontrado.'],
        ['Como os achados chegam às nossas ferramentas?', 'Em planilha, em tabelas simples ou como grafo para Gephi, yEd e Cytoscape. Veja <a href="/gotha/docs/export-people-and-networks/">Export</a> (exportar).'],
        ['É uma alternativa ao Maltego?', 'Para muitas tarefas, sim: análise de vínculos, domínios, contas e empresas, com uma fonte para cada linha. O post <a href="/blog/maltego-alternatives/">Alternativas ao Maltego</a> separa as ferramentas por tarefa, a nossa entre elas. {access}'],
      ],
      ask: 'Como é o seu domínio visto de fora?',
    },
    banking: {
      title: 'OSINT para bancos: KYB, PLD e beneficiário final · Gotha',
      description: 'OSINT para bancos: veja quem está por trás de uma participação de 24%, confira clientes em seis listas oficiais todo dia e guarde a prova para a auditoria.',
      h1: 'Ninguém chega a 44,95% por acaso',
      lead: 'Onde a regra fala em 50, a participação para em 44,95. Onde a lei pergunta a partir de 25, ela para em 24. O Gotha olha por trás de cada acionista, mostra onde as linhas se encontram e confronta os nomes com as listas de sanções todos os dias.',
      demo: 'Ler um relatório na demo',
      scene: {
        title: 'Bloqueada, e em nenhuma lista',
        text: [
          'A maior refinaria de alumina da União Europeia fica às margens do Shannon, no oeste da Irlanda. Em 6 de abril de 2018, ela foi bloqueada pelas sanções americanas. Quem procurou o nome dela na lista não encontrou nada.',
          'Quem estava na lista era a controladora, dona da refinaria inteira. Uma busca por nome termina no nome. Uma cadeia de donos continua.',
        ],
        go: 'Fazer as contas passo a passo',
        photos: [
          {
            label: 'Aughinish, Irlanda, 28 de junho de 2018',
            alt: 'Uma imagem de satélite de um estuário na maré baixa. Uma refinaria com prédios brancos e cor de ferrugem ocupa uma ponta de terra, um longo píer sai dela, e ao sul há grandes bacias vermelhas entre campos verdes.',
          },
        ],
        papers: [
          {
            label: 'A regra: orientação do Tesouro dos EUA, 2014',
            alt: 'Um parágrafo de uma orientação impressa, em inglês. Toda entidade que pertença em 50% ou mais, somadas as participações diretas e indiretas, a uma ou mais pessoas bloqueadas é ela própria considerada bloqueada, conste ou não da lista.',
          },
          {
            label: 'O acordo: carta do Tesouro ao Congresso, 19 de dezembro de 2018',
            alt: 'Quatro linhas impressas, em inglês. A participação na En+ será reduzida de cerca de 70% para 44,95% e não poderá ser aumentada no futuro.',
          },
        ],
        line: [
          ['6 de abril de 2018', 'A Rusal entra na lista. A refinaria dela não entra, e fica bloqueada do mesmo jeito'],
          ['50%', 'A partir dessa participação, uma empresa conta como bloqueada, citada ou não'],
          ['44,95%', 'A participação que resta no topo da cadeia depois do acordo'],
          ['27 de janeiro de 2019', 'A Rusal sai da lista, e a refinaria está livre'],
        ],
        credit: 'Contém dados Copernicus Sentinel modificados de 2018, imagem recortada e clareada. Documentos: Tesouro dos EUA, domínio público, marcações nossas.',
      },
      creed: [
        'Quem preencheu o formulário foi o cliente',
        'O organograma societário vem do cliente. A lista de donos, a finalidade da conta e o nome do administrador também. Quem só pergunta ao cliente recebe a resposta do cliente.',
        'O Gotha pergunta a todos os outros: aos registros de outros países, aos tribunais, aos registros de contratos, aos papéis offshore, à imprensa no idioma do lugar. Aí você tem duas versões na mão, e é na diferença entre elas que começam as suas perguntas.',
      ],
      uses: {
        title: 'Do onboarding ao comitê de crédito',
        items: [
          ['KYB e onboarding', 'Quem é a empresa, quem a dirige e quem é o dono, pelo registro e não pelo folheto.'],
          ['Beneficiários finais', 'Os donos por trás dos donos, em até três passos, e a pessoa em quem vários deles se encontram.'],
          ['Sanções, todos os dias', 'Todos os clientes com ficha contra seis listas, uma vez por dia. Uma inclusão nova espera por você de manhã.'],
          ['Decisões de crédito', 'Processos por contas não pagas, balanços em atraso, multas e o humor da imprensa, antes de o comitê se reunir.'],
          ['Pessoas expostas politicamente', 'Cargos, família, empresas, presentes e imóveis dos clientes que pedem um olhar mais demorado.'],
          ['Fraude em faturas e transferências', 'O e-mail com os novos dados bancários: quem o assinou, e de quem é de fato o domínio.'],
        ],
      },
      detail: {
        title: 'Nome igual não basta',
        text: [
          'Um homem queria comprar um carro e ouviu que estava em uma lista de terroristas. Não estava. Alguém tinha comparado nome e sobrenome, e mais nada. No fim, o processo reunia 8.185 pessoas.',
          'O Gotha compara o ano de nascimento, o país, o número no registro e o endereço, e diz o que bate e o que não bate. Uma coincidência fraca vira uma pergunta para você.',
          'E faz isso todos os dias, com as seis listas. Uma revisão anual dorme os outros 364.',
        ],
        go: 'Como as mudanças são encontradas',
        exhibits: [
          {
            label: 'Suprema Corte dos EUA, TransUnion v. Ramirez, 25 de junho de 2021',
            alt: 'Um parágrafo de uma decisão, em inglês. Uma frase está marcada: a TransUnion não comparou nenhum dado além de nomes e sobrenomes. O texto continua dizendo que o produto gerou muitos falsos positivos.',
          },
        ],
        credit: 'Domínio público, marcações nossas. <a href="/gotha/courses/how-to-tell-two-people-with-the-same-name-apart/">Como distinguir duas pessoas com o mesmo nome</a>.',
      },
      shot: {
        title: 'Dois analistas chegariam ao mesmo nível de risco',
        text: [
          'Regras fixas definem o nível de risco, então os mesmos achados dão sempre o mesmo resultado. Cada achado tem um número, e o número leva à fonte.',
          'A análise é escrita a partir desses fatos numerados. Uma frase sem número não fica. O que não foi verificado também é dito, e as perguntas a fazer ao cliente estão prontas para a reunião.',
        ],
        alt: 'Parte de um relatório de due diligence no Gotha: dois fornecedores que entraram na Justiça por pagamentos atrasados, uma multa e uma análise cujas frases citam fatos numerados',
        go: 'Ler o relatório inteiro',
      },
      questions: {
        title: 'Perguntas para antes de abrir a conta',
        items: [
          'De quem são os 24% sobre os quais ninguém perguntou?',
          'Quais dos nossos clientes têm este mesmo administrador?',
          'O tomador já foi parar na Justiça por contas não pagas?',
          'O que aconteceu desde a última revisão?',
        ],
      },
      desks: {
        title: 'Quem abre o Gotha',
        items: [
          ['Onboarding', 'Conhece a estrutura antes que o cliente a explique.'],
          ['Compliance', 'Fica sabendo de uma nova inclusão nas listas em até um dia.'],
          ['Crédito', 'Lê o que o balanço do tomador deixa de fora.'],
          ['Auditoria interna', 'Refaz o caminho de uma decisão até a página em que ela se apoiou.'],
        ],
      },
      sources: [
        ['Donos', 'Registros de 20 países e territórios, o índice LEI, as pessoas com controle significativo no Reino Unido, os beneficiários finais na Estônia. <a href="/gotha/sources/">País por país</a>.'],
        ['Sanções', 'ONU, EUA, UE, Reino Unido e Canadá, o controle de exportação dos EUA e, com uma chave, a OpenSanctions.'],
        ['Litígios', 'Decisões de tribunais dos EUA, avisos e acordos de agências americanas, vazamentos offshore.'],
        ['Negócios', 'Contratos públicos, recalls, documentos entregues à SEC, balanços em atraso onde um registro os aponta.'],
        ['Imprensa', 'Notícias no idioma do país, e cada uma pesa conforme quem a publica.'],
      ],
      faq: [
        ['Que listas de sanções são verificadas, e com que frequência?', 'Seis: {lists}. Elas são baixadas inteiras e comparadas com todas as suas fichas uma vez por dia, na sua própria cópia. O que não estava lá na véspera aparece em <a href="/gotha/docs/history-and-changes/">What\'s new</a> (novidades).'],
        ['De onde vêm os beneficiários finais?', 'Dos registros que os publicam, como os do Reino Unido e da Estônia, das controladoras e subsidiárias do índice LEI e dos documentos que você <a href="/gotha/docs/read-a-document/">dá para o Gotha ler</a>. A tabela de <a href="/blog/beneficial-ownership-register-by-country/">registros de beneficiários finais por país</a> mostra onde a porta está aberta.'],
        ['Como se chega a um nível de risco?', 'Por regras fixas, a partir dos achados: uma sanção, uma empresa encerrada, um processo, uma multa, balanços em atraso. <a href="/gotha/docs/due-diligence-report/">O relatório</a> cita cada achado com a fonte, e assim o nível pode ser refeito e defendido.'],
        ['E quando um nome coincide por acaso?', 'O Gotha compara o ano de nascimento, o país, o número no registro e o endereço, e diz o que bate e o que não bate. Uma coincidência fraca vira uma pergunta para você, e não um alarme. A sua resposta fica guardada.'],
        ['O que podemos mostrar a um auditor?', 'O relatório em PDF, o <a href="/gotha/docs/hand-over-the-evidence/">pacote de provas</a> com as páginas salvas e a lista de tudo o que foi pesquisado, dia a dia. {access}'],
      ],
      ask: 'Que cliente você olharia de novo?',
    },
    insurance: {
      title: 'OSINT para seguradoras: sinistros e subscrição · Gotha',
      description: 'OSINT para seguradoras: ache sinistros com o mesmo administrador, escritório ou foto, date a imagem do dano e conheça a empresa antes de emitir a apólice.',
      h1: 'Todo sinistro tem testemunha',
      lead: 'Um satélite sobre o canal, o relógio de uma câmera, uma data em um registro. O Gotha põe o aviso de sinistro ao lado dos registros públicos e mostra onde os dois se separam.',
      demo: 'Ver vínculos ocultos na demo',
      scene: {
        title: 'Três versões da mesma manhã',
        text: [
          'Por seis dias, o Ever Given ficou atravessado no Canal de Suez. Na manhã de 29 de março de 2021, ele já flutuava, disse um agente marítimo. Tinha virado, disse a autoridade do canal. Não flutuava, disse o dono.',
          'Às 10:41 passou um satélite. Ele não tinha interesse nenhum no assunto, e a imagem dele é gratuita.',
        ],
        go: 'Medir a imagem por conta própria',
        photos: [
          {
            label: 'O canal perto de Suez',
            alt: 'Uma imagem de satélite do Canal de Suez entre campos verde-escuros e o deserto claro. Um navio comprido com contêineres brancos está atravessado nele, de margem a margem.',
          },
          { label: '24 de março de 2021', alt: 'O navio visto de cima e de perto, atravessado no canal de margem a margem, com as fileiras de contêineres visíveis' },
          {
            label: '29 de março, 10:41',
            alt: 'O mesmo lugar cinco dias depois. A popa do navio se afastou da margem oeste, a proa ainda toca a margem leste.',
          },
        ],
        papers: [],
        line: [
          ['07:31', 'Um site de notícias informa que o navio flutua'],
          ['102 metros', 'da popa à margem, diz a autoridade do canal'],
          ['10:41', 'A imagem: 106 metros, e a proa ainda na margem'],
          ['15:05', 'O navio se solta, diz o relatório do acidente dois anos depois'],
        ],
        credit: 'Contém dados Copernicus Sentinel modificados de 2021, imagem clareada. O navio tem 400 metros de comprimento.',
      },
      creed: [
        'Todo sinistro chega sozinho',
        'Uma pasta, um regulador, um prejuízo. Isolado, cada um é plausível. Uma quadrilha vive disso: ela conta com que ninguém ponha as pastas lado a lado.',
        'O Gotha põe. Um administrador que reaparece, um escritório que quatro empresas dividem, um número de telefone, uma câmera: o que aparece duas vezes sobe para o topo, com a página em que foi encontrado. Clientes honestos recebem mais cedo, porque você sabe onde olhar.',
      ],
      uses: {
        title: 'Da proposta à indenização',
        items: [
          ['Sinistros que andam juntos', 'Empresas e pessoas de pastas diferentes que têm em comum um administrador, um endereço, um telefone ou uma conta.'],
          ['Fotos do dano', 'Quando uma foto foi tirada e com que câmera, e se uma das suas fichas já a tem.'],
          ['Subscrição', 'Donos, processos, multas, recalls e imprensa de uma empresa, antes de definir o prêmio.'],
          ['Corretores fantasmas', 'Um site do mês passado, uma conta sem passado, uma empresa que nenhum registro conhece.'],
          ['Aeronaves, iates, prédios', 'De quem é o bem segurado, desde quando e por meio de que empresa.'],
          ['O dossiê para o advogado', 'Fatos, páginas, imagens e códigos hash em um só pacote que abre sem o Gotha.'],
        ],
      },
      detail: {
        title: 'A câmera disse 05:30. O sol disse 11:33',
        text: [
          'A sombra é a da Torre Eiffel. Pelo arquivo, são cinco e meia da manhã de 17 de dezembro de 2005, e a essa hora Paris estaria no escuro. O relógio da câmera estava seis horas atrasado, como se tivesse acabado de chegar de Nova York.',
          'Uma foto traz um arquivo consigo, e muitas vezes o arquivo sabe o dia, a câmera e a cidade. O Gotha lê esses dados, e uma sombra os põe à prova. Aí o dano tem uma data, e você pode colocá-la ao lado do início de vigência da apólice.',
          'A câmera também tem um número. Quando dois sinistros de duas cidades foram fotografados com a mesma, alguém tem de explicar.',
        ],
        go: 'O que diz o arquivo de uma foto',
        exhibits: [{ alt: 'Paris vista de cima. Uma sombra larga cai sobre as casas e, quase na mesma linha, um único prédio alto se ergue no horizonte.' }],
        credit: 'Foto: Brian Jeffery Beggerly, <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>, recortada. <a href="/gotha/courses/how-to-find-when-a-photo-was-taken/">Como a hora foi encontrada</a>.',
      },
      shot: {
        title: 'A legenda diz uma coisa, a sombra diz outra',
        text: [
          'Onde o arquivo se cala, a imagem ainda fala. Um píer, quatro iates e um prédio redondo definem o lugar. O comprimento de uma sombra define a hora.',
        ],
        alt: 'Uma foto em três passos no Gotha',
        go: 'Como se encontra um lugar',
      },
      questions: {
        title: 'Perguntas para antes de o dinheiro sair',
        items: [
          'Em que outros sinistros aparece este endereço?',
          'Este telhado já estava quebrado na primavera?',
          'De quem era a empresa um mês antes do incêndio?',
          'Desde quando este corretor existe?',
        ],
      },
      desks: {
        title: 'Quem abre o Gotha',
        items: [
          ['Investigação de fraudes', 'Enxerga a quadrilha por trás de sinistros isolados e pode mostrar cada vínculo.'],
          ['Sinistros', 'Confere uma empresa, uma foto ou um e-mail em minutos e paga o que está claro.'],
          ['Subscrição', 'Conhece donos, litígios e multas antes de dar um preço.'],
          ['Carteira e resseguro', 'Fica sabendo quando uma empresa segurada muda de dono, é processada ou entra em uma lista.'],
        ],
      },
      sources: [
        ['Empresas', 'Registros de 20 países e territórios, com administradores, donos e datas. <a href="/gotha/sources/">País por país</a>.'],
        ['Litígios', 'Decisões de tribunais dos EUA, órgãos reguladores, recalls de alimentos, medicamentos e dispositivos médicos, a imprensa no idioma do país.'],
        ['Imagens', 'O arquivo de uma foto, o número da câmera, as palavras na imagem, sombra e sol, mapas de satélite.'],
        ['Rastros', 'A idade de um site, os certificados dele, contas, telefones, assinaturas de e-mails.'],
        ['Bens', 'Oito registros de aeronaves, embarcações do Canadá, escrituras e cadastros imobiliários fiscais nos Estados Unidos, terrenos de empresas na França.'],
      ],
      faq: [
        ['Como o Gotha liga dois sinistros?', 'Crie fichas para as empresas e as pessoas de cada sinistro, ou deixe o Gotha <a href="/gotha/docs/read-a-document/">ler os documentos</a>. Ele procura cada uma nos registros e na web e compara tudo o que elas têm: administradores, endereços, telefones, contas, certificados, imagens. O que há em comum aparece em <a href="/gotha/docs/hidden-links/">Hidden links</a> (vínculos ocultos).'],
        ['Dá para saber quando uma foto do dano foi tirada?', 'Muitas vezes, sim. O arquivo original guarda a hora, a câmera e o número dela, e às vezes o lugar. Ao passar por um aplicativo de mensagens, ele perde tudo isso, e aí entram em cena <a href="/gotha/docs/where-a-photo-was-taken/">a sombra e os arredores</a>. Peça o original e guarde o código hash.'],
        ['Serve também para a subscrição?', 'Sim. Um <a href="/gotha/docs/due-diligence-report/">relatório</a> sobre uma empresa leva segundos depois de feitas as verificações: donos, sanções, tribunais, órgãos reguladores, recalls e imprensa, com um nível definido por regras fixas e perguntas a fazer antes de assinar.'],
        ['Ele percebe mudanças durante a vigência?', 'Cada ficha é comparada com as listas de sanções todos os dias, e as outras verificações gratuitas se repetem a cada 30 dias. Um novo dono, um processo ou um contrato aparece sozinho.'],
        ['Onde ele funciona?', '{access}'],
      ],
      ask: 'Que sinistro não sai da sua cabeça?',
    },
  },
  lessons: {
    'how-to-search-government-spending-in-another-language': [
      'Como achar um gasto público em um idioma que você não lê',
      'Um prefeito no Brasil, uma distribuidora de alimentos e um pagamento no cartão que 13 equipes encontraram. Um exercício de OSINT com dados abertos em português, e com o que o dinheiro comprou.',
    ],
    'companies-registered-at-the-same-address': [
      'Quando o mesmo endereço ou administrador liga de fato duas empresas',
      'Cerca de 89 mil empresas dividem um prédio em Londres. Um exercício para distinguir um vínculo real entre duas empresas de uma coincidência, e para desenhá-lo de um jeito que outros possam conferir.',
    ],
    'ofac-50-percent-rule-example': [
      'Listas de sanções e a regra dos 50%, com um exemplo real',
      'Uma refinaria na Irlanda foi bloqueada sem que nenhuma lista a citasse. Como seguir uma participação por várias empresas, somar vários donos e conferir um nome.',
    ],
    'strange-aircraft-on-flightradar24': [
      'Quando uma aeronave no mapa é outra coisa',
      'Seis aeronaves pairam de 50 a 150 pés acima do mar, perto da costa da China. Um exercício de OSINT com dados reais: descubra o que elas são e depois compare a sua página com a nossa.',
    ],
    'how-to-find-out-who-owns-a-ship': [
      'Como descobrir de quem é um navio e quem emprestou o dinheiro',
      'Um petroleiro teve cinco nomes e um só número. Um exercício para seguir o número até uma empresa britânica, e até quem tinha o navio como garantia de uma dívida.',
    ],
    'how-to-save-a-web-page-as-evidence': [
      'Como salvar uma página da web para que ela ainda valha no ano que vem',
      'Um tribunal americano recusou uma página da web impressa porque ninguém podia responder por ela. Um exercício de OSINT para salvar páginas, gerar o código hash e achar o que mudou.',
    ],
    'how-to-trace-a-bitcoin-payment': [
      'Como rastrear um pagamento em Bitcoin',
      'Contas famosas do Twitter prometeram dobrar os seus bitcoins. Some o que entrou, siga o que saiu e descubra onde um livro público de transações deixa de ajudar.',
    ],
    'how-to-find-when-a-photo-was-taken': [
      'Como descobrir quando uma foto foi tirada',
      'Em 2019, Donald Trump postou a imagem de uma plataforma de lançamento queimada e não disse quando ela foi feita. Um exercício de OSINT com sombras, um mapa e um satélite.',
    ],
    'how-to-find-out-who-is-behind-a-website': [
      'Como descobrir quem está por trás de um site',
      'O FBI ligou 32 sites a uma só campanha. Um exercício para refazer uma parte disso com registros públicos gratuitos, e para distinguir um vínculo real de uma coincidência.',
    ],
    'how-to-read-email-headers': [
      'Como ler o cabeçalho de um e-mail',
      'Em abril de 2025, um golpe chegou com uma assinatura válida do Google. Um exercício de OSINT sobre o cabeçalho de um e-mail: quem escreveu cada linha e onde a mensagem ficou parada.',
    ],
    'how-to-see-what-a-company-exposes-online': [
      'Como ver o que uma empresa expõe na internet',
      'Logs de certificados, registros TXT, anúncios de vagas e as propriedades de um PDF. Um exercício de OSINT para listar o que uma organização mostra, sem tocar nos sistemas dela.',
    ],
    'how-to-check-if-an-image-is-ai-generated': [
      'Como saber se uma imagem foi feita por IA',
      'Quatro imagens, algumas delas fotografias e algumas feitas por um programa. Um exercício de OSINT para conferir o lugar e o dia antes de perguntar a um detector.',
    ],
  },
};

export default pt;
