# Covenant 1.0 release plan

The 6 November review left one partial finding: implicit dynamic network
targets. Published candidates through 1.0.0rc4 preserve compatibility and add
endpoint-level warnings. The stable branch initializes an empty default allow
policy for every HTTP, Redis and TLS endpoint. Explicit local
and imported rules, wildcard opt-in, exclusion precedence, fixed destinations
and separate credential policies are preserved.

This changes Covenant's endpoint policy only and reuses its existing origin
matcher and YAML loader. DWho, HTTPdis and Sonicprobe need no new capability
or dependency change. The remaining review fixes were delivered through 0.0.83.

Stable code and documentation are prepared. Publication remains blocked until:

- Qualify the final artifact containing the implemented empty default policy;
  the previously published rc4 does not contain this behavior change.
- Verify omitted policies and deny-only policies reject before network I/O.
- Verify explicit local/imported allow lists, wildcard opt-in, exclusion
  precedence, fixed destinations and credential separation through config load.
- Record the exact final artifact qualification and migration feedback; the
  target date alone is not acceptance.
- Publish stable only after these checks and update the demo after qualification.

The live demo uses a fixed HTTP destination. Its 0.0.83 deployment was verified
with a fresh Prometheus sample and retained history. Evaluate the RC with
explicit installation commands before scheduling any live upgrade.
