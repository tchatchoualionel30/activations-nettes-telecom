# Activations nettes et qualité du reporting télécom

Sur la semaine simulée du 30 novembre au 6 décembre 2026, 480 activations et 30 résiliations donnent **450 activations nettes pour 500 attendues**. Les trois canaux expliquent entièrement l'écart de 50. La baisse par rapport à la semaine précédente est de 34.

<!-- guide-start -->
[Guide de démonstration de deux pages](docs/guide.pdf) · [Vue détaillée en HD](docs/detail.png) · [Résultats des 6 tests](docs/verification.md)

[![Activations nettes par canal](docs/synthese.png)](docs/synthese.png)
<!-- guide-end -->

## Démonstration en 90 secondes

1. Décompresser le dépôt puis ouvrir `index.html`. Comparer Web (−30), boutiques (−15) et partenaires (−5). Sélectionner un canal et vérifier les volumes produit.
2. Sous **Cohortes à J+7**, vérifier que le taux de la semaine la plus récente reste masqué. Comparer à une semaine mature.
3. Réinitialiser puis ouvrir **Retards et rejets**. Les 12 événements arrivés le 30 novembre complètent la semaine précédente. Trois offres non mappées et une commande absente restent en quarantaine.

## Reproduire et rapprocher

Exécuter `python run.py` depuis la racine avec Python 3.10+ et SQLite intégré. La commande régénère les sources simulées, applique [le traitement SQL](pilotage.sql), reconstruit les exports, la page HTML et le projet Power BI puis lance [six tests](docs/tests.txt). Pour les tests seuls, utiliser `python -m unittest discover -s tests -v`.

Le [classeur de contrôle](Controle-Activations.xlsx) recalcule les mouvements à partir des événements dédoublonnés. Le total de la dernière semaine est de 450 et l'écart avec SQL est nul pour les neuf couples semaine-canal. Cette photographie Excel reste indépendante de la régénération Python.

Le [projet Power BI](powerbi/Activations.pbip) est fourni en sources. [L'aide](docs/powerbi.md) décrit les contrôles statiques et l'actualisation. Le projet a été ouvert et actualisé dans Power BI Desktop. À la première ouverture, choisir **Accueil → Actualiser** pour charger les données embarquées. Les activations nettes de la semaine se réconcilient avec le total de 450 attendu. Le [dictionnaire](docs/dictionnaire.md) donne les conventions métier.

Il s'agit d'une étude personnelle sur des données fictives, sans coordonnées, identifiants clients ni accès à un système d'entreprise.
