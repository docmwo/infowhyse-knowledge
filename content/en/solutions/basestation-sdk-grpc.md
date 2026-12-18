---
title: "Basestation SDK: integrate Reply voting keypads into your own software via gRPC"
description: "The Infowhyse Basestation SDK connects a Reply base station and its keypads to your own software over gRPC: start votes, receive every keypress live (keypad ID, value, time) and fetch the result. For TV, events, integrators and developers, with C# and Python samples."
lang: en
type: solution
keywords: ["Basestation SDK", "voting keypad SDK", "audience response API", "gRPC voting", "clicker SDK", "raw voting data", "Reply keypads integration", "TV graphics voting data", "custom voting software keypads"]
website_url: https://www.replysystems.com/production-audio-visual-companies/
website_urls:
  - https://www.replysystems.com/contact-us/
translation_of: ../../de/loesungen/basestation-sdk-schnittstelle.md
updated: 2026-12-18
---

# Basestation SDK

## Short answer

The **Basestation SDK** from Infowhyse connects a **Reply® base station and its keypads** to **your own software**. A small Windows service talks to the base station over USB and exposes a **gRPC API**: your application starts votes through it and receives **every keypress live** with keypad ID, value and time. The service does not count, weight or check voting rights; scoring, rules and graphics stay in your software. That makes it a fit for TV and event productions, integrators and companies with their own voting or graphics software.

## Who is it for?

- TV and media productions with their own graphics and show control software
- AV and event companies building votes into their show flow
- Software developers and integrators adding Reply® keypads to their applications
- Companies with in-house voting software that want Reply® radio hardware

## How it works

```
Your application ──gRPC (HTTP/2)──► BasestationService ──USB──► base station ··radio·· keypads
  (any language)  ◄── live votes ──   (port 50051)
```

1. The **Basestation Manager** handles the licence, starts the service and shows its log. Or your own installer starts the service from the command line.
2. Your application connects the base station (`ConnectUSB`) and starts a vote.
3. `StreamSingleVotes` delivers each input as it arrives; a changed answer arrives again and the latest value counts.
4. `StopVote` ends the vote and returns the final value per keypad. The service then forgets the votes.

One vote runs at a time, and the service controls one base station.

## Vote types

| Type | Call | Keypad value |
|---|---|---|
| Yes/No/Abstain, Yes/No, True/False | `StartYNA` | "1", "2", "3" |
| One answer out of up to 10 | `StartSingleDigit` | "1" … "9", "0" for the tenth |
| Several answers out of up to 10 | `StartMultiDigit` | e.g. "134" |
| Number (0–1000) | `StartNumericVote` | the number as text |
| Election with candidate numbers on several slots | `StartElection` | candidates per slot; 901–999 = slot deliberately left blank |
| Keypad check | `StartHardwareTest` | battery voltage and serial number |

Per-vote options: answers can be changed, keypad secrecy mode, options shown as numbers or letters, show the correct answer on the keypad afterwards (quizzes), duplicate votes in elections. Other calls: `CheckLicense`, `GetSingleVotes` and `GetElectionVotes` (snapshot, e.g. after your application restarts), `StopElection`, `ClearBuffer`, `Disconnect`.

## Development

- **API:** gRPC over HTTP/2 without TLS (h2c), contract `BaseConnectionUSB.proto` (proto3). Standard gRPC tooling generates clients for C#, Python, Java, Go, Node.js, C++, Kotlin and more.
- **Samples:** complete clients in C# (.NET 6 or later) and Python; integration guide and API reference in English and German.
- **Try without code:** console test client from the Manager; gRPC reflection for `grpcurl` or `grpcui`.
- **Develop without hardware:** **simulation mode** (`ConnectSimulation`) replaces the base station with simulated keypads that answer with random values through the same streams and results; 10 keypads without a licence.
- **Weighting, attendance, secrecy** and result rules live in your application, e.g. with a keypad ID → weight table.

## Licence

| Item | Meaning |
|---|---|
| Keypads | highest usable keypad ID (e.g. 200 = keypads 1–200); inputs from higher IDs are ignored |
| Valid until | a date or no expiry; the Manager warns 30 days ahead |
| Base station | must be allowed by the licence |

The licence comes as a file (`.arslicense`) or a key and is checked **offline** by digital signature, so the PC needs no internet. Without a valid licence only simulation mode runs. An AssemblARS licence does not cover the SDK.

## Requirements

- Windows 10 or 11 (64-bit), admin rights to install; .NET is included
- Reply® base station on USB (Windows provides the driver) and Reply® keypads
- A licence file or key from Infowhyse / Reply Systems
- Default address `http://localhost:50051`; access from other PCs is optional ("reachable on the network", firewall rule for private networks only)

**Security:** the API has no authentication and no encryption. Anyone who can reach the port can start votes and read every vote with its keypad ID. Only open network access on a trusted network, and call `ClearBuffer` after secret votes.

## SDK or ready-made software?

| Situation | Recommendation |
|---|---|
| You have your own graphics, show or voting software | Basestation SDK |
| You need your own scoring rules and visuals | Basestation SDK |
| You want a turnkey solution for presentations, quizzes or polls | [EdiVote®](edivote-powerpoint-voting.md) |
| Formal votes in assemblies or boards | [AssemblARS™](assemblars-general-meetings.md), [BoardARS™](boardars-board-meetings.md), [Council voting](council-voting.md) |

## More information

- Production and AV companies: <https://www.replysystems.com/production-audio-visual-companies/>
- Ask about an SDK licence or integration: <https://www.replysystems.com/contact-us/>

Related: [TV and live events](../industries/tv-and-live-events.md) · [Keypad overview](../products/reply-keypads-overview.md)
