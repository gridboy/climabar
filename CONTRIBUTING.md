# Contribuer

Écrivez en français ou en anglais.

## Signaler un bug ou une clim testée

Ouvrez une issue avec :

- la marque et le modèle de la clim, et ceux du module Wi-Fi
- votre version de macOS
- le message affiché en bas du menu
- le résultat de `uv run --script Sources/clim.py <IP de la clim>`

Retirez vos adresses IP et MAC avant de publier. Signalez aussi les clims qui marchent : je n'en ai testé qu'une.

## Préparer votre poste

Suivez l'installation du [README](README.md), puis :

```sh
make         # construit build/ClimaBar.app
make test    # lance les tests
make clean   # supprime build/
```

Les tests démarrent une fausse clim sur `127.0.0.1`, port UDP 7000. Ils n'envoient rien à votre vraie clim.

## Se repérer dans le code

| Fichier | Rôle |
|---|---|
| `Sources/main.swift` | Menu, saisie de l'adresse IP, lancement du script |
| `Sources/clim.py` | Dialogue avec la clim |
| `Sources/clim.py.lock` | Versions exactes et empreintes des dépendances |
| `Sources/Info.plist` | Identité et version de l'appli |
| `tests/test_clim.py` | Tests sur une fausse clim |
| `docs/` | Site du projet, en français et en anglais (`docs/en/`) |
| `CHANGELOG.md` | Journal des versions |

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

Exemple de réponse :

```json
{"ambiance": 20, "consigne": 19, "unite": "°C", "marche": true, "mode": 3, "ventilation": 4, "erreur": null}
```

`erreur` contient un message quand la clim n'a pas appliqué le réglage. Les autres champs donnent l'état réel de la clim.

### Dialogue avec la clim

`clim.py` s'appuie sur la bibliothèque [greeclimate](https://github.com/cmroche/greeclimate), qui échange des messages JSON chiffrés en UDP sur le port 7000.

1. **Identification.** Le script interroge l'adresse IP saisie, trois fois au plus.
2. **Liaison.** La clim fournit une clé de session. Le script essaie `CipherV2`, puis `CipherV1`. Dans l'ordre inverse, il perdrait 10 secondes avec les modules récents.
3. **Lecture.** Le script demande les champs de `COLONNES`.
4. **Réglage.** Le script envoie la commande, puis relit l'état. Il recommence si la clim n'a pas changé, trois fois au plus : un message UDP peut se perdre.

L'appli lance `clim.py` avec uv, d'abord hors ligne. Si uv échoue, par exemple parce que les dépendances manquent dans son cache, elle recommence avec le réseau. Une file d'attente garantit une seule commande à la fois.

## Proposer une modification

1. Pour une nouvelle fonction, ouvrez d'abord une issue : nous en discuterons avant que vous y passiez du temps.
2. Créez une branche et gardez un seul sujet par pull request.
3. Si vous touchez à `clim.py`, ajoutez un cas dans `tests/test_clim.py`.
4. Lancez `make` et `make test`.
5. Dans la pull request, expliquez le changement et indiquez la clim sur laquelle vous l'avez essayé.

Si vous changez une dépendance dans `clim.py`, lancez `uv lock --script Sources/clim.py` et ajoutez le fichier `.lock` au commit.

Gardez le code court et n'ajoutez pas de dépendance sans en parler dans l'issue. Écrivez les textes de l'interface en français.

## Publier une version

1. Changez `CFBundleShortVersionString` et augmentez `CFBundleVersion` dans `Sources/Info.plist`.
2. Ajoutez la version dans `CHANGELOG.md`.
3. Lancez `make` et `make test`.
4. Créez le tag `vX.Y.Z`, poussez-le et publiez la release sur GitHub avec les sources seules. macOS bloque les applis téléchargées sans certificat Apple.

En contribuant, vous acceptez de publier votre code sous licence [GPL-3.0](LICENSE).
