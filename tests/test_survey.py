import unittest
import pandas as pd
from survey_analysis import summarize, ROOT

class Survey(unittest.TestCase):
    # Artificial unit-test inputs stay in memory. They never enter the official dataset.
    def setUp(self):
        self.p = pd.read_csv(ROOT/'data/Pakistan_Food_Prices_2026.csv')
        sample = self.p[(self.p.city=='Islamabad') & (self.p['product']=='Tomatoes')].tail(1)
        self.q = pd.concat([sample,sample],ignore_index=True).assign(
            source='Field survey',market=['Demo','demo'],shop_code=['S01','S02'],
            price_pkr=[110,150],date='2026-12-18')
    def test_median_and_source_date(self):
        row = summarize(self.q,self.p).iloc[0]
        self.assertEqual((row.shops,row.median_pkr,row.pbs_pkr,row.gap_pkr),(2,130,128.88,1.12))
        self.assertEqual(str(row.pbs_date.date()),'2026-12-17')
        self.assertTrue(summarize(self.q.assign(date='2025-12-31'),self.p).pbs_pkr.isna().all())
    def test_bad_input(self):
        for frame in [self.q.assign(shop_code='S01'),self.q.assign(unit='L'),
                      self.q.assign(price_pkr=-5),self.q.assign(source='Unknown')]:
            with self.assertRaises(ValueError):summarize(frame,self.p)
