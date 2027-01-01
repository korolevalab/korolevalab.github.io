---
title: "Segurança"
description: "Como o Gotha e o Luft protegem seus dados no navegador e no Mac, o que fica por sua conta e como comunicar um problema de segurança ao Koroleva Lab."
lead: "A sua cópia do Gotha ou do Luft é só sua. No navegador, ela fica em nosso servidor, protegida pelo seu login; no Mac, no seu próprio computador."
short: "Como seus dados são protegidos e como comunicar uma falha."
group: "Trust"
order: 2
updated: "2027-01-01"
---

## No navegador

- **Uma cópia para cada pessoa.** A sua tem contêiner, banco de dados, arquivos e chaves próprios. Uma cópia não recebe resposta de outra.
- **Uma porta vigiada.** Toda solicitação passa primeiro pelo login. Uma senha tem pelo menos 8 caracteres, com letras e números, e só guardamos o hash dela. Atrás da senha pode haver ainda um código gerado pelo seu telefone.
- **Você fica sabendo.** Escrevemos a você quando alguém entra a partir de um navegador novo, quando a sua senha é alterada e quando vários códigos errados vêm depois da senha certa.
- **Com criptografia.** O seu navegador e o servidor se comunicam por https. O backup diário do servidor é criptografado, e a chave dele fica em outro lugar.
- **Quando a abrimos.** Só se você nos pedir ajuda com algo que está nela ou se uma lei nos obrigar a isso. O que vemos dela sem abri-la está na página sobre [privacidade](/pt-br/privacy/).

## No Mac

- **Locais.** Os dois programas só respondem no endereço do seu próprio computador. Eles recusam solicitações que vêm de outros sites.
- **Discretos.** Nenhum dos dois nos informa nada.

## Nos dois casos

- **Cautelosos na web.** O Gotha só abre endereços públicos, nunca um da rede em que está rodando, e verifica de novo cada redirecionamento.
- **Somente leitura.** O Luft pode mostrar a conta da sua plataforma de trading, mas não pode enviar ordens para lá. Uma chave da Binance que permita operar ou sacar é recusada.
- **Testados.** Testes automáticos rodam a cada alteração, antes de cada lançamento.

## O que fica por sua conta

No navegador:

- Escolha uma senha que você não use em nenhum outro lugar e ative em **Conta** o código gerado pelo seu telefone. Guarde os códigos reserva em papel.
- Saia da conta em um computador que outras pessoas usam. **Conta** mostra todos os navegadores em que você tem uma sessão aberta.
- Dê um limite de gastos a cada chave que você conectar. Os programas não mostram de novo uma chave guardada.
- Os dois programas fazem um backup por dia ao lado dos dados. Baixe uma cópia de vez em quando e guarde-a com a mesma segurança do original.

No Mac:

- Os dados ficam em arquivos comuns, e os programas, até as versões atuais, não os criptografam. A senha de um perfil bloqueia a janela e também não criptografa os arquivos. Ative a criptografia do seu disco, o FileVault.
- As chaves dos serviços que você conecta ficam em um arquivo ao lado dos dados. Defina um limite de gasto para cada uma e não compartilhe a pasta.
- O backup diário fica no mesmo disco. Mantenha outro em outro lugar.
- Os aplicativos para Mac, até as versões atuais, não são assinados com um certificado da Apple. Só aceite uma cópia que venha de nós.

## Como comunicar um problema

Escreva para [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Problema%20de%20seguran%C3%A7a) com o assunto “Problema de segurança”. Informe:

- qual programa e versão, ou qual endereço deste site;
- o que um invasor poderia fazer;
- os passos que mostram isso.

Confirmamos que o seu relato chegou, contamos o que concluímos e avisamos quando o problema estiver corrigido. Se você quiser, citamos o seu nome nas notas da versão. No momento, não pagamos recompensas.

As nossas informações para pesquisadores de segurança também estão em [security.txt](/.well-known/security.txt).

## Regras para a pesquisa

Estas regras abrangem o korolevalab.com, as contas e os programas que abrem no navegador em endereços dele, e as versões lançadas dos aplicativos para Mac. O GitHub, a Cloudflare e outros serviços que usamos têm regras próprias.

Por favor, faça testes somente com dados e contas que sejam seus. Não leia, não altere e não apague o que pertence a outros, não deixe o site nem o servidor lentos e não tente enganar pessoas. Dê-nos tempo para corrigir o problema antes de divulgá-lo.

Se você agir de boa-fé e respeitar estas regras, não tomaremos medidas judiciais contra você por causa da sua pesquisa.
