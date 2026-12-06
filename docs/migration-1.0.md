# Migrating dynamic network targets to 1.0

Covenant 1.0.0rc1 through 1.0.0rc4 kept the 0.0.83 destination behavior and
warned once at startup for each HTTP, Redis or TLS endpoint with an enabled
dynamic target and no explicit allow policy. Stable 1.0.0 rejects those dynamic
destinations before network I/O. Fixed URLs and URIs still take precedence over
caller input.

| Endpoint configuration | Dynamic destinations in 1.0.0 |
| --- | --- |
| No allow policy, or an empty combined allow list | All rejected |
| Only `disallowed_targets` or `import_disallowed_targets` | All rejected |
| `allowed_targets` and/or `import_allowed_targets` | Only matching destinations, excluding blacklist matches |
| `allowed_targets: ['*']` | All destinations except blacklist matches (explicit legacy behavior) |

These options belong on each endpoint. No separate `legacy` boolean is needed.

## Declare the allowed destinations

Put the policy on the endpoint alongside `plugin`:

```yaml
endpoints:
  certificate:
    plugin: ssl
    allowed_targets: ['tls://example.com:443']
    import_probes: probes.d/secure-layer.yml
```

For HTTP use `http://` or `https://`, for Redis use `redis://` or `rediss://`.
TLS rules always use `tls://` and the socket destination's effective port.
Set `allowed_targets: []` to reject all caller-selected destinations.

Shared and local lists are combined at startup:

```yaml
endpoints:
  certificates:
    plugin: ssl
    import_allowed_targets: rules/tls-allowed.yml
    allowed_targets: ['tls://status.example.net:443']
    import_disallowed_targets: rules/tls-disallowed.yml
    disallowed_targets: ['tls://legacy.example.net:443']
    import_probes: probes.d/secure-layer.yml
```

Each imported file is a plain YAML list. Paths are relative to the main
configuration directory. Exact origins, single-label wildcards, hostname
regexes and literal IP CIDRs are supported. Exclusions take priority,
including on dynamic HTTP redirects. Restart Covenant after editing a policy.
An empty combined imported and local allow list blocks every dynamic destination.

## Explicitly retain legacy free target selection

If callers should choose any destination, declare `allowed_targets: ['*']`.
This grants network access from Covenant's host. Existing exclusions still
apply. A deny-only policy needs this explicit allow rule before upgrading to
stable 1.0.0, otherwise every dynamic destination will be rejected. For example:

```yaml
endpoints:
  certificates:
    plugin: ssl
    allowed_targets: ['*']
    import_disallowed_targets: rules/tls-disallowed.yml
    import_probes: probes.d/secure-layer.yml
```

Credential forwarding is controlled separately by `credential_targets`.
An approved credential destination also needs network permission under the
endpoint's `allowed_targets` policy.

## Understand policy logs

With the 1.0 policy, `COVENANT_DYNAMIC_TARGETS_DISABLED` warns once at startup
for each endpoint with enabled dynamic targets and an empty effective allow
list, including omitted, empty imported and deny-only policies. Fixed or
disabled targets do not trigger this warning.

`COVENANT_DESTINATION_DENIED` identifies the endpoint and target when a dynamic
HTTP, Redis or TLS destination is rejected, including HTTP redirects. The
message names the allow-list settings, explicit wildcard compatibility option
and exclusion precedence. Review the endpoint policy and restart after changing
it. These messages do not print the requested URL or credentials. Other network
errors remain redacted to their exception type.

## Validate the migration

Before upgrading from rc4 or an older release, review startup warnings naming
affected endpoints and declare their policies. With the stable default, check both
an approved destination and a destination outside the allow list, including a
blacklisted destination that otherwise matches the allow list. Rejected
collections use the endpoint's configured failure metrics. Keep those metrics
in your checks alongside Prometheus scrape availability.

The stable release logs `COVENANT_DYNAMIC_TARGETS_DISABLED` at startup for an
enabled dynamic endpoint with no effective allow rules, then logs
`COVENANT_DESTINATION_DENIED` when a collection is rejected. These diagnostics
name the endpoint and configured target without exposing the caller URL or
credentials.
