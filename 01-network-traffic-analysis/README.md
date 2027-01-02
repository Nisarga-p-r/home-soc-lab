# Network Traffic Analysis & Security Investigation

**Status:** Completed — personal hands-on learning lab, not a production incident.

## Objective
Establish a network traffic baseline, inspect common protocols in Wireshark, investigate simulated suspicious traffic in a controlled local capture, and communicate evidence-based findings.

## Environment and tools
- Apple Silicon Mac (macOS), Wireshark, Terminal
- GitHub for sanitized investigation documentation
- Live experiments limited to the learner's own traffic on authorized networks; raw captures and device identifiers are not published.

## Investigation 01 — DNS baseline
A DNS A-record lookup for `example.com` was performed and inspected in Wireshark. The learner verified the request ports, response source port, and returned A record in the packet details.

| Field | Observation |
|---|---|
| Query frame | 55 |
| Response frame | 56 |
| Transport | UDP |
| Query source port | 65308 |
| Query destination port | 53 |
| Response source port | 53 |
| Response destination port | 65308 (previously reported) |
| Queried name | `example.com` |
| Observed DNS A record | `104.20.23.154` |
| Reported response time | 5.333 ms |

### Analysis
The client used an ephemeral UDP port to send its query to DNS port 53. The response originated from port 53 and returned to the client port. The A record was distinguished from the private destination address in the packet's IP header. The reported timing measures this particular exchange, not all DNS performance. DNS answers may vary over time and by resolver.

The exchange is consistent with normal DNS behavior. The transaction ID and response code were not separately recorded; this observation alone does not establish that a network is secure or that a security incident occurred.

## Investigation 02 — TCP connection establishment
The learner inspected a TCP stream in Wireshark and identified the three handshake frames. The capture was filtered to TCP port 443 traffic involving the learner's local IP.

| Field | Observed value |
|---|---|
| SYN frame | 132 |
| SYN-ACK frame | 133 |
| ACK frame | 134 |
| Client source port | 50751 |
| Server destination port | 443 |
| Remote IPv4 address | `140.82.114.6` |

### Analysis and troubleshooting
The initial display filter `tcp.flags.syn == 1` hid the final ACK. Following the TCP stream and filtering for client-to-server ACK packets allowed the learner to identify frame 134. The observed SYN, SYN-ACK and ACK sequence is consistent with a successful TCP connection establishment. The remote IP was verified in the IPv4 destination field; the subsequent TLS inspection identified the requested hostname as `api.github.com`. Port 443 alone does not establish that the stream contains HTTPS or identify its application.

## Investigation 03 — TLS handshake and application identification
The same observed TCP connection (stream 14, client port 50751, remote port 443) was inspected at the TLS layer. The Client Hello SNI was `api.github.com`, distinguishing this background GitHub traffic from the intended `example.com` experiment.

| Field | Observed value |
|---|---|
| TCP stream | 14 |
| Client Hello frame | 135 |
| Server Hello frame | 136 |
| Server name (SNI) | `api.github.com` |
| Server Hello version | TLS 1.2 (0x0303) |
| Selected cipher suite | `TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256` (0xc02b) |
| Compression | Null |
| Client Hello-to-Server response ACK timing | 11.655 ms (Wireshark TCP analysis) |
| TLS application data frame | 146 (identified using `tcp.stream eq 14 && tls.record.content_type == 23`) |

### Analysis
The Server Hello selects ECDHE for ephemeral key exchange, ECDSA for authentication, and AES-128-GCM for authenticated encryption; SHA-256 is used by the TLS 1.2 pseudorandom function. The observed SNI identifies the requested hostname, not proof of successful certificate validation. The learner subsequently identified TLS Application Data in frame 146 of TCP stream 14, consistent with protected application traffic after TLS negotiation. Wireshark labels the overall TCP conversation incomplete; full connection closure, certificate validation and all handshake steps were not independently verified. The presence of GitHub traffic in a port-443 capture illustrates why analysts correlate streams, endpoints, and application metadata rather than assuming all traffic belongs to a manually generated request. Live network device identifiers and raw packet captures are omitted from the portfolio.

## Investigation 04 — Controlled HTTP and ICMP traffic
A temporary Python HTTP server was configured to listen only on the local loopback address (127.0.0.1), port 8000. Traffic was generated with `curl http://127.0.0.1:8000/` and `ping -c 3 127.0.0.1`, and inspected on `lo0` in a separate capture.

| Field | Learner-reported observation |
|---|---|
| HTTP GET frame | 5 |
| HTTP response frame | 9 |
| HTTP status | 200 OK |
| Plaintext response | `ybersecurity Lab - HTTP Traffic Test` (reported with leading character omitted; intended content: `Cybersecurity Lab - HTTP Traffic Test`) |
| First ICMP Echo Request | 15 |
| First ICMP Echo Reply | 16 |

### Analysis
Following the HTTP TCP stream revealed readable application content because this local service did not use TLS. This contrasts with the protected TLS application traffic observed in Investigation 03. The ICMP request and reply demonstrate loopback reachability, not internet reachability or the health of an external system. The test service was bound to loopback to avoid exposing it on the local network. No credentials or sensitive payloads were used.

## Investigation 05 — Controlled vertical port reconnaissance

A bounded Python connection test targeted only localhost ports 8100–8105. Wireshark captured the traffic on `lo0` using `tcp portrange 8100-8105`.

| Observation | Value |
|---|---|
| Total captured packets visible in screenshot | 12 |
| Initial SYN packets | 6 |
| Distinct destination ports | 8100–8105 (6) |
| RST packets | 6 (learner-reported; not displayed in this screenshot) |
| Source and destination | 127.0.0.1 |
| First-to-last SYN elapsed time | 0.532230 s |

![Wireshark screenshot showing six SYN frames on localhost](screenshots/loopback-reconnaissance.webp)

*Figure 1. Learner-captured evidence: initial SYN frames 1, 3, 5, 7, 9 and 11, targeting six distinct ports. The display filter hides the remaining six frames; their RST classification is learner-reported.*

The pattern is consistent with vertical port scanning-like behavior. This was authorized and generated by the test script, not an actual attack. Pairwise matching of each SYN and RST was not separately validated.

## Reproduce the investigations

| Experiment | Traffic generation | Wireshark display filter |
|---|---|---|
| DNS | `dig example.com A` | `dns.qry.name == "example.com"` |
| TCP/TLS | `curl -4 --http1.1 -I https://example.com` | `tcp.flags.syn == 1`, then follow TCP stream; `tls` |
| HTTP | Local Python HTTP server on 127.0.0.1:8000 and `curl http://127.0.0.1:8000/` | `http` (on loopback) |
| ICMP | `ping -c 3 127.0.0.1` | `icmp` (on loopback) |
| Reconnaissance | `python3 scripts/loopback_recon_test.py` | `tcp.flags.syn == 1 && tcp.flags.ack == 0`, then `tcp.flags.reset == 1` (on loopback) |

For the local HTTP test, serve an empty temporary folder containing a harmless index.html with `python3 -m http.server 8000 --bind 127.0.0.1 --directory <temporary-directory>`. Stop the server after testing. For live captures, restrict traffic to the learner's own device and use authorized networks only. The observed TLS stream was GitHub background traffic, illustrating the importance of checking the actual SNI.

## Deliverables

- [Final analyst report](reports/incident-report.md)
- [Reproducible localhost-only test script](scripts/loopback_recon_test.py)
- [Wireshark evidence screenshot](screenshots/loopback-reconnaissance.webp)
- Sanitized observations above; raw captures excluded via .gitignore.

## Limitations

All five investigations were performed by the learner, with evidence reported in this repository. The reconnaissance screenshot corroborates the SYN count, destinations and timing; other observations are learner-reported, not independently reprocessed raw packet captures. No production security incident or professional incident-response experience is claimed.
