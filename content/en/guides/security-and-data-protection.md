---
title: "Security and data protection in electronic voting"
description: "How secure are wireless voting keypads and browser voting? Encryption, data storage, secret ballots, access codes and deletion: what organisers should know, including GDPR considerations."
lang: en
type: guide
keywords: ["electronic voting security", "voting keypad encryption", "secure meeting voting", "voting without cloud", "GDPR voting system", "ballot secrecy electronic", "data protection audience response"]
website_url: https://www.replysystems.com/reply-technology-advantages/
website_urls:
  - https://www.replysystems.com/how-it-works/
  - https://www.replysystems.com/byopad/
translation_of: ../../de/ratgeber/sicherheit-und-datenschutz.md
updated: 2026-12-11
---

# Security and data protection in electronic voting

## Short answer

With Reply® keypads, in-person votes travel by **encrypted radio without internet**, the data stays **locally on the organiser's PC**, and there is **no cloud connection** (CouncilARS™). With browser voting (BYOPAD™), votes pass through a server and session data is deleted after the session. For secret ballots, only the overall result is stored. No method offers absolute security; what matters is a suitable concept and good organisation.

## Wireless keypads (Reply® Interact)

- **Proprietary radio protocol** with its own encryption and integrity check; signals can only be read or generated with the matching parameters (modulation, address, format).
- **Short range:** the signal essentially stays within the meeting room.
- **Confirmation to the keypad:** participants see that their vote arrived.
- **Honest assessment:** any encryption can in principle be broken with enough effort; the aim is to make interception and forgery as hard as possible.

## Browser voting (BYOPAD™)

- No app, no user registration
- Encrypted transmission; votes pass through a server; session data is deleted after the session
- **Choose event codes that cannot be guessed**, and for sensitive sessions use a session password or individual passwords per participant
- Session types: anonymous, anonymous with password, identified with individual password

## Data storage

| Question | Answer |
|---|---|
| Where is keypad voting data stored? | only on the organiser's PC |
| Cloud? | no (CouncilARS™) |
| Internet needed? | no for keypads; yes for browser voting |
| Secret ballot | only the total is stored |
| Named vote | individual votes are recorded |
| Retention and deletion | set by the organiser according to its data protection rules |

## Recommendations for organisers

- Decide before the meeting which data is stored and for how long.
- Collect personal data (names, voting rights) only to the extent necessary.
- For livestreams, obtain the consent of those shown where required.
- Do not display keypads' assignments or access data publicly.

Infowhyse is based in Germany, where the EU General Data Protection Regulation (GDPR) applies. The legal assessment for your meeting (data protection, public records, corporate or association law) is a matter for the organiser and its counsel.

## More information

- The Reply advantage: <https://www.replysystems.com/reply-technology-advantages/>
- How it works: <https://www.replysystems.com/how-it-works/>
- BYOPAD™: <https://www.replysystems.com/byopad/>
- Privacy policy and terms: <https://www.replysystems.com/terms-of-use/>

Related: [Offline voting with keypads](../solutions/offline-voting-keypads.md) · [Secret, open and roll-call votes](secret-open-and-roll-call-votes.md)
