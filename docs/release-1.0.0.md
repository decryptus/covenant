# Covenant 1.0.0

Covenant 1.0 closes the implicit dynamic-destination behavior announced by the
release candidates. A caller-selected HTTP, Redis or TLS destination is rejected
before network I/O unless the endpoint has a nonempty `allowed_targets` or
`import_allowed_targets` policy. A policy containing `'*'` explicitly keeps
unrestricted selection, while local and imported exclusions still take priority.
Fixed administrator-configured URLs and URIs continue to take precedence.

Before upgrading from rc4 or an older release, review the
[migration guide](https://github.com/decryptus/covenant/blob/v1.0.0/docs/migration-1.0.md).
A deny-only policy now denies every dynamic
destination unless it is paired with `allowed_targets: ['*']`. Credential
forwarding remains controlled separately and never grants network permission.

At startup, `COVENANT_DYNAMIC_TARGETS_DISABLED` identifies enabled dynamic
endpoints with no effective allow rules. A rejected collection logs
`COVENANT_DESTINATION_DENIED`. Both messages explain the remedy without exposing
the caller URL, credentials or arbitrary exception contents.

The stable image uses Python 3.13 on Debian trixie and jq.py on Python 3.9 and
newer. The configuration filter remains named `pyjq`; review the rc4 notes for
the compiled-object and remote-input differences. Install with
`pip install covenant==1.0.0` or `docker pull decryptus/covenant:1.0.0`.

## Français

Covenant 1.0 refuse avant toute connexion réseau les destinations HTTP, Redis ou
TLS choisies par l’appelant si l’endpoint ne possède pas de politique
`allowed_targets` ou `import_allowed_targets` non vide. Les URL et URI fixes
configurées par l’administrateur restent prioritaires. La valeur explicite
`allowed_targets: ['*']` conserve le comportement libre historique, avec priorité
aux exclusions locales et importées.

Avant la mise à niveau depuis rc4 ou une version antérieure, consulter le
[guide de migration](https://github.com/decryptus/covenant/blob/v1.0.0/docs/migration-1.0.md).
Les codes
`COVENANT_DYNAMIC_TARGETS_DISABLED` et `COVENANT_DESTINATION_DENIED` expliquent
les refus sans journaliser l’URL fournie par l’appelant ni les identifiants.
