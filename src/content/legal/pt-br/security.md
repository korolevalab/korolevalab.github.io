---
title: "Segurança"
description: "Como o Gotha e o Luft protegem seus dados, o que fica por sua conta e como comunicar um problema de segurança ao Koroleva Lab."
lead: "O servidor mais seguro para a sua pesquisa é o que não existe. O Gotha e o Luft funcionam no seu próprio computador, e os dados deles ficam ali."
short: "Como seus dados são protegidos e como comunicar uma falha."
group: "Trust"
order: 2
updated: "2026-12-28"
---

## Como os programas são feitos

- **Locais.** Os dois programas só respondem no endereço do seu próprio computador. Eles recusam solicitações que vêm de outros sites.
- **Discretos.** Nenhum dos dois nos informa nada. Não temos nenhuma cópia dos seus dados que alguém pudesse roubar de nós.
- **Cautelosos na web.** O Gotha só abre endereços públicos, nunca um da sua própria rede, e verifica de novo cada redirecionamento.
- **Somente leitura.** O Luft pode mostrar a conta da sua plataforma de trading, mas não pode enviar ordens para lá. Uma chave da Binance que permita operar ou sacar é recusada.
- **Testados.** Testes automáticos rodam a cada alteração, antes de cada lançamento.

## O que fica por sua conta

- Os dados ficam em arquivos comuns, e os programas, até as versões atuais, não os criptografam. A senha de um perfil bloqueia a janela e também não criptografa os arquivos. Ative a criptografia do seu disco, como o FileVault em um Mac.
- As chaves dos serviços que você conecta ao Gotha ficam em um arquivo de configurações. O Gotha não mostra de novo uma chave guardada. Dê a cada chave um limite de gastos e não compartilhe a pasta.
- Faça backups e guarde-os com a mesma segurança do original. Desde a versão 0.2.0, os dois programas fazem um por dia sozinhos, mas no mesmo disco. Mantenha outro em outro lugar.
- Os aplicativos para Mac, até as versões atuais, não são assinados com um certificado da Apple. Só aceite uma cópia que venha de nós.

## Como comunicar um problema

Escreva para [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Problema%20de%20seguran%C3%A7a) com o assunto “Problema de segurança”. Informe:

- qual programa e versão, ou qual endereço deste site;
- o que um invasor poderia fazer;
- os passos que mostram isso.

Confirmamos que o seu relato chegou, contamos o que concluímos e avisamos quando o problema estiver corrigido. Se você quiser, citamos o seu nome nas notas da versão. No momento, não pagamos recompensas.

As nossas informações para pesquisadores de segurança também estão em [security.txt](/.well-known/security.txt).

## Regras para a pesquisa

Estas regras abrangem o korolevalab.com e as versões lançadas do Gotha e do Luft. O GitHub, a Cloudflare e outros serviços que usamos têm regras próprias.

Por favor, faça testes somente com dados e contas que sejam seus. Não leia, não altere e não apague o que pertence a outros, não deixe o site lento e não tente enganar pessoas. Dê-nos tempo para corrigir o problema antes de divulgá-lo.

Se você agir de boa-fé e respeitar estas regras, não tomaremos medidas judiciais contra você por causa da sua pesquisa.
