"""Activations, résiliations et suivi des cohortes à J+7."""
from datetime import date,timedelta
from pathlib import Path
from random import Random
import sqlite3

from support import save,read,setup,tests,report
from modele import build
from rapport import generate as generate_pbip

START=date(2026,11,16)
END=date(2026,12,6)
CHANNELS=['Web','Boutiques','Partenaires']


def generate():
    rng=Random(42)
    orders,events,goals=[],[],[]
    def event(cid,kind,ts,receipt=None):
        eid=f'E{len(events)+1:05}'
        events.append(dict(event_id=eid,id=cid,action=kind,date_action=ts.isoformat(),
                           recu=(receipt or ts).isoformat(),version=2))
    def order(channel,day,status,offer):
        cid=f'C{len(orders)+1:05}'
        orders.append(dict(id=cid,offre=offer,canal=channel,commande=day.isoformat(),statut=status,version=2))
        return cid
    for week,volumes in enumerate(((217,186,126),(204,178,132),(185,160,135))):
        monday=START+timedelta(days=week*7)
        for k,channel in enumerate(CHANNELS):
            goals.append(dict(semaine=monday.isoformat(),canal=channel,objectif=(200,165,135)[k]))
            offer=lambda: rng.choice(['F10','F20','M01'])
            for j in range(volumes[k]):
                day=monday+timedelta(days=j%7)
                when=day-timedelta(days=rng.choice([0,1,1,2,2,3,4,8,9]))
                cid=order(channel,when,'ACT',offer())
                receipt=START+timedelta(days=14) if week==1 and j<4 else day
                event(cid,'ON',day,receipt)
            for j in range(10+2*k):
                day=monday+timedelta(days=j%7)
                cid=order(channel,day-timedelta(days=1),'ANN',offer())
                event(cid,'CANCEL',day)
            if week:
                prior=[r for r in orders if r['canal']==channel and r['statut']=='ACT'
                       and date.fromisoformat(r['commande'])<monday-timedelta(days=9)]
                for j,r in enumerate(prior[:(15,10,5)[k]]):
                    r['statut']='RES'
                    event(r['id'],'OFF',monday+timedelta(days=j%7))
    for k in range(15):
        order(CHANNELS[k%3],END-timedelta(days=k%4),'ATT','M01')
    for ch in CHANNELS:
        event(order(ch,END,'ACT','X99'),'ON',END)
    event('C-ABS','ON',END)
    # Deux anciennes versions, puis un recouvrement entre exports quotidiens.
    orders.append(dict(orders[0],statut='ATT',version=1))
    events.append(dict(events[0],action='CANCEL',version=1))
    orders.extend(orders[50:63])
    events.extend(events[50:63])
    rng.shuffle(orders)
    rng.shuffle(events)
    calendar=[]
    for i in range(-14,21):
        day=START+timedelta(days=i)
        calendar.append(dict(date=day.isoformat(),semaine=(day-timedelta(days=day.weekday())).isoformat()))
    for name,rows in [('commandes',orders),('evenements',events),('objectifs',goals),
                      ('calendrier',calendar),('canaux',[dict(canal=c) for c in CHANNELS]),
                      ('statuts',[dict(code=k,libelle=v) for k,v in
                                  [('ATT','En attente'),('ACT','Activée'),('ANN','Annulée'),('RES','Résiliée')]]),
                      ('offres',[dict(code=k,produit=v) for k,v in
                                 [('F10','Fibre 1G'),('F20','Fibre 2G'),('M01','Mobile')]])]:
        save('data/'+name+'.csv',rows)


def compute(replay=False):
    db=sqlite3.connect(':memory:')
    db.row_factory=sqlite3.Row
    for tab in ('commandes','evenements','objectifs','calendrier','statuts','offres'):
        rows=read('data/'+tab+'.csv')
        db.execute(f"CREATE TABLE {tab} ({','.join(k+' TEXT' for k in rows[0])})")
        if replay and tab in ('commandes','evenements'):
            rows=rows*2
        db.executemany(f"INSERT INTO {tab} VALUES ({','.join('?'*len(rows[0]))})",
                       [tuple(r.values()) for r in rows])
    db.executescript(Path('pilotage.sql').read_text('utf-8'))
    result={name:[dict(r) for r in db.execute('SELECT * FROM '+name)]
            for name in ('flux','cohortes','pilotage','retards','rejets','semaines')}
    db.close()
    return result


def semantic():
    counts='#,0'
    shared='semaine:dateTime canal'
    facts=['Flux','Cohortes','Objectifs','Retards']
    build('Activations',{
        'Flux': ('exports/flux.csv',shared+' event_id id produit action date_action:dateTime recu:dateTime'),
        'Cohortes': ('exports/cohortes.csv',shared+' id produit commande:dateTime mature:int64 active_j7:int64 delai:int64 annulee:int64'),
        'Objectifs': ('data/objectifs.csv',shared+' objectif:int64'),
        'Retards': ('exports/retards.csv',shared+' event_id date_action:dateTime recu:dateTime'),
        'Rejets': ('exports/rejets.csv','semaine:dateTime event_id id canal offre motif'),
        'Semaines': ('exports/semaines.csv','semaine:dateTime'),
        'Canaux': ('data/canaux.csv','canal')
    },[(fact,k,d,k) for fact in facts for k,d in [('canal','Canaux'),('semaine','Semaines')]]+
        [('Rejets','semaine','Semaines','semaine')],[
        ('Activations','CALCULATE(COUNTROWS(Flux), Flux[action]="ON")',counts),
        ('Résiliations','CALCULATE(COUNTROWS(Flux), Flux[action]="OFF")',counts),
        ('Nettes','[Activations] - [Résiliations]',counts),
        ('Objectif net','SUM(Objectifs[objectif])',counts),
        ('Écart net','IF(NOT(ISBLANK([Objectif net])), [Nettes] - [Objectif net])',counts),
        ('Cohorte à J7','IF(MIN(Cohortes[mature])=1,DIVIDE(SUM(Cohortes[active_j7]),COUNTROWS(Cohortes)))','0.0%'),
        ('Annulations','SUM(Cohortes[annulee])',counts),
        ('Délai médian','MEDIAN(Cohortes[delai])','0.0'),
        ('Retards reçus','COUNTROWS(Retards) + 0',counts),
        ('Rejets globaux','COUNTROWS(Rejets) + 0',counts),
        ('Commandes','COUNTROWS(Cohortes)',counts),
        ('État de cohorte','IF(MIN(Cohortes[mature])=1,"Mature","Immature")','General')
    ])
    filters=[('Semaines.semaine','Semaine du'),('Canaux.canal','Canal')]
    generate_pbip('Activations',[
        ('Pilotage','Du volume brut aux activations nettes',
         'Données simulées. Sélectionner la semaine du 30 novembre 2026 pour rapprocher 450 activations nettes et une cible de 500.',
         filters,['Activations','Résiliations','Nettes','Objectif net','Écart net'],[
             (24,222,602,255,'clusteredColumnChart','Performance par canal',['Canaux.canal','Nettes','Objectif net']),
             (644,222,612,255,'clusteredColumnChart','Évolution hebdomadaire',['Semaines.semaine','Nettes','Objectif net']),
             (24,492,1232,207,'tableEx','Contributions à l’écart',['Semaines.semaine','Canaux.canal','Activations','Résiliations','Nettes','Objectif net','Écart net'])]),
        ('Cohortes','Sept jours pour observer une commande',
         'La semaine correspond à la commande. Le taux à J+7 reste vide jusqu’à sept jours après le dernier dimanche de la cohorte.',
         filters,['Commandes','Cohorte à J7','Délai médian','Annulations'],[
             (24,222,602,255,'clusteredColumnChart','Taux par semaine de commande',['Semaines.semaine','Cohorte à J7']),
             (644,222,612,255,'clusteredColumnChart','Délai médian en jours par canal',['Canaux.canal','Délai médian']),
             (24,492,1232,207,'tableEx','Observabilité des cohortes',['Semaines.semaine','Canaux.canal','État de cohorte','Commandes','Cohorte à J7','Annulations'])]),
        ('Qualité','Séparer les retards des ventes',
         'Le canal filtre les retards. Les rejets restent globaux pour inclure les commandes sans canal connu.',
         filters,['Retards reçus','Rejets globaux'],[
             (24,222,602,360,'tableEx','Arrivées de semaines antérieures',['Retards.event_id','Retards.canal','Retards.date_action','Retards.recu']),
             (644,222,612,360,'tableEx','Quarantaine de tous les canaux',['Rejets.event_id','Rejets.id','Rejets.offre','Rejets.motif']),
             (24,602,1232,86,'text','Le suivi des volumes utilise la date métier. Sur la dernière semaine, les douze réceptions tardives complètent les chiffres précédents. Une résiliation ne retire pas l’activation antérieure.',['18px'])])
    ],'#182B4B')


def main():
    setup()
    generate()
    data=compute()
    for name,rows in data.items():
        save('exports/'+name+'.csv',rows)
    semantic()
    report(data,'Suivi des activations nettes','Performance télécom  /  Arrêté du 6 décembre 2026',
           ('#182b4b','#3451bf','#e3e8ff'),['Performance','Cohortes à J+7','Retards et rejets'])
    tests()


if __name__=='__main__':
    main()
