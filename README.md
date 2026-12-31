# ClimaBar

Pilotez votre climatisation Gree, Heiwa ou compatible depuis la barre de menus de votre Mac, par le réseau local et sans compte.

*macOS menu bar app to control Gree, Heiwa and compatible air conditioners (Wi-Fi module required) over the local network. The interface is in French.*

[Voir le site](https://gridboy.github.io/climabar/) ([English](https://gridboy.github.io/climabar/en/))

<img src="docs/menu.svg" width="640" alt="Illustration du menu de ClimaBar : ambiance 26 °C, clim en marche, consigne 24 °C, vitesse Auto, et le sous-menu Mode ouvert sur Froid.">

Le menu affiche la température ambiante. Vous y réglez :

- la marche et l'arrêt
- le mode : Auto, Froid, Déshumidification, Ventilation, Chauffage
- la consigne, de 16 à 30 °C
- la vitesse de ventilation : Auto, ou de 1 à 5

Après un réglage, l'appli relit l'état de la clim et vous prévient si elle l'a refusé. Elle refait un relevé quand vous ouvrez le menu, et toutes les cinq minutes.

## Climatisations compatibles

**Votre clim doit avoir un module Wi-Fi**, intégré ou ajouté en option, connecté au même réseau que votre Mac.

Gree fabrique des climatisations que d'autres marques vendent sous leur nom, dont Heiwa. Si la vôtre marche avec l'application mobile Gree+, elle a de bonnes chances de marcher ici. Home Assistant tient une [liste de marques compatibles](https://www.home-assistant.io/integrations/gree/) avec le même protocole.

Avec certains modules récents, vous devez passer par le cloud de Gree. L'appli ne peut pas les joindre.

## Installation

Il vous faut macOS 13 ou plus récent, les outils Xcode (`xcode-select --install`) et [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/gridboy/climabar.git
cd climabar
make
open build/ClimaBar.app
```

1. Relevez l'adresse IP de la clim dans l'interface de votre box. Réservez-la, sinon la box peut en attribuer une autre.
2. Dans le menu de l'appli, ouvrez « Adresse IP… » et saisissez-la.
3. Autorisez l'accès au réseau local quand macOS vous le demande, puis cliquez sur « Actualiser ».

Restez connecté à Internet pour le premier relevé : uv télécharge Python et la bibliothèque `greeclimate`.

Pour garder l'appli, glissez `build/ClimaBar.app` dans votre dossier Applications.

## Utilisation

Cliquez sur la température dans la barre de menus. ClimaBar relit la clim à l'ouverture du menu : attendez l'heure du relevé en bas, puis choisissez votre réglage.

- **Marche** allume ou éteint la clim. Une coche indique que la clim tourne.
- **Mode** change le mode sans envoyer d'ordre de marche. Pour allumer la clim, utilisez « Marche ».
- **Vitesse** coupe les fonctions Silence et Turbo de la clim, qui priment sur la vitesse choisie.
- **Actualiser** relance un relevé.

Pour ouvrir ClimaBar au démarrage du Mac, ajoutez l'appli dans Réglages Système > Général > Ouverture (« Ouverture et extensions » sur les macOS récents).

## Mise à jour

Quittez ClimaBar, puis lancez dans le dossier du projet :

```sh
git pull
make
open build/ClimaBar.app
```

Si vous avez glissé l'appli dans Applications, remplacez-la par la nouvelle. macOS peut vous redemander l'accès au réseau local. Le [journal des versions](CHANGELOG.md) liste les changements.

## Désinstallation

Quittez ClimaBar et supprimez l'appli, puis effacez l'adresse IP enregistrée :

```sh
defaults delete io.github.gridboy.climabar
```

uv garde Python et `greeclimate` dans son cache. Vos autres projets peuvent s'en servir.

## Dépannage

| Message | Solution |
|---|---|
| Renseignez l'adresse IP de la clim | Ouvrez « Adresse IP… » dans le menu. |
| Adresse IP invalide | Corrigez-la dans « Adresse IP… ». |
| Clim réglée en °F : consigne non gérée | Passez la clim en °C. |
| La clim ne répond pas | Vérifiez l'adresse IP et le Wi-Fi de la clim, puis faites le test ci-dessous. |
| uv introuvable | Installez uv dans `~/.local/bin`, `/opt/homebrew/bin` ou `/usr/local/bin`. |
| Réglage non pris en compte par la clim | Le mode en cours peut bloquer ce réglage. Essayez depuis la télécommande. |

Lisez l'état depuis le terminal, avec l'adresse de votre clim :

```sh
uv run --script Sources/clim.py 192.168.1.50
```

Si cette commande marche et pas l'appli, autorisez ClimaBar dans Réglages Système > Confidentialité et sécurité > Réseau local.

## Limites

- J'ai testé l'appli sur une seule clim (module Wi-Fi V3.4.M). Dites-moi si elle marche sur la vôtre.
- Le menu de consigne suppose une clim réglée en °C.
- L'appli pilote une seule clim.

## Vie privée

L'appli dialogue avec la clim sur votre réseau local. Elle garde l'adresse IP dans les préférences de votre Mac et n'enregistre aucun historique.

## Sécurité

Les clims Gree ne demandent ni compte ni mot de passe sur le réseau local. Toute personne connectée à votre Wi-Fi peut piloter la vôtre, avec ou sans ClimaBar.

- Protégez votre Wi-Fi avec un mot de passe solide.
- Placez vos invités sur un réseau séparé.
- N'ouvrez pas le port UDP 7000 sur votre box.

Vous avez trouvé une faille dans ClimaBar ? Lisez [SECURITY.md](SECURITY.md).

## Contribuer

Vous avez une autre clim, un bug ou une idée ? Lisez [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[GPL-3.0](LICENSE), comme la bibliothèque [greeclimate](https://github.com/cmroche/greeclimate) dont l'appli dépend. Ce projet n'a aucun lien avec Gree ni Heiwa.
