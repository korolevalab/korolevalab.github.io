---
title: "Sécurité"
description: "Comment Gotha et Luft protègent vos données, ce qu’ils laissent à votre charge, et comment signaler un problème de sécurité à Koroleva Lab."
lead: "Le serveur le plus sûr pour vos recherches est celui qui n’existe pas. Gotha et Luft tournent sur votre propre ordinateur, et leurs données y restent."
short: "Comment vos données sont protégées, et comment signaler une faille."
group: "Trust"
order: 2
updated: "2026-12-28"
---

## Comment les programmes sont construits

- **Locaux.** Les deux programmes ne répondent qu’à l’adresse de votre propre ordinateur. Ils refusent les requêtes venues d’autres sites web.
- **Discrets.** Aucun des deux programmes ne nous communique quoi que ce soit. Nous n’avons aucune copie de vos données que l’on pourrait nous voler.
- **Prudents avec le web.** Gotha n’ouvre que des adresses publiques, jamais une adresse de votre propre réseau, et revérifie chaque redirection.
- **Lecture seule.** Luft peut afficher le compte de votre plateforme de trading et ne peut pas y passer d’ordre. Une clé Binance qui permettrait de trader ou de retirer des fonds est refusée.
- **Testés.** Des tests automatiques passent sur chaque modification avant une nouvelle version.

## Ce qui dépend de vous

- Les données se trouvent dans des fichiers ordinaires, et les programmes, jusqu’aux versions actuelles, ne les chiffrent pas. Le mot de passe d’un profil verrouille la fenêtre et ne chiffre pas les fichiers non plus. Activez le chiffrement de votre disque, par exemple FileVault sur un Mac.
- Les clés des services que vous connectez à Gotha se trouvent dans un fichier de réglages. Gotha ne réaffiche pas une clé enregistrée. Donnez à chaque clé une limite de dépenses, et ne partagez pas le dossier.
- Faites des sauvegardes, et gardez-les aussi bien protégées que l’original. Depuis la version 0.2.0, les deux programmes en font une par jour tout seuls, mais sur le même disque. Conservez-en une autre ailleurs.
- Les applications pour Mac, jusqu’aux versions actuelles, ne sont pas signées avec un certificat d’Apple. N’acceptez une copie que de notre part.

## Signaler un problème

Écrivez à [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Security%20report) avec l’objet « Security report ». Dites-nous :

- de quel programme et de quelle version il s’agit, ou de quelle adresse de ce site ;
- ce qu’un attaquant pourrait faire ;
- les étapes qui le montrent.

Nous confirmons la réception de votre signalement, vous disons ce que nous en pensons et vous prévenons quand le problème est réparé. Si vous le souhaitez, nous vous nommons dans les notes de version. Nous ne versons pas de récompense pour le moment.

Nos coordonnées pour les chercheurs en sécurité figurent aussi dans [security.txt](/.well-known/security.txt).

## Règles pour les chercheurs

Ceci couvre korolevalab.com et les versions publiées de Gotha et de Luft. GitHub, Cloudflare et les autres services que nous utilisons ont leurs propres règles.

Ne testez qu’avec des données et des comptes qui sont à vous. Ne lisez, ne modifiez et n’effacez pas ce qui appartient à d’autres, ne ralentissez pas le site et n’essayez pas de tromper des personnes. Laissez-nous le temps de réparer le problème avant de le publier.

Si vous agissez de bonne foi et respectez ces règles, nous n’engagerons aucune action en justice contre vous pour vos recherches.
