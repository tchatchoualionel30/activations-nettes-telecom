import unittest
from run import compute
from support import read
from rapport import verify


class Telecom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out=compute()
        cls.rows=[r for r in cls.out['pilotage'] if r['semaine']=='2026-11-30']

    def test_temoins(self):
        self.assertEqual([sum(r[k] for r in self.rows) for k in ('objectif','activations','resiliations','nettes','ecart')],
                         [500,480,30,450,-50])
        self.assertEqual({r['canal']:r['ecart'] for r in self.rows},
                         {'Web':-30,'Boutiques':-15,'Partenaires':-5})

    def test_rejeu_versions(self):
        self.assertEqual(self.out,compute(replay=True))
        flux=self.out['flux']
        self.assertEqual(len(flux),len({r['event_id'] for r in flux}))
        self.assertEqual(flux[0]['action'],'ON')

    def test_historique(self):
        starts={x['id']:x['date_action'] for x in self.out['flux'] if x['action']=='ON'}
        stops=[x for x in self.out['flux'] if x['action']=='OFF']
        self.assertTrue(stops)
        self.assertTrue(all(starts[x['id']]<x['date_action'] for x in stops))

    def test_retards(self):
        late=self.out['retards']
        self.assertEqual(len(late),12)
        self.assertTrue(all(x['semaine']=='2026-11-30' and x['date_action']<'2026-11-30' for x in late))
        self.assertEqual(sum(r['motif']=='Offre non mappée' for r in self.out['rejets']),3)
        self.assertEqual(len(self.out['rejets']),4)

    def test_cohortes(self):
        cohort=self.out['cohortes']
        self.assertEqual({r['semaine'] for r in cohort if not r['mature']},{'2026-11-30'})
        self.assertTrue(any(r['delai']==8 and r['active_j7']==0 for r in cohort))
        self.assertTrue(any(r['delai']==1 and r['active_j7']==1 for r in cohort))

    def test_rapprochement_par_canal(self):
        verify('Activations')
        flux=read('exports/flux.csv')
        for r in self.out['pilotage']:
            valid=[x for x in flux if x['semaine']==r['semaine'] and x['canal']==r['canal']]
            self.assertEqual(sum((x['action']=='ON')-(x['action']=='OFF') for x in valid),r['nettes'])
