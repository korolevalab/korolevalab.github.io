---
title: "Sécurité"
description: "Comment Gotha et Luft protègent vos données dans le navigateur et sur Mac, ce qui dépend de vous, et comment signaler un problème de sécurité à Koroleva Lab."
lead: "Votre copie de Gotha ou de Luft n’est qu’à vous. Dans le navigateur, elle se trouve sur notre serveur, derrière votre connexion ; sur Mac, sur votre propre ordinateur."
short: "Comment vos données sont protégées, et comment signaler une faille."
group: "Trust"
order: 2
updated: "2026-12-31"
---

## Dans le navigateur

- **Une copie par personne.** La vôtre a son propre conteneur, sa base de données, ses fichiers et ses clés. Une copie n’obtient aucune réponse d’une autre.
- **Une porte gardée.** Chaque requête passe d’abord par la connexion. Un mot de passe compte au moins 8 caractères, avec des lettres et des chiffres, et nous n’en gardons que l’empreinte. Un code que votre téléphone génère peut s’y ajouter.
- **Vous êtes prévenu.** Nous vous écrivons quand quelqu’un se connecte depuis un nouveau navigateur, quand votre mot de passe est modifié et quand plusieurs codes erronés suivent le bon mot de passe.
- **Chiffrement.** Votre navigateur et le serveur communiquent en https. La sauvegarde quotidienne du serveur est chiffrée, et la clé se trouve ailleurs.
- **Quand nous l’ouvrons.** Seulement si vous nous demandez de vous aider sur quelque chose qui s’y trouve, ou si une loi nous y oblige. Ce que nous en voyons sans l’ouvrir figure sur la page [Confidentialité](/fr/privacy/).

## Sur Mac

- **Locaux.** Les deux programmes ne répondent qu’à l’adresse de votre propre ordinateur. Ils refusent les requêtes venues d’autres sites web.
- **Discrets.** Aucun des deux programmes ne nous communique quoi que ce soit.

## Dans les deux cas

- **Prudents avec le web.** Gotha n’ouvre que des adresses publiques, jamais une adresse du réseau où il fonctionne, et revérifie chaque redirection.
- **Lecture seule.** Luft peut afficher le compte de votre plateforme de trading et ne peut pas y passer d’ordre. Une clé Binance qui permettrait de trader ou de retirer des fonds est refusée.
- **Testés.** Des tests automatiques passent sur chaque modification avant une nouvelle version.

## Ce qui dépend de vous

Dans le navigateur :

- Prenez un mot de passe que vous n’utilisez nulle part ailleurs, et activez sous **Compte** le code que votre téléphone génère. Gardez les codes de secours sur papier.
- Déconnectez-vous sur un ordinateur que d’autres utilisent. **Compte** montre chaque navigateur où votre session est ouverte.
- Donnez une limite de dépenses à chaque clé que vous connectez. Les programmes ne réaffichent pas une clé enregistrée.
- Les deux programmes font chaque jour une sauvegarde à côté des données. Téléchargez de temps en temps une copie de votre travail, et gardez-la aussi bien protégée que l’original.

Sur Mac :

- Les données se trouvent dans des fichiers ordinaires, et les programmes, jusqu’aux versions actuelles, ne les chiffrent pas. Le mot de passe d’un profil verrouille la fenêtre et ne chiffre pas les fichiers non plus. Activez le chiffrement de votre disque, FileVault.
- Les clés des services que vous connectez se trouvent dans un fichier à côté des données. Fixez une limite de dépenses à chacune et ne partagez pas le dossier.
- La sauvegarde quotidienne se trouve sur le même disque. Conservez-en une autre ailleurs.
- Les applications pour Mac, jusqu’aux versions actuelles, ne sont pas signées avec un certificat d’Apple. N’acceptez une copie que de notre part.

## Signaler un problème

Écrivez à [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Security%20report) avec l’objet « Security report ». Dites-nous :

- de quel programme et de quelle version il s’agit, ou de quelle adresse de ce site ;
- ce qu’un attaquant pourrait faire ;
- les étapes qui le montrent.

Nous confirmons la réception de votre signalement, vous disons ce que nous en pensons et vous prévenons quand le problème est réparé. Si vous le souhaitez, nous vous nommons dans les notes de version. Nous ne versons pas de récompense pour le moment.

Nos coordonnées pour les chercheurs en sécurité figurent aussi dans [security.txt](/.well-known/security.txt).

## Règles pour les chercheurs

Ceci couvre korolevalab.com, les comptes et les programmes dans le navigateur à ses adresses, et les versions publiées des applications pour Mac. GitHub, Cloudflare et les autres services que nous utilisons ont leurs propres règles.

Ne testez qu’avec des données et des comptes qui sont à vous. Ne lisez, ne modifiez et n’effacez pas ce qui appartient à d’autres, ne ralentissez ni le site ni le serveur, et n’essayez pas de tromper des personnes. Laissez-nous le temps de réparer le problème avant de le publier.

Si vous agissez de bonne foi et respectez ces règles, nous n’engagerons aucune action en justice contre vous pour vos recherches.
