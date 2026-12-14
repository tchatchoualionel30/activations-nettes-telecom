# Suivi des activations dans Power BI

Décompresser l'intégralité du dépôt, garder les dossiers Activations.Report et Activations.SemanticModel à côté de [Activations.pbip](../powerbi/Activations.pbip), ouvrir ce fichier dans Power BI Desktop et actualiser. La génération embarque les sept CSV nécessaires sous forme compressée. La source autonome ne dépend d'aucun chemin utilisateur.

## Trois pages

- **Pilotage** compare les résultats à la cible par canal et semaine de l'action. Choisir le lundi 30 novembre 2026 pour obtenir 480 activations, 30 résiliations et 450 nettes. Sans sélection, les cartes couvrent l'ensemble de la période.
- **Cohortes** utilise la semaine de commande. Pour la dernière semaine, vérifier que le taux à J+7 reste vide. La semaine précédente est mature.
- **Qualité** utilise la semaine de réception pour les retards. Les 12 événements de la dernière semaine concernent la semaine précédente. Les quatre rejets s'affichent tous canaux confondus pour conserver la commande sans canal.

## Structure et contrôle

Flux, Cohortes, Objectifs et Retards reçoivent chacun les filtres des dimensions Semaines et Canaux. Rejets dépend uniquement de Semaines. Toutes les relations vont de la dimension vers les faits. Chaque indicateur est défini dans [les mesures DAX](../powerbi/mesures.dax).

Les tests statiques contrôlent les fichiers de projet, les neuf relations, les clés des dimensions, la correspondance exacte des partitions avec les CSV et les références aux champs des 32 objets visuels et textes. Ils recherchent les recouvrements et les sorties de page. Ils ne lancent ni Power BI Desktop ni le moteur DAX. Le projet a été ouvert et actualisé dans Power BI Desktop. À la première ouverture, choisir **Accueil → Actualiser** pour charger les données embarquées. Les activations nettes de la semaine se réconcilient avec le total de 450 attendu.

## Variante sur fichiers CSV

Pour importer les CSV sans embarquer les données, créer dans Power Query un paramètre texte **Dossier** contenant le chemin du dépôt sans séparateur final. Créer une requête par fichier .pq de powerbi avec son nom sans extension. Le fichier séparé powerbi/model.bim décrit les relations de cette variante. Après régénération, actualiser la lecture des fichiers. Les dates vides et délais inconnus doivent rester nuls. Le modèle intégré au projet PBIP possède sa propre étape de conversion des cellules vides.
