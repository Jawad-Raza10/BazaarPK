"""Regenerate a portable PBIP using PBIR + TMSL and an embedded Power Query snapshot.
Back up any Power BI Desktop edits before running this script.
"""
from pathlib import Path
import json,base64,zlib
import pandas as pd
R=Path(__file__).resolve().parent
B=R/'powerbi'
REPORT=B/'BazaarPK.Report'; MODEL=B/'BazaarPK.SemanticModel'; F=REPORT/'definition'
BASE='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'
def dump(f,o):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(o,indent=2,ensure_ascii=False),encoding='utf8')
def schema(s):
    return {'$schema':BASE+s+'/schema.json'}
def build():
    raw=pd.read_csv(R/'data/Pakistan_Food_Prices_2026.csv')
    t=pd.read_csv(R/'model/test_predictions.csv')
    df=raw[['date','city','product','unit','price_pkr','min_pkr','max_pkr']].copy()
    df.columns=['Week','City','Product','Unit','Price','Minimum','Maximum']
    df['Food']=df.Product+' ('+df.Unit+')'
    df=df.merge(t[['target_date','city','product','predicted','abs_error','squared_error','naive_abs']].set_axis(
        ['Week','City','Product','Estimate','AbsoluteError','SquaredError','BaselineError'],axis=1),
        how='left',on=['Week','City','Product'],validate='1:1')
    df['Period']=df.Estimate.notna().map({True:'Test',False:'History'})
    df.to_csv(B/'Prices.csv',index=False,encoding='utf-8-sig')
    fields=list(df.columns)
    numeric=['Price','Minimum','Maximum','Estimate','AbsoluteError','SquaredError','BaselineError']
    packed=zlib.compress(df.to_json(orient='values',double_precision=9).encode(),level=9,wbits=-15)
    payload=base64.b64encode(packed).decode()
    chunks=', '.join('"'+payload[i:i+10000]+'"' for i in range(0,len(payload),10000))
    conversions=', '.join('{"'+k+'", '+('type number' if k in numeric else 'type text')+'}' for k in fields)
    expr=['let','    Encoded = Text.Combine({'+chunks+'}),',
          '    Rows = Json.Document(Binary.Decompress(Binary.FromText(Encoded, BinaryEncoding.Base64), Compression.Deflate)),',
          '    Raw = Table.FromRows(Rows, {'+', '.join(json.dumps(k) for k in fields)+'}),',
          '    Typed = Table.TransformColumnTypes(Raw, {'+conversions+'}, "en-US")','in','    Typed']
    (B/'EmbeddedQuery.pq').write_text('\n'.join(expr),encoding='utf8')
    measures={'Observations':'COUNTROWS(Prices)','Cities':'DISTINCTCOUNT(Prices[City])','Foods':'DISTINCTCOUNT(Prices[Food])',
              'Releases':'DISTINCTCOUNT(Prices[Week])','Test rows':'COUNT(Prices[Estimate])',
              'Mean price':'IF(HASONEVALUE(Prices[Food]), AVERAGE(Prices[Price]), BLANK())',
              'Latest price':'CALCULATE([Mean price], KEEPFILTERS(Prices[Week] = MAX(Prices[Week])))',
              'Actual PKR':'IF(HASONEVALUE(Prices[Food]), CALCULATE(AVERAGE(Prices[Price]), Prices[Period] = "Test"), BLANK())',
              'Forecast PKR':'IF(HASONEVALUE(Prices[Food]), AVERAGE(Prices[Estimate]), BLANK())',
              'Model MAE':'AVERAGE(Prices[AbsoluteError])',
              'Baseline MAE':'AVERAGE(Prices[BaselineError])',
              'Model RMSE':'SQRT(AVERAGE(Prices[SquaredError]))',
              'Observed tomatoes':'CALCULATE(AVERAGE(Prices[Price]), KEEPFILTERS(Prices[Product] = "Tomatoes"))',
              'Test actual':'CALCULATE(AVERAGE(Prices[Price]), Prices[Period] = "Test", KEEPFILTERS(Prices[Product] = "Tomatoes"))',
              'Test prediction':'CALCULATE(AVERAGE(Prices[Estimate]), KEEPFILTERS(Prices[Product] = "Tomatoes"))'}
    (B/'Measures.dax').write_text('\n\n'.join(k+' = '+v for k,v in measures.items()),encoding='utf8')
    cols=[{'name':k,'dataType':'double' if k in numeric else 'string','sourceColumn':k,'summarizeBy':'none'} for k in fields]
    mlist=[{'name':k,'expression':v,'formatString':'#,0' if k in list(measures)[:5] else '#,0.00'} for k,v in measures.items()]
    dump(MODEL/'definition.pbism',{'version':'1.0','settings':{}})
    dump(MODEL/'model.bim',{'name':'BazaarPK','compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3',
      'sourceQueryCulture':'en-US','tables':[{'name':'Prices','columns':cols,'measures':mlist,
      'partitions':[{'name':'Prices','mode':'import','source':{'type':'m','expression':expr}}]}]}})
    dump(B/'BazaarPK.pbip',{'version':'1.0','artifacts':[{'report':{'path':REPORT.name}}],'settings':{'enableAutoRecovery':True}})
    dump(REPORT/'definition.pbir',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json',
      'version':'4.0','datasetReference':{'byPath':{'path':'../'+MODEL.name}}})
    dump(F/'version.json',{**schema('versionMetadata/1.0.0'),'version':'2.0.0'})
    dump(F/'report.json',{**schema('report/2.1.0'),'themeCollection':{'baseTheme':{'name':'CY24SU06','reportVersionAtImport':'5.55','type':'SharedResources'}}})
    pages=['a01b01234567890abcdef'[:20],'b02b01234567890abcdef'[:20]]
    dump(F/'pages/pages.json',{**schema('pagesMetadata/1.0.0'),'pageOrder':pages,'activePageName':pages[0]})
    for i,page in enumerate(pages):
        folder=F/'pages'/page
        dump(folder/'page.json',{**schema('page/2.0.0'),'name':page,'displayName':['01  Food prices','02  Forecast errors'][i],
            'displayOption':'FitToPage','height':780,'width':1320})
        # Dimension roles use PBIR column projections. Every numeric role references an explicit measure.
        counter=0
        def viz(typ,title,rect,**roles):
            nonlocal counter
            counter+=1
            def proj(k):
                return {'field':{'Measure' if k in measures else 'Column':{'Expression':{'SourceRef':{'Entity':'Prices'}},'Property':k}},'queryRef':'Prices.'+k,'nativeQueryRef':k}
            def literal(val):return {'expr':{'Literal':{'Value':val}}}
            x,y,w,h=rect;name=f'{i+1:010x}{counter:010x}'
            v={'visualType':typ,'query':{'queryState':{role:{'projections':[proj(k) for k in keys]} for role,keys in roles.items()}},
               'visualContainerObjects':{'title':[{'properties':{'show':literal('true'),'text':literal("'"+title+"'"),'fontSize':literal('13D')}}]},
               'drillFilterOtherVisuals':True}
            dump(folder/'visuals'/name/'visual.json',{**schema('visualContainer/2.0.0'),'name':name,
                'position':dict(x=x,y=y,z=counter*1000,width=w,height=h,tabOrder=counter*1000),'visual':v})
        viz('slicer','City',(12,12,200,186),Values=['City'])
        viz('slicer','Food and unit',(12,210,200,554),Values=['Food'])
        cards=[['Observations','Releases','Foods','Cities'],['Test rows','Model MAE','Baseline MAE','Model RMSE']][i]
        for j,m in enumerate(cards):viz('card',m,(225+271*j,12,259,132),Values=[m])
        if i==0:
            viz('lineChart','Tomatoes by week and city (PKR/kg)',(225,154,1075,300),Category=['Week'],Series=['City'],Y=['Observed tomatoes'])
            viz('tableEx','City averages over the selected weeks (PKR)',(225,466,621,300),Values=['Food','City','Mean price','Latest price'])
            viz('clusteredBarChart','Latest city mean (PKR, select one food)',(857,466,443,300),Category=['City'],Y=['Latest price'])
        else:
            viz('lineChart','Tomatoes on test dates (PKR/kg, clear food filter)',(225,154,1075,291),Category=['Week'],Y=['Test actual','Test prediction'])
            viz('clusteredBarChart','Absolute error by food (PKR per unit)',(225,458,581,308),Category=['Food'],Y=['Model MAE','Baseline MAE'])
            viz('tableEx','Test results by city (PKR per unit)',(818,458,482,308),Values=['City','Test rows','Model MAE','Model RMSE'])
    theme={'name':'BazaarPK','dataColors':['#08795D','#D17522','#546FC7','#B24764','#5E946E'],'background':'#FFFFFF','foreground':'#143D33','tableAccent':'#08795D'}
    dump(B/'BazaarPK-theme.json',theme)
    assert len(df)==2940 and df.Estimate.count()==480
    print('PBIP generated. Open in Power BI Desktop, refresh, verify and Save As PBIX.')
if __name__=='__main__':build()
