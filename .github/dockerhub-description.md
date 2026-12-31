# Covenant

Turn HTTP APIs, Redis data, TLS certificates and file checks into Prometheus metrics using YAML.

**Current stable release: @VERSION@.**

```sh
docker pull decryptus/covenant:@VERSION@
docker run --rm decryptus/covenant:@VERSION@ covenant --help
```

[Configuration and installation](https://github.com/decryptus/covenant/blob/master/README.md) · [Compose example](https://github.com/decryptus/covenant/blob/master/examples/quickstart/compose.yml) · [Release notes](https://github.com/decryptus/covenant/releases/tag/v@VERSION@)

Mount your configuration read-only, bind the exporter only on the intended interface, and configure explicit destination policies before upgrading. Stable 1.0 rejects caller-selected HTTP, Redis and TLS destinations unless the endpoint has an explicit allow policy. The image uses Python 3.13 and jq.py; the configuration filter retains the name `pyjq`.

## Français

Covenant transforme les données d’API HTTP, Redis, certificats TLS et fichiers en métriques Prometheus à partir d’une configuration YAML.

La version stable actuelle est **@VERSION@**. Covenant 1.0 refuse les destinations HTTP, Redis et TLS choisies par l’appelant sans politique d’autorisation explicite. L’image utilise Python 3.13 et jq.py ; le filtre de configuration conserve le nom `pyjq`. Consulter les notes de version et définir les destinations autorisées avant la mise à niveau.

[Source and GPL license](https://github.com/decryptus/covenant)
