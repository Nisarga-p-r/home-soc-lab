# Cybersecurity Portfolio | Nisarga Padavapura Raju

Hands-on security labs and investigations spanning network analysis, identity security, detection engineering, automation and cloud security. Each completed project documents the environment, implementation, observed results, troubleshooting and supporting evidence.

## Completed projects

| Project | Focus | Evidence and deliverables |
|---|---|---|
| [01 — Network Traffic Analysis & Security Investigation](01-network-traffic-analysis/README.md) | DNS, TCP, TLS, HTTP/ICMP, Wireshark, controlled localhost reconnaissance | [Analyst report](01-network-traffic-analysis/reports/incident-report.md) · [Test script](01-network-traffic-analysis/scripts/loopback_recon_test.py) · [Packet evidence](01-network-traffic-analysis/screenshots/loopback-reconnaissance.webp) |
| [02 — Azure Active Directory & Security Lab](02-active-directory-security/README.md) | Azure networking, Windows Server, AD DS, DNS, Group Policy, NTFS, Windows event auditing | [Implementation runbook](02-active-directory-security/docs/implementation.md) · [Security investigation](02-active-directory-security/docs/security-investigation.md) · [Validation register](02-active-directory-security/evidence/validation.md) · [Troubleshooting](02-active-directory-security/docs/troubleshooting.md) |

### Selected technical findings

- **Network analysis:** identified DNS query/response and TCP handshake frames, distinguished the actual TLS SNI from the intended test request, and captured six initial SYN packets targeting six localhost ports over 0.532230 seconds.
- **Identity security:** deployed a private Azure domain controller and domain member, verified AD DS and DNS services, domain discovery and account-management audit events; tested department-scoped policy and file access with fictional accounts. The evidence register distinguishes recorded observations from operator-confirmed tests.

## Skills demonstrated

| Area | Technologies and methods |
|---|---|
| Network security | Wireshark, TCP/IP, DNS, TLS, HTTP, ICMP, packet analysis |
| Identity and endpoint security | Active Directory, Windows Server, role-based groups, Group Policy, NTFS access control |
| Cloud infrastructure | Azure virtual networking, private IPs, DNS, Bastion, VM administration |
| Security operations | Windows Security event investigation, evidence correlation, troubleshooting and incident reporting |
| Scripting and tooling | PowerShell, Terminal, Python (bounded localhost test), GitHub |

## Portfolio progress

**2 completed projects.** Upcoming work will add SIEM and detection engineering, Linux security, Python automation, application security, cloud security, forensics and an integrated capstone. Planned work is not presented as completed experience.

## Evidence and scope

These are personal, guided hands-on learning labs conducted in authorized environments; they are not production deployments or claims of professional incident response. Screenshots and transcribed outputs reflect actual observations. Tests without retained raw evidence are labeled accordingly in each project. Credentials, private live captures, personal identifiers and session URLs are excluded.
