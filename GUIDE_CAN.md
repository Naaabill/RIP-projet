# Communication CAN entre deux cartes Cytron Maker Pi Pico

## Objectif et état du test

Réaliser un échange de trames CAN entre deux Raspberry Pi Pico W montés sur des cartes Cytron Maker Pi Pico, chacun relié à un module MCP2515. Chaque carte envoie un message et affiche les messages reçus via son terminal USB.

**État actuel : la communication n'est pas encore confirmée.** Une erreur d'absence d'acquittement a été observée. Les photos ne permettent pas de suivre tous les fils ni de lire les quartz : vérifier les points indiqués ci-dessous avant de considérer le montage comme reproductible.

## 1. Matériel

- Deux cartes Cytron Maker Pi Pico, avec deux Raspberry Pi Pico W.
- Deux modules MCP2515 CAN avec transceiver, bornier CAN et cavalier de terminaison P1.
- Deux câbles USB de données et un hub USB relié au PC.
- Des câbles Grove et des fils de liaison, dont deux pour CAN-H et CAN-L.
- Un multimètre, utile pour vérifier le câblage et les terminaisons.
- VS Code, l'extension MicroPico et MicroPython installé sur chaque Pico.

[Photo d'ensemble](photos/WhatsApp%20Image%202026-12-18%20at%2016.37.05%20%282%29.jpeg) · [Détail d'un module CAN](photos/WhatsApp%20Image%202026-12-18%20at%2016.37.05%20%281%29.jpeg) · [Connexions Grove](photos/WhatsApp%20Image%202026-12-18%20at%2016.37.05.jpeg) · [Hub USB](photos/WhatsApp%20Image%202026-12-18%20at%2016.37.05%20%284%29.jpeg)

## 2. Câbler chaque Pico à son module CAN

Débrancher les alimentations avant de modifier les fils. Les photos montrent des connexions Grove sur chaque Cytron, mais les fils se croisent : **leurs destinations exactes ne sont pas toutes vérifiables sur les photos**. Le programme fourni suppose le câblage suivant sur chaque ensemble :

| Pico / Cytron | Module MCP2515 | Fonction |
|---|---|---|
| GP0 | SO | SPI : données du module vers le Pico |
| GP1 | CS | Sélection du module |
| GP2 | SCK | Horloge SPI |
| GP3 | SI | SPI : données du Pico vers le module |
| GND | GND | Masse commune |
| — | INT | Non utilisé par le programme |

Vérifier chaque fil de bout en bout : ne pas déduire sa fonction de sa couleur. Les deux connecteurs Grove visibles sur la Cytron donnent accès à GP0–GP3, 3V3 et GND ; suivre les inscriptions sur la carte. Si le montage réel diffère, adapter `PIN_MISO, PIN_CS, PIN_SCK, PIN_MOSI` dans `test_can.py`, en conservant des broches compatibles avec SPI0.

### Alimentation du module

Les modules photographiés portent les broches distinctes `VCC` et `VCC1`. Sur le [module SBC-CAN01 de disposition similaire](https://www.gotronic.fr/pj2-schema-de-connexion-sbc-can01-35987-2314.pdf), `VCC` reçoit 3,3 V et `VCC1` reçoit 5 V pour une utilisation avec une logique 3,3 V. **Confirmer la référence et le schéma de chaque module avant de reproduire cette alimentation** ; la photo seule ne garantit pas que toutes les variantes sont identiques. Ne pas appliquer 5 V aux GPIO du Pico. Vérifier aussi la présence effective des deux alimentations si le schéma du module les exige : une LED allumée ne prouve pas que le transceiver CAN est alimenté.

## 3. Relier les deux modules CAN

1. Relier CAN-H du premier module à CAN-H du second.
2. Relier CAN-L du premier à CAN-L du second.
3. Assurer une référence de masse commune entre les deux ensembles.
4. Avec ces deux modules aux extrémités du bus et sans autres résistances de terminaison, placer le cavalier P1 de chacun sur **ON** : chaque extrémité ajoute 120 Ω.
5. Facultatif mais conseillé : alimentation coupée, mesurer entre CAN-H et CAN-L. Les deux résistances en parallèle doivent donner environ **60 Ω**.

Les fils orange et gris/noir sont visibles sur les borniers des photos, mais leur continuité et leur correspondance H/H et L/L doivent être vérifiées aux deux extrémités.

## 4. Préparer MicroPython et les fichiers

Installer MicroPython sur les deux Pico si nécessaire. Pour un Pico W : [téléchargement et instructions officiels](https://micropython.org/download/RPI_PICO_W/). L'installation du firmware remplace le firmware en place. Connecter les deux cartes au PC via le hub USB.

Les fichiers du projet sont :

- `mcp2515.py` : pilote SPI du contrôleur MCP2515.
- `test_can.py` : programme d'émission et de réception.

Le numéro de port `/dev/ttyACM0` ou `/dev/ttyACM1` peut changer après un débranchement. Identifier chaque carte en la branchant séparément si nécessaire.

## 5. Configurer et copier sur chaque carte

1. Ouvrir ce dossier dans VS Code et connecter MicroPico à la première carte.
2. Dans `test_can.py`, régler `CARTE = 1`.
3. Lire la fréquence du quartz du premier module et régler `QUARTZ_MHZ = 8` ou `16` en conséquence. **Le marquage n'est pas lisible sur les photos ; la valeur 8 fournie est une hypothèse.**
4. Vérifier les broches conformément au tableau de l'étape 2, enregistrer, puis copier `mcp2515.py` et `test_can.py` sur le Pico avec les commandes d'upload MicroPico.
5. Connecter MicroPico à la seconde carte. Régler `CARTE = 2`, adapter son quartz et ses broches si nécessaire, enregistrer, puis copier les deux fichiers sur ce Pico.

Les deux cartes utilisent le même débit CAN configuré à **125 kbit/s** ; chaque valeur de `QUARTZ_MHZ` doit correspondre au quartz de son propre module.

## 6. Lancer le test

Les deux cartes doivent être alimentées et les deux programmes doivent tourner en même temps. Utiliser par exemple deux fenêtres VS Code, chacune connectée à un Pico et à son port série, puis lancer `test_can.py` sur chacune. Si l'extension ne permet pas de garder les deux programmes actifs, copier sur chaque Pico sa version configurée de `test_can.py` sous le nom `main.py` ; elle démarrera automatiquement au redémarrage. Éviter de copier ensuite une version locale configurée pour l'autre carte par erreur.

Chaque carte affiche `Carte 1 prete` ou `Carte 2 prete`. Elle émet ensuite toutes les deux secondes. Si la communication fonctionne :

- Carte 1 : `Recu ID=0x102 donnees=b'Bonjour2'`.
- Carte 2 : `Recu ID=0x101 donnees=b'Bonjour1'`.

Le message `Message envoye` confirme que l'émission s'est terminée avec acquittement ; les lignes `Recu` confirment la réception par l'application. L'acquittement seul ne démontre pas à lui seul que le programme destinataire a affiché le message.

## 7. En cas d'erreur

- **MCP2515 inaccessible** : vérifier alimentation, masse, SO, SI, SCK et CS et leur correspondance avec le programme.
- **Pas d'acquittement CAN** : vérifier que les deux programmes tournent, que les quartz sont correctement configurés, que les alimentations des transceivers sont présentes, que CAN-H et CAN-L ne sont pas inversés et que les masses et terminaisons sont correctes. L'erreur peut apparaître pendant que l'autre carte démarre.
- **Port série absent ou connexion fermée** : vérifier le câble USB de données, le hub, le port sélectionné et la présence de MicroPython ; fermer les autres logiciels qui utilisent ce même port.
- **Message envoyé mais rien d'affiché** : vérifier que le programme du destinataire tourne et examiner les messages des deux terminaux.

Si le problème persiste, relever les messages complets des deux terminaux et la valeur inscrite sur chaque quartz avant de modifier le montage.
