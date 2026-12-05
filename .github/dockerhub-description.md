# Covenant

Turn HTTP APIs, Redis data, TLS certificates and file checks into Prometheus metrics using YAML.

**Current candidate: @VERSION@.** The stable 1.0 destination-policy review remains scheduled for 6 December 2026.

```sh
docker pull decryptus/covenant:@VERSION@
docker run --rm decryptus/covenant:@VERSION@ --help
```

[Configuration and installation](https://github.com/decryptus/covenant/blob/master/README.md) · [Compose example](https://github.com/decryptus/covenant/blob/master/examples/quickstart/compose.yml) · [Release notes](https://github.com/decryptus/covenant/releases/tag/v@VERSION@)

Mount your configuration read-only, bind the exporter only on the intended interface, and configure explicit destination policies before the stable upgrade. The candidate uses Python 3.13 and jq.py; the configuration filter retains the name `pyjq`. Read the release notes for compiled-object and remote-input differences.

## Français

Covenant transforme les données d’API HTTP, Redis, certificats TLS et fichiers en métriques Prometheus à partir d’une configuration YAML.

La version **@VERSION@ est une candidate**. L’examen de la stable reste prévu le 6 décembre 2026. L’image utilise Python 3.13 et jq.py ; le filtre de configuration conserve le nom `pyjq`. Consulter les notes de version et définir les destinations autorisées avant la migration vers la stable.

[Source and GPL license](https://github.com/decryptus/covenant)
