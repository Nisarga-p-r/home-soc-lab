# Evidence and validation register

Dates are December 26–30, 2026. Event timestamps are exactly as reported from the server UI; no timezone conversion was made.

| Evidence | Source type | Supported observation |
|---|---|---|
| [Quota investigation](screenshots/quota-investigation.webp) | Actual screenshot, cropped | Compute quota page with all regions selected; visible rows are Australia Central, not proof of East US 2 quota. |
| [Azure CLI SKU query](outputs/azure-sku-query.txt) | Original pasted terminal output, shell prompt omitted | Numerous East US 2 VM SKUs without reported restrictions; does not guarantee deployment quota/capacity. |
| [Server Manager](screenshots/ad-ds-dns-dashboard.webp) | Actual screenshot, cropped | AD DS and DNS roles installed; seven Local Server service alerts also present. |
| [PowerShell domain verification](outputs/domain-verification.txt) | Operator-pasted output | CORP identity, domain mode, controller address, GC, NTDS/DNS/Netlogon/KDC running. |
| [CLIENT01 DNS](screenshots/client-dns-discovery.webp) | Actual screenshot, cropped/redacted | 10.0.0.5, subnet mask 255.255.255.0, gateway 10.0.0.1, DNS 10.0.0.4; successful domain lookup and SRV port 389. Target hostname is below the visible capture. |
| [Existing domain membership](screenshots/domain-already-joined.webp) | Actual screenshot, cropped | Add-Computer reports CLIENT01 already in corp.example.test. |
| [Security event observations](outputs/security-events.csv) | Operator transcribed fields | Two successful 4724 events, disable/enable event timestamps (IDs mapped from investigation order). Not a raw EVTX export. |

## Functional test record

| Test | Reported result | Evidence type |
|---|---|---|
| Create Company + IT, HR, Finance, Security, Groups, Workstations OUs | Visible in ADUC | Operator confirmation |
| Four employee accounts and departmental transfers | Completed | Operator confirmation |
| Four security group memberships | Matched expected accounts | Operator confirmation |
| Help desk password reset, disable and enable | Completed; supporting event observations above | Operator confirmation + transcribed audit fields |
| Domain membership and secure channel | True / True | Operator confirmation of command results, supported by join screenshot |
| Finance GPO | Configured; James restriction confirmed in discussion | Operator confirmation; full gpresult not captured |
| Alex Control Panel | Accessible | Operator confirmation |
| James reads Finance report | Access allowed | Operator confirmation |
| Alex reads same report | Access denied | Operator confirmation |
| Deallocate DC01 and CLIENT01 | Both stopped | Operator confirmation |

The two VM credentials, DSRM password, personal email, browser session URLs, MAC and DHCP identifiers are excluded. Images were cropped and the client DHCP identifier lines covered before publication; substantive command results were not altered. The screenshot originals remain private. No new screenshots or synthetic command output were created. The remote-login group cleanup was instructed but not independently confirmed; verify before reusing the lab. Full domain health diagnostics, explicit gpresult export, raw EVTX export and ACL export are future evidence improvements.
