# Mainteno Mobile APK

Ce dossier ajoute le format mobile APK au projet.

## Contenu

- main.py: application mobile Kivy (companion)
- requirements_mobile.txt: dependances minimales mobile

## Fonctionnalites mobile

- Ouvrir rapidement le dashboard web Streamlit (format web)
- Afficher un resume KPI local a partir du fichier data/features_data.csv

## Build APK (WSL/Linux recommande)

1. Installer prerequis systeme Buildozer
2. Installer Python dependencies:
   pip install -r requirements_mobile.txt buildozer cython
3. Generer le fichier spec:
   buildozer init
4. Adapter buildozer.spec:
   - title = Mainteno Mobile
   - package.name = maintenomobile
   - package.domain = com.ensam
   - source.dir = .
   - source.include_exts = py,png,jpg,kv,atlas
   - requirements = python3,kivy
   - orientation = portrait
5. Construire APK debug:
   buildozer -v android debug

APK genere dans le dossier bin/.

## URL du dashboard web

Par defaut, l'application utilise:
- http://10.0.2.2:8501 (emulateur Android)

Vous pouvez modifier l'URL directement dans l'application mobile.

### Cas telephone reel (meme Wi-Fi que le PC)

1. Lancer Streamlit sur toutes les interfaces reseau:
   - streamlit run app.py --server.address 0.0.0.0 --server.port 8501
2. Recuperer l'IP du PC (ex: 192.168.1.25)
3. Dans l'app mobile, saisir:
   - http://192.168.1.25:8501

Important:
- 10.0.2.2 fonctionne uniquement dans l'emulateur Android.
- Depuis le navigateur du PC, utiliser plutot http://localhost:8501.
