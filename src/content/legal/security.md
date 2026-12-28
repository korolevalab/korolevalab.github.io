---
title: "Security"
description: "How Gotha and Luft protect your data, what they leave to you, and how to report a security problem to Koroleva Lab."
lead: "The safest server for your research is the one that does not exist. Gotha and Luft run on your own computer, and their data stays there."
short: "How your data is protected, and how to report a weakness."
group: "Trust"
order: 2
updated: "2026-12-28"
---

## How the programs are built

- **Local.** Both programs answer only on the address of your own computer. They refuse requests that come from other websites.
- **Quiet.** Neither program reports to us. We have no copy of your data that could be stolen from us.
- **Careful with the web.** Gotha opens public addresses only, never one in your own network, and checks every redirect again.
- **Read only.** Luft can show the account in your trading platform and cannot place an order there. A key for Binance that could trade or withdraw is refused.
- **Tested.** Automated tests run on every change before a release.

## What is up to you

- The data lies in ordinary files, and the programs, up to the current versions, do not encrypt them. The password of a profile closes the window and does not encrypt the files either. Turn on the encryption of your disk, such as FileVault on a Mac.
- Keys for services you connect to Gotha lie in a settings file. Gotha does not show a stored key again. Give each key a spending limit, and do not share the folder.
- Make backups, and keep them as safe as the original. Since version 0.2.0 both programs make one a day by themselves, but on the same disk. Keep another one elsewhere.
- The Mac apps, up to the current versions, are not signed with an Apple certificate. Accept a copy only from us.

## Reporting a problem

Write to [launch@korolevalab.com](mailto:launch@korolevalab.com?subject=Security%20report) with the subject "Security report". Tell us:

- which program and version, or which address on this site;
- what an attacker could do;
- the steps that show it.

We confirm that your report has arrived, tell you what we make of it and let you know when it is repaired. If you like, we name you in the release notes. We pay no rewards at present.

Our details for security researchers are also in [security.txt](/.well-known/security.txt).

## Rules for research

This covers korolevalab.com and the released versions of Gotha and Luft. GitHub, Cloudflare and other services we use have rules of their own.

Please test only with data and accounts that are yours. Do not read, change or delete what belongs to others, do not slow the site down, and do not try to deceive people. Give us time to repair the problem before you publish it.

If you act in good faith and keep to these rules, we will not take legal action against you for your research.
