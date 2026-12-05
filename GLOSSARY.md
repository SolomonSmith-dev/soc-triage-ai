# SOC Triage AI

SOC Triage AI judges a security alert from a fixed threat-intel corpus and either returns a triage or refuses. This glossary names those judgments and the evals that score them.

## Language

### Triage

**Alert**:
Text that describes a possible security event and is handed to the system for a judgment.
_Avoid_: Ticket, prompt, log

**Observable**:
A concrete indicator taken from an alert, such as an address, a hash, a process, a hostname or a user name.
_Avoid_: Entity, indicator (alone)

**Triage**:
The structured judgment on one alert: severity, confidence, techniques, summary, recommended actions, and whether to escalate.
_Avoid_: Analysis, classification, report

**Case**:
The saved envelope of one triage, including its observables, its evidence and its uncertainty mode.
_Avoid_: Incident, ticket

**Refusal**:
The fail-closed triage the system returns when it will not judge the alert.
_Avoid_: Error, hallucination, abstention

**Escalation**:
The decision that a person must review the case.
_Avoid_: Page, alert (the noun), severity

**Uncertainty mode**:
The stated limit of a triage: actionable, needs more context, insufficient evidence, or out of scope.
_Avoid_: Confidence, status

**Technique**:
An ATT&CK technique a triage names.
_Avoid_: Tactic, signature, CVE

### Evidence

**Corpus**:
The set of threat-intel documents retrieval is allowed to use.
_Avoid_: Knowledge base, vector store

**Evidence**:
A corpus passage retrieval returned for an alert. A triage may mark a passage as cited.
_Avoid_: Chunk, context, source

### Evals

**Harness case**:
A labeled alert used to score the system.
_Avoid_: Test, example, sample

**Cassette**:
The saved model reply for one harness case, used to replay that case without a new model call.
_Avoid_: Recording, cache, fixture
