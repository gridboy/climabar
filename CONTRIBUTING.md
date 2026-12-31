# Contribuer

Merci de votre aide. Vous pouvez écrire en français ou en anglais.

## Signaler un bug ou une clim testée

Ouvrez une issue avec :

- la marque et le modèle de la clim, et ceux du module Wi-Fi
- votre version de macOS
- le message affiché en bas du menu
- le résultat de `uv run --script Sources/clim.py <IP de la clim>`

Retirez vos adresses IP et MAC avant de publier. Un retour sur une clim qui marche m'intéresse aussi : je n'en ai testé qu'une.

## Préparer votre poste

Suivez l'installation du [README](README.md), puis :

```sh
make         # construit build/Clim.app
make test    # lance les tests
make clean   # supprime build/
```

Les tests démarrent une fausse clim sur `127.0.0.1`, port UDP 7000. Ils n'envoient rien à votre vraie clim.

## Se repérer dans le code

| Fichier | Rôle |
|---|---|
| `Sources/main.swift` | Menu, saisie de l'adresse IP, lancement du script |
| `Sources/clim.py` | Dialogue avec la clim |
| `Sources/Info.plist` | Identité et version de l'appli |
| `tests/test_clim.py` | Tests sur une fausse clim |
| `docs/index.html` | Site du projet |

L'appli lance `clim.py` à chaque relevé et à chaque réglage. Le script écrit une ligne de JSON, ou un message d'erreur que le menu affiche tel quel.

```sh
uv run --script Sources/clim.py <IP> [réglage valeur]
```

| Réglage | Valeurs |
|---|---|
| `power` | 0 arrêt, 1 marche |
| `mode` | 0 Auto, 1 Froid, 2 Déshumidification, 3 Ventilation, 4 Chauffage |
| `temp` | 16 à 30 |
| `fan` | 0 Auto, 1 à 5 |

Avec un réglage, cette commande agit sur votre vraie clim.

## Proposer une modification

1. Pour une nouvelle fonction, ouvrez d'abord une issue : nous en discuterons avant que vous y passiez du temps.
2. Créez une branche et gardez un seul sujet par pull request.
3. Si vous touchez à `clim.py`, ajoutez un cas dans `tests/test_clim.py`.
4. Lancez `make` et `make test`.
5. Dans la pull request, expliquez le changement et indiquez la clim sur laquelle vous l'avez essayé.

Gardez le code court et n'ajoutez pas de dépendance sans en parler dans l'issue. Écrivez les textes de l'interface en français.

En contribuant, vous acceptez de publier votre code sous licence [GPL-3.0](LICENSE).
