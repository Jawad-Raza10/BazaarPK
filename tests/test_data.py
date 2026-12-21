import unittest
import pandas as pd
import numpy as np
from train import DATA,MODEL,clean,build,FEATURES
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=pd.read_csv(DATA/'pbs_extract.csv')
        cls.d=clean(cls.raw)
    def test_original(self):
        self.assertEqual(len(self.d),2940)
        self.assertEqual(self.d.date.nunique(),49)
        self.assertEqual(self.d.groupby(['product','city']).size().unique().tolist(),[49])
        self.assertTrue(np.allclose(self.d.price_pkr*self.d.divisor,self.d.avg_quote))
    def test_reject(self):
        for bad in [pd.concat([self.raw,self.raw.head(1)]),self.raw.assign(avg_quote=0),
                    self.raw.assign(min_quote=np.nan), self.raw.iloc[1:]]:
            with self.assertRaises(ValueError):clean(bad)
    def test_no_future(self):
        d=self.d.copy()
        d.loc[d.date==d.date.max(),'price_pkr']+=1000
        before=build(self.d);after=build(d)
        i=before.date<d.date.max()
        pd.testing.assert_frame_equal(before.loc[i,FEATURES],after.loc[i,FEATURES])
    def test_intervals(self):
        f=build(self.d)
        clean_f=f.dropna(subset=FEATURES+['actual'])
        self.assertEqual(len(clean_f),1620)
        self.assertTrue(f.loc[f.date=='2026-06-18','actual'].isna().all())
        self.assertTrue((clean_f.target_date-clean_f.date).dt.days.eq(7).all())
        t=pd.read_csv(MODEL/'timeline.csv')
        self.assertEqual(t.split.tolist(),['train']*11+['validation']*8+['test']*8)
        self.assertTrue(t.target_date.is_monotonic_increasing and t.target_date.is_unique)
    def test_scores(self):
        d=pd.read_csv(MODEL/'test_predictions.csv')
        self.assertEqual(len(d),480)
        self.assertAlmostEqual((d.predicted-d.actual).abs().mean(),8.235012,5)
        self.assertAlmostEqual((d.price_pkr-d.actual).abs().mean(),7.743465,5)
if __name__=='__main__':unittest.main()
