# Dictionnaire des événements et hypothèses

Graine 42. Arrêté au dimanche 6 décembre 2026 inclus. Les dates civiles françaises alimentent des semaines du lundi au dimanche. Les commandes antérieures au début des trois semaines de reporting servent à reconstituer les délais.

| Entrée sous data | Grain et rôle |
|---|---|
| commandes.csv | id de commande, date commande, offre, canal, statut et version numérique. Les versions et doublons constituent des cas de test. |
| evenements.csv | event_id, id de commande, action, date_action, recu et version. ON marque la mise en service, OFF la résiliation et CANCEL l'annulation avant activation. |
| objectifs.csv | Une cible nette par semaine et canal. Il n'existe pas de cible par produit. |
| calendrier.csv | Une date par jour reliée à son lundi de référence. |
| offres.csv, statuts.csv, canaux.csv | Référentiels de produits, de statuts et de canaux. Le code X99 sert à tester les rejets. |

## Règles

Les informations retenues sont celles de la version numérique la plus élevée pour chaque clé. Dans la simulation deux lignes de même clé et même version sont identiques. Une source réelle devrait isoler toute collision de contenu. Une résiliation ajoute une action et ne retire jamais l'activation d'origine.

Le flux net soustrait les résiliations des mises en service, selon la date de chaque action. Le retard de réception est un indicateur séparé qui compte les événements arrivés pendant une semaine postérieure à la semaine métier. L'historique est donc restitué tel qu'il est connu au 6 décembre.

La cohorte regroupe les commandes d'une semaine et d'un canal, annulations comprises. Le taux à J+7 est la part activée au plus tard sept jours calendaires après la commande. Il est publié seulement si le dimanche de cette semaine dispose de sept jours supplémentaires d'observation. Le délai médian se calcule sur les seules activations observées, y compris au-delà de sept jours. La cohorte la plus récente demeure censurée.

## Sorties

`flux.csv` conserve une ligne par événement accepté. `pilotage.csv` compare le net à sa cible et calcule les écarts. `cohortes.csv` conserve un parcours par commande avec indicateur de maturité. `retards.csv` rattache les retards à la semaine de réception. `rejets.csv` explique les exclusions et `semaines.csv` porte la dimension du calendrier.

Le calcul Excel contrôle indépendamment l'agrégation des événements acceptés. Son point de départ est commun avec SQL après normalisation et ne permet pas de détecter à lui seul une mauvaise règle de rejet.
