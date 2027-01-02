# Network Traffic Investigation — Case 001

**Classification:** Controlled training simulation; not a production incident.
**Completion:** December 25, 2026 (local time).

## Executive summary
The analyst performed five guided, hands-on investigations across DNS, TCP, TLS, HTTP, ICMP and simulated reconnaissance. A Wireshark screenshot confirms six SYN packets targeting six distinct ports over 0.532230 seconds, all on localhost. The learner also reported six RST packets. This pattern is consistent with the controlled connection test, not evidence of a real attack.

## Scope and methods
- Wireshark on macOS with the active interface for own-device DNS/TLS and `lo0` for local HTTP, ICMP and the connection simulation.
- Terminal, `dig`, `curl`, `ping`, Python standard library.
- No external targets were scanned; the simulation script targets only 127.0.0.1 ports 8100–8105.
- Independent capture files have separate frame numbering. Findings are based on learner-reported frame inspection and a screenshot that corroborates the reconnaissance SYN observations, not independently reprocessed raw captures.

## Evidence summary
| Capture | Key evidence | Interpretation |
|---|---|---|
| DNS baseline | Frames 55/56, UDP 65308 to 53 and response; A record 104.20.23.154; 5.333 ms | Consistent with DNS resolution |
| TCP/TLS | Frames 132–134: SYN, SYN-ACK, ACK; remote 140.82.114.6 | Connection establishment |
| TCP/TLS | Frames 135/136: Client Hello SNI api.github.com, Server Hello TLS 1.2, cipher TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256; frame 146 application data | Identified background GitHub connection rather than assuming the intended test destination |
| HTTP/ICMP | Frames 5/9: GET and 200 OK with readable test content; frames 15/16: Echo Request and Echo Reply | Plaintext HTTP and local reachability |
| Reconnaissance simulation | Six SYN packets (frames 1, 3, 5, 7, 9, 11), destination ports 8100–8105, 0.532230 seconds; six RST packets (learner-reported); both endpoints 127.0.0.1 | Multiple local connection attempts; aggregate pattern consistent with connection rejection |

## Screenshot evidence

![Wireshark SYN packet evidence](../screenshots/loopback-reconnaissance.webp)

The screenshot shows six displayed SYN frames out of twelve captured packets. It confirms the six distinct destination ports and interval; the remaining six packets are not visible under the selected filter.

## Detection and triage
Capture filter: `tcp portrange 8100-8105` on loopback. Initial connection attempts: `tcp.flags.syn == 1 && tcp.flags.ack == 0`. Reset responses: `tcp.flags.reset == 1`. An analyst could use a short time window grouped by source and destination, then count distinct destination ports and correlate responses with attempted connections. Thresholds require a baseline and tuning; six ports is a training observation, not a production rule threshold. This is vertical port scanning-like behavior (one target, several ports), not horizontal scanning across hosts.

## Disposition and limitations
- Expected authorized activity; no incident escalation, blocking or remediation was necessary in this simulation.
- In a real environment, confirm scope against asset inventory, approved scanning schedules and endpoint/network logs; investigate process ownership and repeated attempts before considering containment.
- A port scan pattern or TCP reset alone does not establish malicious intent. Individual SYN-to-RST pairing was not recorded; first-to-last SYN timing is verified from the screenshot.
- DNS transaction ID/response code and full TLS certificate validation or connection closure were not separately verified.
- No raw capture files, credentials, MAC addresses or private live network identifiers are published. The provided screenshot displays only controlled loopback traffic.

## Lessons learned
Direction matters when interpreting source/destination ports; DNS answers differ from IP headers; SYN-only filters hide the final TCP ACK; SNI can differentiate concurrent application traffic; plaintext and encrypted payloads have different visibility; scan-like behavior must be evaluated in context.

## Reproduction
Use the commands and display filters in the [project README](../README.md). The [localhost connection test](../scripts/loopback_recon_test.py) reproduces the bounded simulation without external network targets.
