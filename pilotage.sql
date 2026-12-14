-- Un enregistrement par clé, indépendamment de la répétition des fichiers.
CREATE UNIQUE INDEX dates ON calendrier(date);
CREATE UNIQUE INDEX cibles ON objectifs(semaine,canal);
CREATE UNIQUE INDEX produits ON offres(code);
CREATE UNIQUE INDEX etats ON statuts(code);

CREATE TABLE clients AS
WITH ord AS (
 SELECT *,row_number() OVER (PARTITION BY id ORDER BY cast(version AS integer) DESC) rang
 FROM commandes
)
SELECT id,commande,canal,offre,produit,libelle FROM ord
LEFT JOIN offres ON offre=offres.code LEFT JOIN statuts ON statut=statuts.code WHERE rang=1;
CREATE UNIQUE INDEX cles ON clients(id);

CREATE TABLE audit AS
WITH evt AS (
 SELECT *,row_number() OVER (PARTITION BY event_id ORDER BY cast(version AS integer) DESC) rang
 FROM evenements
)
SELECT e.event_id,e.id,c.canal,c.produit,c.offre,e.action,e.date_action,e.recu,
       d.semaine,l.semaine semaine_reception,
       CASE WHEN c.id IS NULL THEN 'Commande absente'
            WHEN c.produit IS NULL THEN 'Offre non mappée'
            WHEN c.libelle IS NULL THEN 'Statut non mappé'
            WHEN d.semaine IS NULL OR l.semaine IS NULL OR date_action<commande OR recu<date_action THEN 'Date incorrecte'
            WHEN e.action NOT IN ('ON','OFF','CANCEL') THEN 'Action inconnue' END motif
FROM evt e LEFT JOIN clients c USING(id)
LEFT JOIN calendrier d ON d.date=e.date_action LEFT JOIN calendrier l ON l.date=e.recu
WHERE rang=1;
CREATE UNIQUE INDEX mouvements ON audit(event_id);

CREATE TABLE rejets AS
SELECT * FROM audit WHERE motif IS NOT NULL ORDER BY event_id;
CREATE TABLE flux AS
SELECT event_id,id,canal,produit,action,date_action,recu,semaine
FROM audit WHERE motif IS NULL ORDER BY event_id;

-- Indicateur de fraîcheur par semaine de réception, jamais ajouté au volume net.
CREATE TABLE retards AS
SELECT event_id,id,canal,date_action,recu,semaine_reception semaine,
       cast(julianday(recu)-julianday(date_action) AS integer) delai
FROM audit WHERE motif IS NULL AND semaine_reception>semaine ORDER BY event_id;

CREATE TABLE pilotage AS
WITH reel AS (
 SELECT semaine,canal,sum(action='ON') activations,sum(action='OFF') resiliations,
        sum(action='CANCEL') annulations
 FROM flux GROUP BY semaine,canal
)
SELECT o.semaine,o.canal,cast(o.objectif AS integer) objectif,
       coalesce(r.activations,0) activations,coalesce(r.resiliations,0) resiliations,
       coalesce(r.annulations,0) annulations,
       coalesce(activations,0)-coalesce(resiliations,0) nettes,
       coalesce(activations,0)-coalesce(resiliations,0)-cast(o.objectif AS integer) ecart
FROM objectifs o LEFT JOIN reel r USING(semaine,canal) ORDER BY semaine,canal;

-- L'éligibilité se juge à la fin de la semaine de commande + sept jours.
CREATE TABLE cohortes AS
WITH debut AS (
 SELECT id,min(CASE WHEN action='ON' THEN date_action END) premiere,
        max(action='CANCEL') annulee
 FROM flux GROUP BY id
)
SELECT id,c.canal,c.produit,c.commande,cal.semaine,
       (date(cal.semaine,'+13 days')<=(SELECT max(date) FROM calendrier)) mature,
       cast(julianday(d.premiere)-julianday(c.commande) AS integer) delai,
       coalesce(d.premiere<=date(c.commande,'+7 days'),0) active_j7,
       coalesce(d.annulee,0) annulee
FROM clients c JOIN calendrier cal ON cal.date=c.commande
LEFT JOIN debut d USING(id)
WHERE c.produit IS NOT NULL AND c.libelle IS NOT NULL ORDER BY id;
CREATE TABLE semaines AS SELECT DISTINCT semaine FROM calendrier ORDER BY semaine;
