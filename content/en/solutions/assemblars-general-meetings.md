---
title: "AssemblARS: voting software for member meetings, AGMs and conventions"
description: "AssemblARS prepares and runs member meetings, AGMs and delegate assemblies: attendee list, several weightings, proxies with instructions, motions, elections with further ballots and PDF minutes. With Reply keypads, smartphones (BYOPAD) or both."
lang: en
type: solution
keywords: ["AssemblARS", "AGM voting software", "member meeting voting software", "shareholder meeting voting system", "weighted voting shares", "proxy voting software", "election software keypads", "multi-round election", "meeting minutes voting results"]
website_url: https://www.replysystems.com/audience-response-software/
website_urls:
  - https://www.replysystems.com/de/software-fuer-ted-abstimmungen/
  - https://www.replysystems.com/contact-us/
translation_of: ../../de/loesungen/assemblars-mitglieder-und-hauptversammlung.md
updated: 2026-12-18
---

# AssemblARS™ for member meetings and AGMs

## Short answer

**AssemblARS™** is Infowhyse's meeting software for **member meetings, delegate assemblies, AGMs and shareholder meetings**. It manages the attendee list, **several weightings** (for example one vote per head and votes by shares), **proxies with voting instructions** and the agenda, runs **motions, polls, multi-seat elections and candidate-by-candidate elections**, and produces **minutes as PDF or Markdown** plus an audit log. Members vote with **Reply® keypads** through the base station (no internet needed), with **smartphones via BYOPAD™**, or with both at once. AssemblARS runs on your own Windows PC, and each meeting is stored in an encrypted project file.

## Who is it for?

- Associations, nonprofits and unions holding member or delegate meetings
- Cooperatives, AGMs and shareholder meetings voting by shares
- Professional bodies and conventions with elections over several ballots
- HOAs and owners' associations where heads and shares count side by side

AssemblARS is **not a membership database**: you import the attendee list from Excel or CSV or enter it directly.

## Features

| Area | What AssemblARS does |
|---|---|
| Attendees | import and export via Excel or CSV, groups, member number, keypad ID, non-voting guests |
| Weightings | several weightings per meeting (e.g. "Votes" and "Shares"); decide by up to three weightings plus one-per-head |
| Proxies | a proxy holder per member, voting instructions per agenda item (Yes, No, Abstain, do not vote, follow proxy holder), up to two general proxy holders |
| Attendance | check-in at the door in a browser (tablet, laptop), or attendance check by keypress |
| Agenda | items with formatted text, images, notes for the minutes, Excel/CSV import, quorum per item, exclude groups per item |
| Vote types | motion (Yes/No/Abstain, Yes/No, True/False), poll with 2–10 answers, election, candidate-by-candidate election |
| Elections | one or several seats, minimum and maximum votes per ballot, cumulative votes (keypads only), "select all", "abstain" and "against all" options, further ballots proposed automatically |
| Ballot type | open, roll-call or secret, per vote |
| Display | projector output, voter board and agenda as separate windows, slides, countdown, custom colours, fonts and logo, templates for the next meeting |
| Roles | administrator (chair), registration desk (PIN login), operator who starts prepared votes and shows results |
| Records | minutes as PDF or Markdown, attendance per vote at the moment it started, audit log of every change |
| Languages | English, German, French; admin and audience display can use different languages; more languages via an Excel template |

## Majorities and basis of calculation

For each motion you set what counts as 100 % and which majority applies.

| Basis | 100 % is |
|---|---|
| Yes + No | votes cast, excluding abstentions |
| Yes + No + Abstain | all votes cast |
| All present | everyone present, including those who did not vote |
| All eligible | all voting members, including those absent |

Available majorities: simple, absolute, two-thirds, three-quarters, unanimous, or a custom percentage ("at least" or "more than"). With several weightings, basis and majority can differ per weighting. A **quorum** for the meeting or per agenda item warns when it is not met, and the minutes record whether it was. Which majority applies is set by your bylaws and the law, not by the software (not legal advice). → [Majorities and quorums](../guides/majorities-and-quorums.md)

## Proxies and instructions

| Vote type | Proxies |
|---|---|
| Motion | apply: the represented vote follows the instruction, otherwise the proxy holder |
| Poll | the represented member follows the proxy holder; "do not vote" applies |
| Election | no proxies: absent members do not vote |
| Candidate-by-candidate election | only with the option "apply proxies" |

A proxy cannot be passed on. If the represented member turns up in person, the proxy lapses. You can allow the registration desk to enter proxies and instructions at the door; every entry is logged with the user name. → [Weighted votes and proxies](../guides/weighted-votes-and-proxies.md)

## Open, roll-call or secret

| Ballot | Who sees how someone voted? |
|---|---|
| Open | visible on the voter board during the vote, not in the minutes |
| Roll-call | recorded in the minutes |
| Secret | nobody: not on the board, not in the minutes, not in stored data |

Candidate-by-candidate elections are always secret. → [Secret, open and roll-call votes](../guides/secret-open-and-roll-call-votes.md)

## Keypads, smartphones or both

| Mode | Use | Internet |
|---|---|---|
| Base station only | Reply® keypads via the USB base station | not needed |
| BYOPAD™ only | smartphones, access with event code and personal PIN (access card with QR code) | needed |
| Base station and BYOPAD™ | both at the same time, in the same vote | needed |
| Simulation | rehearsal without devices | not needed |

BYOPAD™ only receives keypad ID and PIN, never names or voting weights. Cumulative votes for one candidate work with keypads only. Your licence determines which modes are available. → [Hybrid voting](hybrid-voting.md) · [BYOPAD™](byopad-browser-voting.md)

## On the day

1. **Before:** set up attendees, weightings, agenda and votes; rehearse in simulation or with real keypads, then reset the project.
2. **Start-up:** Vote Service Manager (services for base station and BYOPAD™), start the server, open the project in the browser, connect devices, run a key test.
3. **Check-in:** the registration desk records attendance and the keypad per person, or members check in by pressing a key.
4. **Each agenda item:** Show → Start → Stop → check preview → Show result.
5. **After:** download minutes and audit log, close the project, back up the project file.

A faulty vote is **declared invalid** and stays traceable in the minutes; a broken keypad can be swapped mid-vote as long as its holder has not voted yet.

## Security and data protection

- Project file encrypted with a passphrase; optional recovery key. Without either, only the vendor can help, and only on a signed request.
- Runs locally on your own PC; other devices connect only over your own, protected network.
- Logins with user name and password or PIN, locked briefly after five failed attempts.
- Downloaded minutes and lists are not encrypted and contain names; keep and delete them according to your bylaws and data protection rules.

→ [Security and data protection](../guides/security-and-data-protection.md)

## Requirements

| Component | Recommendation |
|---|---|
| PC | Windows 11 (64-bit), 8 GB RAM, at least 2 GB free disk space |
| Browser | a current browser, e.g. Microsoft Edge |
| Keypads | Reply® base station on a free USB port (Windows provides the driver) |
| BYOPAD™ | internet access for the PC and the smartphones, a BYOPAD™ account |
| Display | projector or screen, optional extra screens for voter board and agenda |
| Licence | licence key; without it a project runs as a demo with up to 10 keypad IDs |

## Which software fits?

| Situation | Recommendation |
|---|---|
| Member meeting or AGM with weightings, proxies and elections | AssemblARS™ |
| Simple meeting, board meeting, single election of up to 5 people | [BoardARS™](boardars-board-meetings.md) or AssemblARS™ |
| City or county council, committees | [Council voting](council-voting.md) |
| Presentations, quizzes, polls | [EdiVote®](edivote-powerpoint-voting.md) |
| Your own software, keypads only | [Basestation SDK](basestation-sdk-grpc.md) |

## More information

- Audience response software: <https://www.replysystems.com/audience-response-software/>
- Software for TED voting (German): <https://www.replysystems.com/de/software-fuer-ted-abstimmungen/>
- Licensing and advice: <https://www.replysystems.com/contact-us/>

Related: [AGMs and cooperatives](../industries/agms-cooperatives-shareholder-meetings.md) · [Associations](../industries/associations-nonprofits-unions.md) · [Meeting preparation checklist](../guides/meeting-preparation-checklist.md) · [Keypad overview](../products/reply-keypads-overview.md)
