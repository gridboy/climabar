# Clim

Pilotez votre climatisation Gree depuis la barre de menus de votre Mac, par le réseau local et sans compte.

*macOS menu bar app to control a Gree air conditioner over the local network. The interface is in French.*

Le menu affiche la température ambiante. Vous y réglez :

- la marche et l'arrêt
- le mode : Auto, Froid, Déshumidification, Ventilation, Chauffage
- la consigne, de 16 à 30 °C
- la vitesse de ventilation : Auto, ou de 1 à 5

## Installation

Il vous faut macOS 13 ou plus récent, les outils Xcode (`xcode-select --install`) et [uv](https://docs.astral.sh/uv/).

```sh
make
open build/Clim.app
```

1. Relevez l'adresse IP de la clim dans l'interface de votre box. Réservez-la, sinon la box peut en attribuer une autre.
2. Dans le menu de l'appli, ouvrez « Adresse IP… » et saisissez-la.
3. Autorisez l'accès au réseau local si macOS vous le demande.

uv télécharge Python et la bibliothèque `greeclimate` au premier relevé. Il vous faut Internet à ce moment-là.

Pour garder l'appli, glissez `build/Clim.app` dans votre dossier Applications.

## Dépannage

Si le menu affiche « La clim ne répond pas », lancez la commande de lecture de la section Développement. Si elle marche dans le terminal, autorisez Clim dans Réglages Système > Confidentialité et sécurité > Réseau local, puis cliquez sur « Actualiser ».

## Limites

- J'ai testé l'appli sur une seule clim Gree (module Wi-Fi V3.4.M). D'autres marques utilisent le même protocole, sans garantie ici.
- Le menu de consigne suppose une clim réglée en °C.
- L'appli pilote une seule clim.

## Développement

| Fichier | Rôle |
|---|---|
| `Sources/main.swift` | Menu et lancement du script |
| `Sources/clim.py` | Dialogue avec la clim |
| `tests/test_clim.py` | Tests sur une fausse clim |

`make test` lance les tests. Vous pouvez aussi vous passer de l'appli :

```sh
uv run --script Sources/clim.py 192.168.1.50            # lire l'état
uv run --script Sources/clim.py 192.168.1.50 temp 22    # régler la consigne
```

## Licence

[GPL-3.0](LICENSE), comme la bibliothèque [greeclimate](https://github.com/cmroche/greeclimate) dont l'appli dépend.
