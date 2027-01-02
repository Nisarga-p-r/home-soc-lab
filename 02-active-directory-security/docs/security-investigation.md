# Security investigation — account lifecycle audit trail

## Scenario

The lab simulated ordinary help desk requests: reset HR employee Sarah Miller's password, temporarily disable Finance employee James Wilson's account, then restore that account. The operator investigated the Windows Security log on DC01 to correlate administrative activity with the simulated tickets.

## Collection

Event Viewer > Windows Logs > Security > Filter Current Log:
```
4720,4722,4724,4725,4727,4728
```
The selected IDs cover account creation, enablement, password reset attempts, disablement, global group creation and global group membership additions. The investigation recorded Subject (actor), Target Account, time and audit result where visible.

## Findings

| Time (server, Dec 28) | Event | Actor | Target | Finding |
|---|---|---|---|---|
| 16:07:45 | 4724 | labadmin | edavis | Audit Success; Emily reset, context unconfirmed |
| 17:07:45 | 4724 | labadmin | smiller | Audit Success; consistent with Sarah's simulated reset |
| 17:10:45 | 4725 | Not reported | jwilson | Disable operation, as identified in investigation |
| 17:11:13 | 4722 | Not reported | jwilson | Enable operation, as identified in investigation |

The James event IDs are assigned from the sequence of the investigation; the interval between reported timestamps is 28 seconds. This is consistent with a temporary suspension/restoration test. It is not proof that any pre-existing session was terminated.

The first 4724 event initially appeared relevant, but the target was Emily, not Sarah. Comparing target identity was essential to finding the correct event. The Emily event may relate to account provisioning, but no conclusion is drawn without further context.

## SOC triage notes

Audit Success means an operation succeeded, not that it was authorized. In a real environment, correlate each event with an approved ticket, administrator identity, source system, other logon events, account history and time window. Unapproved resets of sensitive accounts and unusual changes to privileged groups merit investigation. The lab used fictional accounts and simulated tickets only.

## References

- [Microsoft: Event 4724](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-4724)
- [Microsoft: Event 4725](https://learn.microsoft.com/windows/security/threat-protection/auditing/event-4725)
- [Microsoft: Advanced audit policy](https://learn.microsoft.com/windows-server/identity/ad-ds/plan/security-best-practices/advanced-audit-policy-configuration)
- [Recorded event fields](../evidence/outputs/security-events.csv)
