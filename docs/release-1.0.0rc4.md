# Covenant 1.0.0rc4

This release candidate replaces the unmaintained pyjq engine with jq.py on
Python 3.9 and newer. The configuration filter remains named `pyjq`; variables,
first/all/one results and empty-result defaults retain their documented behavior.
Older interpreters retain pyjq 2.6.0. The Docker image uses Python 3.13 on Debian
trixie and no longer builds pyjq from source.

Review the [jq filter contract](../README.md#jq-expressions-pyjq-filter) before
upgrading: jq.py rejects `url`, `opener` and `library_paths`; `compile` returns a
native jq.py program. Pass previously collected JSON into the filter.

Install explicitly with `pip install covenant==1.0.0rc4` or
`decryptus/covenant:1.0.0rc4`. No existing version or stable image is replaced.
The destination-policy warnings and existing defaults remain in effect. The
[1.0 migration plan](release-plan-1.0.md) still schedules stable review for
6 December 2026, subject to qualification and migration feedback.

## Français

Cette candidate remplace pyjq par jq.py sur Python 3.9 et plus récent et passe
l’image Docker à Python 3.13 sur Debian trixie. Le filtre de configuration garde
le nom `pyjq`, ses variables et les résultats documentés de `first`, `all` et
`one`. Les anciens interpréteurs conservent pyjq 2.6.0.

Avec jq.py, les options `url`, `opener` et `library_paths` sont refusées ;
`compile` renvoie un programme natif jq.py. Fournir au filtre le JSON déjà
collecté. Les avertissements de migration et les politiques de destination
restent inchangés. L’examen de la stable reste prévu le 6 décembre 2026.
