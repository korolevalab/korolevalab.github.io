---
title: "Security"
description: "How Gotha and Luft protect your data in the browser and on a Mac, what is up to you, and how to report a security problem to Koroleva Lab."
lead: "Your copy of Gotha or Luft is yours alone. In the browser it lies on our server behind your sign-in, on a Mac on your own computer."
short: "How your data is protected, and how to report a weakness."
group: "Trust"
order: 2
updated: "2027-01-01"
---

## In the browser

- **A copy for each person.** Yours has a container, a database, files and keys of its own. One copy gets no answer from another.
- **A guarded door.** Every request passes the sign-in first. A password has at least 8 characters, with letters and digits, and we keep only its fingerprint. A code from your phone can stand behind it.
- **You hear about it.** We write to you when somebody signs in from a new browser, when your password is changed, and when several wrong codes follow the right password.
- **Encrypted.** Your browser and the server speak https. The daily backup of the server is encrypted, and the key to it lies elsewhere.
- **When we open it.** Only if you ask us to help you with something in it, or if a law obliges us to. What we see of it otherwise is on the page about [privacy](/privacy/).

## On a Mac

- **Local.** Both programs answer only on the address of your own computer. They refuse requests that come from other websites.
- **Quiet.** Neither program reports to us.

## In both

- **Careful with the web.** Gotha opens public addresses only, never one in the network it runs in, and checks every redirect again.
- **Read only.** Luft can show the account in your trading platform and cannot place an order there. A key for Binance that could trade or withdraw is refused.
- **Tested.** Automated tests run on every change before a release.

## What is up to you

In the browser:

- Take a password that you use nowhere else, and set up the code from your phone under **Account**. Keep the spare codes on paper.
- Sign out on a computer that other people use. **Account** shows every browser in which you are signed in.
- Give each key that you connect a spending limit. The programs do not show a stored key again.
- Both programs make a backup every day beside the data. Download a copy now and then, and keep it as safe as the original.

On a Mac:

- The data lies in ordinary files, and the programs, up to the current versions, do not encrypt them. The password of a profile locks the window and does not encrypt the files either. Turn on the encryption of your disk, FileVault.
- Keys for services you connect lie in a file beside the data. Give each one a spending limit, and do not share the folder.
- The daily backup lies on the same disk. Keep another one elsewhere.
- The Mac apps, up to the current versions, are not signed with an Apple certificate. Accept a copy only from us.

## Reporting a problem

Write to [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Security%20report) with the subject "Security report". Tell us:

- which program and version, or which address on this site;
- what an attacker could do;
- the steps that show it.

We confirm that your report has arrived, tell you what we make of it and let you know when it is repaired. If you like, we name you in the release notes. We pay no rewards at present.

Our details for security researchers are also in [security.txt](/.well-known/security.txt).

## Rules for research

This covers korolevalab.com, the accounts and the programs in the browser at its addresses, and the released versions of the Mac apps. GitHub, Cloudflare and other services we use have rules of their own.

Please test only with data and accounts that are yours. Do not read, change or delete what belongs to others, do not slow the site or the server down, and do not try to deceive people. Give us time to repair the problem before you publish it.

If you act in good faith and keep to these rules, we will not take legal action against you for your research.
