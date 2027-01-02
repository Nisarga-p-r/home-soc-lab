# Implementation runbook

This is a reproducible record of the lab's configuration and commands used or instructed during the exercises. It is not an unattended production deployment script. Run only in an authorized, isolated lab. Replace passwords interactively; no credentials are stored here.

## 1. Azure infrastructure

- Subscription: Azure free trial, $200 initial credits; trial expiration displayed January 25, 2027.
- Resource group `rg-ad-security-lab`, final resource region East US 2.
- VNet `vnet-ad-lab-eastus2`: 10.0.0.0/16, subnet `default` 10.0.0.0/24.
- DC01 Windows Server 2025 Datacenter Azure Edition, Standard_F2as_v6, Standard SSD LRS, on-demand, no public IP, no public inbound ports, auto-shutdown 23:30 Eastern.
- CLIENT01 Windows Server 2025 member server, Standard_D2ls_v5, same private network, no public IP.
- Connect through Bastion Developer; do not deploy the paid default Standard Bastion.
- Reserve DC01's existing private IP 10.0.0.4 at the Azure NIC's ipconfig1 (Static); leave guest DHCP IP settings intact.

## 2. AD DS and DNS

Server Manager > Manage > Add Roles and Features > Role-based or feature-based > DC01 > Active Directory Domain Services > Add Features > Install. Restart if pending. Notification flag > Promote this server to a domain controller > Add a new forest.

| Setting | Value |
|---|---|
| Root domain | corp.example.test |
| NetBIOS | CORP |
| Domain functional level | Windows Server 2025 (verified) |
| DNS Server / Global Catalog | Enabled |
| DSRM | Separate strong password; never publish |
| Database/log/SYSVOL paths | Default |

Complete prerequisite check and install. Reconnect after reboot with domain admin account.

```powershell
whoami
Get-ADDomain | Select-Object DNSRoot, NetBIOSName, DomainMode
Get-ADDomainController -Filter * | Select-Object HostName, IPv4Address, IsGlobalCatalog
Get-Service NTDS,DNS,Netlogon,KDC
```

## 3. Directory structure

```text
corp.example.test
└── Company
    ├── IT           Alex Morgan (amorgan)
    ├── HR           Sarah Miller (smiller)
    ├── Finance      James Wilson (jwilson)
    ├── Security     Emily Davis (edavis)
    ├── Groups       SG-IT, SG-HR, SG-Finance, SG-Security
    └── Workstations CLIENT01
```

```powershell
New-ADOrganizationalUnit -Name "Company" -Path "DC=corp,DC=example,DC=test" -ProtectedFromAccidentalDeletion $true
$departments = "IT","HR","Finance","Security","Groups","Workstations"
foreach ($dept in $departments) {
    New-ADOrganizationalUnit -Name $dept -Path "OU=Company,DC=corp,DC=example,DC=test" -ProtectedFromAccidentalDeletion $true
}
Get-ADOrganizationalUnit -Filter * | Select-Object Name, DistinguishedName
```

ADUC shortcut: `dsa.msc`. Create four fictional user accounts via New > User, unique temporary passwords and require change at next login. If an account is placed in the wrong OU, right-click > Move; this preserves the account and group memberships.

```powershell
Get-ADUser -Filter * -SearchBase "OU=Company,DC=corp,DC=example,DC=test" | Select-Object Name, SamAccountName, Enabled
$groups = "SG-IT","SG-HR","SG-Finance","SG-Security"
foreach ($group in $groups) {
    New-ADGroup -Name $group -GroupScope Global -GroupCategory Security -Path "OU=Groups,OU=Company,DC=corp,DC=example,DC=test"
}
Add-ADGroupMember -Identity "SG-IT" -Members "amorgan"
Add-ADGroupMember -Identity "SG-HR" -Members "smiller"
Add-ADGroupMember -Identity "SG-Finance" -Members "jwilson"
Add-ADGroupMember -Identity "SG-Security" -Members "edavis"
foreach ($group in $groups) {
    Write-Host "$group"
    Get-ADGroupMember -Identity $group | Select-Object Name, SamAccountName
}
```

## 4. Account lifecycle

ADUC > HR > Sarah Miller > Reset Password; unique temporary password, change at next logon. For James:

```powershell
Disable-ADAccount -Identity "jwilson"
Get-ADUser -Identity "jwilson" | Select-Object Name, Enabled
Enable-ADAccount -Identity "jwilson"
Get-ADUser -Identity "jwilson" | Select-Object Name, Enabled
```

Review Security logs with `eventvwr.msc`. See [investigation](security-investigation.md).

## 5. Targeted Group Policy

Open `gpmc.msc`. Forest > Domains > corp.example.test > Company > Finance > Create a GPO in this domain, and Link it here > `GPO-Finance-Restrictions`. Edit: User Configuration > Policies > Administrative Templates > Control Panel > Prohibit access to Control Panel and PC settings > Enabled.

User policy is linked to the Finance OU, not the entire domain. Scope is distinct from permissions assigned to a security group.

## 6. Domain member and DNS

Set CLIENT01 NIC DNS servers to Custom: 10.0.0.4 in Azure. Restart. Verify:

```powershell
ipconfig /all
nslookup corp.example.test
nslookup -type=SRV _ldap._tcp.dc._msdcs.corp.example.test
```

From elevated PowerShell on CLIENT01:

```powershell
Add-Computer -DomainName "corp.example.test" -Credential (Get-Credential) -OUPath "OU=Workstations,OU=Company,DC=corp,DC=example,DC=test" -Restart -Verbose
Get-CimInstance Win32_ComputerSystem | Select-Object Name, Domain, PartOfDomain
Test-ComputerSecureChannel -Verbose
```

Use domain administrator credentials only for authorized administration. Run the last two commands after reboot.

## 7. Authentication and GPO test

On CLIENT01 only, add the two lab test users to the local Remote Desktop Users group:
```powershell
Add-LocalGroupMember -Group "Remote Desktop Users" -Member "CORP\jwilson","CORP\amorgan"
Get-LocalGroupMember -Group "Remote Desktop Users"
```

Reset unique test passwords on DC01 and temporarily clear change-at-next-logon requirement for these two test accounts to allow remote login. Test each identity on CLIENT01:
```powershell
whoami
gpresult /r
control.exe
```
James restricted, Alex allowed (operator reported). If needed, refresh policy via gpupdate /force and sign out/in. Full gpresult output not retained.

## 8. NTFS permissions

On CLIENT01 as administrator, create a test folder and a fictional document; only apply the ACL changes to this new folder.

```powershell
New-Item -Path "C:\Finance-Confidential" -ItemType Directory
Set-Content -Path "C:\Finance-Confidential\report.txt" -Value "Confidential Finance Department Report - Authorized Personnel Only"
icacls "C:\Finance-Confidential" /grant:r "BUILTIN\Administrators:(OI)(CI)F" "NT AUTHORITY\SYSTEM:(OI)(CI)F" "CORP\SG-Finance:(OI)(CI)RX"
icacls "C:\Finance-Confidential" /inheritance:r
icacls "C:\Finance-Confidential"
```

Test as each ordinary domain user:
```powershell
Get-Content "C:\Finance-Confidential\report.txt"
```
James allowed, Alex denied; operator confirmed both.

## 9. Shutdown and cleanup

Remove temporary remote access on CLIENT01 when no further user testing is needed:
```powershell
Remove-LocalGroupMember -Group "Remote Desktop Users" -Member "CORP\jwilson","CORP\amorgan"
```
This cleanup was instructed; completion was not separately confirmed. Restore normal test-account password-change policy when appropriate. Both VMs were confirmed stopped/deallocated in Azure. Disks may still incur costs. Delete lab resources when no longer needed.

## References

- [AD DS installation](https://learn.microsoft.com/windows-server/identity/ad-ds/deploy/install-active-directory-domain-services--level-100-)
- [Azure static private IP](https://learn.microsoft.com/azure/virtual-network/ip-services/virtual-networks-static-private-ip)
- [Bastion deployment](https://learn.microsoft.com/azure/bastion/quickstart-host-portal)
- [Add-Computer](https://learn.microsoft.com/powershell/module/microsoft.powershell.management/add-computer)
- [Test-ComputerSecureChannel](https://learn.microsoft.com/powershell/module/microsoft.powershell.management/test-computersecurechannel)
