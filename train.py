"""Build the audited retail panel, compare models in time order, and export the app."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parent
DATA, MODEL = ROOT/'data', ROOT/'model'
# (Product, household unit, units per published quote, published unit, grade, Urdu name)
ITEMS = {
 1: ('Wheat flour','kg',20,'20 kg bag','Bagged wheat flour','آٹا'),
 2: ('Basmati rice','kg',1,'1 kg','Broken, average quality','باسمتی چاول'),
 7: ('Live chicken','kg',1,'1 kg','Farm broiler, live weight','زندہ مرغی'),
 8: ('Fresh milk','L',1,'1 litre','Unboiled','دودھ'),
 11: ('Eggs','dozen',1,'1 dozen','Farm hen','انڈے'),
 13: ('Cooking oil','L',5,'5 L tin','Dalda or similar','کھانے کا تیل'),
 16: ('Bananas','dozen',1,'1 dozen','Local','کیلے'),
 17: ('Masoor dal','kg',1,'1 kg','Washed','دال مسور'),
 21: ('Potatoes','kg',1,'1 kg','Standard PBS item','آلو'),
 22: ('Onions','kg',1,'1 kg','Standard PBS item','پیاز'),
 23: ('Tomatoes','kg',1,'1 kg','Standard PBS item','ٹماٹر'),
 24: ('Sugar','kg',1,'1 kg','Refined','چینی')}
CITIES = ['Islamabad','Rawalpindi','Lahore','Karachi','Peshawar']
FEATURES = ['change', 'previous_change','mean_gap','city_gap','range','skew']
TEST_WEEKS = VAL_WEEKS = 8
def clean(raw):
    df = raw.copy()
    df['date'] = pd.to_datetime(df.date,errors='raise')
    if df.isna().any().any() or df.duplicated(['date','city','pbs_id']).any():
        raise ValueError('Missing field or duplicate city / item / date')
    if (set(df.city)!=set(CITIES) or set(df.pbs_id)!=set(ITEMS)
          or not df.groupby('date').size().eq(len(CITIES)*len(ITEMS)).all()):
        raise ValueError('Require the complete 5 x 12 city panel per observed release')
    q = df[['min_quote','avg_quote','max_quote']].to_numpy(dtype=float)
    if not (np.isfinite(q).all() and (q>0).all() and (np.diff(q,axis=1)>=0).all()):
        raise ValueError('Invalid min / average / max')
    df[['product','unit','divisor','quote_unit','grade','urdu']] = pd.DataFrame(
        df.pbs_id.map(ITEMS).tolist(),index=df.index)
    for col, new in zip(['min_quote','avg_quote','max_quote'],['min_pkr','price_pkr','max_pkr']):
        df[new] = (df[col]/df.divisor).round(4)
    df['market'] = df.city+' (PBS urban aggregate)'
    df['source'] = 'Pakistan Bureau of Statistics, weekly SPI Appendix A'
    cols = 'date city market pbs_id product urdu grade unit price_pkr min_pkr max_pkr quote_unit avg_quote min_quote max_quote divisor source page source_url'
    return df[cols.split()].sort_values(['date','city','pbs_id']).reset_index(drop=True)

def build(df):
    # Reindex dates implicitly by exact joins, so gaps cannot masquerade as seven days.
    f = df.copy()
    key = ['date','city','pbs_id']
    for days,name in [(7,'lag1'),(14,'lag2'),(21,'lag3'),(-7,'actual')]:
        shifted = df[key+['price_pkr']].rename(columns={'price_pkr':name})
        shifted['date'] += pd.Timedelta(days=days)
        f = f.merge(shifted,on=key,how='left',validate='1:1')
    f['target_date'] = f.date + pd.Timedelta(days=7)
    p = f.price_pkr
    f['change'] = p-f.lag1
    f['previous_change'] = f.lag1-f.lag2
    f['mean4'] = (p+f.lag1+f.lag2+f.lag3)/4
    f['mean_gap'] = p-f.mean4
    f['city_gap'] = p-f.groupby(['date','pbs_id']).price_pkr.transform('median')
    f['range'] = f.max_pkr-f.min_pkr
    f['skew'] = p-(f.min_pkr+f.max_pkr)/2
    f['delta'] = f.actual-p
    return f

def candidates():
    return {'Linear regression':(LinearRegression(fit_intercept=False),FEATURES),
            'Linear momentum':(LinearRegression(fit_intercept=False),['change']),
            'Random forest':(RandomForestRegressor(n_estimators=100,min_samples_leaf=10,
                max_depth=7,random_state=235119,n_jobs=1),FEATURES)}
def score(d,y):
    return dict(n=len(d),mae=mean_absolute_error(d.actual,y),
        rmse=root_mean_squared_error(d.actual,y),r2=r2_score(d.actual,y),
        mape=100*np.mean(abs(d.actual-y)/d.actual))
def predict(model,cols,frame):
    return np.maximum(0,frame.price_pkr.to_numpy()+model.predict(frame[cols]))
def evaluate(train,hold):
    y = {'Last observed':hold.price_pkr.to_numpy(),'4-week mean':hold.mean4.to_numpy()}
    for name,(model,cols) in candidates().items():
        model.fit(train[cols],train.delta)
        y[name]=predict(model,cols,hold)
    return y,pd.DataFrame([dict(method=k,**score(hold,v)) for k,v in y.items()])
def serialize(model,cols):
    if hasattr(model,'coef_'):
        return dict(features=cols,coef=model.coef_.tolist(),bias=float(model.intercept_))
    def tree(t):
        return [t.children_left.tolist(),t.children_right.tolist(),t.feature.tolist(),
                t.threshold.tolist(),t.value.ravel().tolist()]
    return dict(features=cols,trees=[tree(t.tree_) for t in model.estimators_])
def export_csv(d,path):
    d.to_csv(path,index=False,float_format='%.6f',date_format='%Y-%m-%d',encoding='utf-8-sig')
def run():
    MODEL.mkdir(exist_ok=True)
    df = clean(pd.read_csv(DATA/'pbs_extract.csv'))
    export_csv(df, DATA/'Pakistan_Food_Prices_2026.csv')
    export_csv(df[['date','source_url']].drop_duplicates(),DATA/'sources.csv')
    full=build(df)
    eligible=full.dropna(subset=FEATURES+['actual']).copy()
    dates=sorted(eligible.target_date.unique())
    valid_start,test_start=dates[-VAL_WEEKS-TEST_WEEKS],dates[-TEST_WEEKS]
    train=eligible[eligible.target_date<valid_start]
    val=eligible[(eligible.target_date>=valid_start)&(eligible.target_date<test_start)]
    test=eligible[eligible.target_date>=test_start].copy()
    _,v=evaluate(train,val)
    # Freeze the learning algorithm before looking at the eight final target dates.
    chosen=v[v.method.isin(candidates())].sort_values('mae').iloc[0].method
    predicted,t=evaluate(pd.concat([train,val]),test)
    metrics=pd.concat([v.assign(split='validation'),t.assign(split='test')],ignore_index=True)
    export_csv(metrics,MODEL/'metrics.csv')
    test['predicted']=predicted[chosen]
    test['error']=test.predicted-test.actual
    test['abs_error']=abs(test.error)
    test['squared_error']=test.error**2
    test['abs_pct']=100*test.abs_error/test.actual
    test['naive_abs']=abs(test.price_pkr-test.actual)
    test['method']=chosen
    export_csv(test['date target_date city product unit price_pkr actual predicted error abs_error squared_error abs_pct naive_abs method'.split()],MODEL/'test_predictions.csv')
    for field in ['product','city','target_date']:
        summary=pd.DataFrame([{field:k,**score(g,g.predicted),'naive_mae':g.naive_abs.mean()} for k,g in test.groupby(field)])
        export_csv(summary,MODEL/('by_'+field+'.csv'))
    splits={s:{'n':len(g),'weeks':g.target_date.nunique(),'first':str(g.target_date.min().date()),'last':str(g.target_date.max().date())}
            for s,g in [('train',train),('validation',val),('test',test)]}
    (MODEL/'splits.json').write_text(json.dumps(splits,indent=2))
    export_csv(eligible[['date','target_date']].drop_duplicates().assign(
        split=lambda z:np.select([z.target_date<valid_start,z.target_date<test_start],['train','validation'],'test')),MODEL/'timeline.csv')
    # Refit only after scoring. No in-sample scores are used as test evidence.
    model,cols=candidates()[chosen]
    model.fit(eligible[cols],eligible.delta)
    current=full[full.date==full.date.max()].copy()
    current['estimate']=predict(model,cols,current)
    export_csv(current[['date','target_date','city','product','unit','price_pkr','estimate']+FEATURES],MODEL/'next_week.csv')
    app_model=serialize(model,cols)
    (MODEL/'fitted.json').write_text(json.dumps(app_model,separators=(',',':')))
    history={}
    for (city,pid),g in df.groupby(['city','pbs_id']):
        history.setdefault(city,{})[int(pid)]=g[['price_pkr','min_pkr','max_pkr']].to_numpy().tolist()
    payload=dict(cities=CITIES,items=ITEMS,dates=df.date.dt.strftime('%Y-%m-%d').unique().tolist(),
        sources=df.source_url.unique().tolist(),history=history,chosen=chosen,model=app_model,
        scores=t.round(4).to_dict('records'),errors=test.groupby('product').abs_error.mean().round(3).to_dict(),
        cases=test.round(4)[['city','product','target_date','actual','predicted']].assign(
            target_date=lambda z:z.target_date.dt.strftime('%Y-%m-%d')).to_dict('records'))
    (ROOT/'app'/'data.js').write_text('const DATA='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    print(splits,chosen); print(metrics.round(4).to_string(index=False))
if __name__=='__main__':
    run()
