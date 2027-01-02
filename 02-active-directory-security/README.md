# Azure Active Directory & Security Lab

**Hands-on identity administration, cloud networking, endpoint policy and security auditing | December 26–30, 2026**

This lab models a small fictional enterprise on Microsoft Azure. Two private Windows Server 2025 virtual machines form an Active Directory environment with centralized identity management, DNS, department-level policy and role-based file access. It was built and tested as a personal learning project, not a production deployment.

## Architecture

```mermaid
flowchart LR
    M["MacBook / browser"] -->|"HTTPS"| B["Azure Bastion Developer"]
    subgraph V["East US 2 • vnet-ad-lab-eastus2 • 10.0.0.0/16"]
      subgraph S["default subnet • 10.0.0.0/24"]
        D["DC01 • 10.0.0.4 (static)<br/>AD DS / DNS / Kerberos"]
        C["CLIENT01 • 10.0.0.5<br/>Windows domain member"]
        C <-->|"DNS / LDAP / Kerberos / Group Policy"| D
      end
    end
    B -->|"Private RDP"| D
    B -->|"Private RDP"| C
```

| Component | Configuration |
|---|---|
| Resource group | rg-ad-security-lab |
| Domain / NetBIOS | corp.example.test / CORP |
| DC01 | Windows Server 2025 Datacenter: Azure Edition; Standard_F2as_v6, 2 vCPU / 8 GiB |
| CLIENT01 | Windows Server 2025 domain member; Standard_D2ls_v5, 2 vCPU / 4 GiB |
| Network | 10.0.0.0/16 VNet; 10.0.0.0/24 subnet; no VM public IPs |
| Secure administration | Bastion Developer; static private IP for DC01 |
| Lifecycle | Both VMs stopped/deallocated after testing (operator confirmation) |

## Results

| Test | Outcome | Evidence |
|---|---|---|
| AD DS and DNS | Installed; domain, GC and four essential services verified | [Dashboard](evidence/screenshots/ad-ds-dns-dashboard.webp), [PowerShell transcript](evidence/outputs/domain-verification.txt) |
| DNS and service discovery | CLIENT01 resolves domain to 10.0.0.4; LDAP SRV port 389 | [Screenshot](evidence/screenshots/client-dns-discovery.webp) |
| Domain membership | PartOfDomain and secure channel both reported True | [Join troubleshooting](evidence/screenshots/domain-already-joined.webp), [validation notes](evidence/validation.md) |
| Identity administration | 7 custom OUs, 4 fictional employees, 4 role groups | [Directory structure and commands](docs/implementation.md) |
| Security auditing | 4724 password reset; 4725 disable; 4722 enable | [Audit investigation](docs/security-investigation.md), [event observations](evidence/outputs/security-events.csv) |
| Group Policy | Finance restriction applied to James; Alex could open Control Panel | [Validation notes](evidence/validation.md) |
| NTFS access control | Finance user allowed; IT user denied | [Validation notes](evidence/validation.md) |
| Cloud troubleshooting | SKU constraints investigated via Azure CLI; viable VM recommendation used | [Troubleshooting](docs/troubleshooting.md), [CLI output](evidence/outputs/azure-sku-query.txt) |

## Evidence highlights

**Installed server roles.** AD DS and DNS appear in Server Manager. The local server also displayed seven service alerts; this is not a clean bill of health for every Windows service.

![AD DS and DNS installed](evidence/screenshots/ad-ds-dns-dashboard.webp)

**Client DNS discovery.** CLIENT01 used DC01 as its resolver and found the LDAP SRV record.

![Client network and DNS evidence](evidence/screenshots/client-dns-discovery.webp)

**Domain join troubleshooting.** Re-running Add-Computer returned AddComputerToSameDomain; subsequent operator-run checks confirmed membership and the secure channel.

![Computer already in domain](evidence/screenshots/domain-already-joined.webp)

## Technical documentation

- [Implementation runbook](docs/implementation.md) — setup, identities, policy and ACL procedures.
- [Security investigation report](docs/security-investigation.md) — simulated help desk tickets, event correlation and findings.
- [Troubleshooting log](docs/troubleshooting.md) — regional/SKU restrictions, role reboot, DNS and Bastion.
- [Evidence and validation register](evidence/validation.md) — distinguishes captured screenshots, pasted output and operator-confirmed tests.

## Scope and security

The lab uses fictional accounts and a reserved test-domain name. No passwords, Azure subscription IDs, live session URLs, personal email addresses or real business documents are included. Screenshots are cropped/redacted copies of the actual supplied captures, not simulated images. Some tests were recorded from operator confirmations rather than screenshots to conserve local storage. No claim is made that this single-DC training design provides production availability, complete endpoint hardening or a fully deployed SIEM.

## Skills demonstrated

Azure virtual networking, Windows Server administration, AD DS, DNS/SRV discovery, PowerShell, organizational units, group membership, account lifecycle, Group Policy, NTFS ACLs, Windows Security event investigation and systematic troubleshooting.
