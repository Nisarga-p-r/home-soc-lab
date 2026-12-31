# Troubleshooting log

| Problem | Investigation | Resolution / outcome |
|---|---|---|
| Bastion Developer not supported in initial East US region | Checked regional SKU support | Recreated VNet in East US 2; original network removed per operator confirmation |
| VM size NotAvailableForSubscription | Tested East US, East US 2 and Central US in creation form; examined quota page; ran read-only Azure CLI SKU query | Adopted Azure's recommended Standard_F2as_v6 for DC01; deployed successfully. CLIENT01 used Standard_D2ls_v5. |
| Portal recommendation altered settings | Reviewed cost, disk, networking and shutdown settings before creation | Selected existing VNet, no public IP, Standard SSD, auto-shutdown |
| Browser blocked Bastion popup | Checked Chrome popup permission | Allowed portal popups; connection confirmed |
| AD promotion prerequisite failed | Error indicated role change in progress or restart needed | Restarted server, re-ran prerequisite checks, promoted successfully |
| ADUC OU option not found | Used Active Directory PowerShell module instead | Created Company and six child OUs; confirmed visible in ADUC |
| Two users placed in IT | Moved their directory objects rather than deleting/recreating accounts | Sarah moved to HR; James moved to Finance |
| Domain join returned AddComputerToSameDomain | Error stated CLIENT01 already in requested domain; performed independent checks | PartOfDomain and Test-ComputerSecureChannel both reported True |
| Bastion internal server error while requesting session | Checked VM status, local vs domain login, closed sessions and tried fresh browser session | Connection later restored; exact root cause not established |
| Password change required / remote access testing | Granted two ordinary lab users membership in Remote Desktop Users on CLIENT01, temporarily reset passwords for test | Domain user sessions later confirmed; no domain admin membership granted to ordinary users |

## CLI evidence

```bash
az vm list-skus --location eastus2 --resource-type virtualMachines --query "[?length(restrictions)==\`0\`].name" --output table
```

[Original output](../evidence/outputs/azure-sku-query.txt). No reported SKU restrictions does not guarantee capacity, feature compatibility or deployability.

[Quota portal screenshot](../evidence/screenshots/quota-investigation.webp) is included for context; visible quota rows are for another region, not East US 2.

## Design lessons

- Regional service availability matters before deployment.
- Validate the final Review + create summary after accepting recommendations.
- Keep the domain controller private and use secure remote access rather than public RDP.
- Server reboot requirements and repeat operations can look like failures; inspect the exact error text before recreating resources.
- Azure free trial credits are time limited; stop/deallocate VM compute while idle and monitor remaining storage charges.
