"""Summarize genuine anonymous field exports independently of the public panel."""
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEY = ['date', 'city', 'market', 'product', 'unit', 'grade']
REQUIRED = KEY + ['shop_code', 'price_pkr', 'source']

def summarize(quotes, official):
    if not set(REQUIRED).issubset(quotes) or quotes.empty:
        raise ValueError('Use a populated Market survey CSV with the original column headings.')
    q = quotes[REQUIRED].copy()
    if q.isna().any().any():
        raise ValueError('Complete every survey field, including the anonymous shop code.')
    for col in set(REQUIRED) - {'price_pkr', 'date'}:
        q[col] = q[col].astype(str).str.strip()
    q['date'] = pd.to_datetime(q.date, format='%Y-%m-%d', errors='raise')
    if q.date.isna().any() or (q.date > pd.Timestamp.now(tz='Asia/Karachi').tz_localize(None).normalize()).any():
        raise ValueError('A survey must have an actual observation date.')
    q['price_pkr'] = pd.to_numeric(q.price_pkr, errors='raise')
    q['shop_code'] = q.shop_code.str.upper()
    if (not q.shop_code.str.fullmatch('[A-Z0-9]{1,10}').all() or
        not q.price_pkr.between(.01,100000).all() or
        not q.source.eq('Field survey').all() or
        q.market.str.contains(r'^(?:$|[=+@-])').any()):
        raise ValueError('Check the shop code, unit price, market and Field survey source.')
    q['area'] = q.market.str.casefold()
    if q.duplicated(['date','city','area','product','shop_code']).any():
        raise ValueError('Remove repeated quotes from the same shop, date and item.')
    q['market'] = q.groupby(['city','area']).market.transform('first')
    official = official.copy()
    official['date'] = pd.to_datetime(official.date)
    fields = ['city','product','unit','grade']
    if not q.merge(official[fields].drop_duplicates(), how='left', on=fields,
                   indicator=True, validate='m:1')._merge.eq('both').all():
        raise ValueError('Match the selected city, product, unit and grade to the survey form.')
    result = q.groupby(KEY, as_index=False).agg(shops=('shop_code','nunique'),
        median_pkr=('price_pkr','median'), low_pkr=('price_pkr','min'), high_pkr=('price_pkr','max'))
    ref = official[fields+['date','price_pkr']].rename(columns={'price_pkr':'pbs_pkr','date':'pbs_date'})
    output = pd.merge_asof(result.sort_values('date'),ref.sort_values('pbs_date'),
        left_on='date', right_on='pbs_date', by=fields, direction='backward',
        tolerance=pd.Timedelta(days=6))
    output['gap_pkr'] = (output.median_pkr-output.pbs_pkr).round(4)
    return output

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv',type=Path,nargs='+',help='Disjoint app exports')
    args = parser.parse_args()
    frames = [pd.read_csv(p,dtype={'shop_code':str}) for p in args.csv]
    result = summarize(pd.concat(frames,ignore_index=True),
                       pd.read_csv(ROOT/'data/Pakistan_Food_Prices_2026.csv'))
    destination = ROOT/'private_surveys'
    destination.mkdir(exist_ok=True)
    result.to_csv(destination/'market_summary.csv',index=False,encoding='utf-8-sig')
    print(result.to_string(index=False))
