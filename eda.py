"""Descriptive plots and diagnostics for the PDF and viva. Outputs are Matplotlib figures."""
from pathlib import Path
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
R=Path(__file__).resolve().parent
E=R/'docs'/'figures';E.mkdir(exist_ok=True)
d=pd.read_csv(R/'data'/'Pakistan_Food_Prices_2026.csv',parse_dates=['date'])
e=pd.read_csv(R/'model'/'test_predictions.csv',parse_dates=['target_date'])
d['week_change']=d.price_pkr/d.set_index(['city','product','date']).price_pkr.reindex(
    pd.MultiIndex.from_arrays([d.city,d['product'],d.date-pd.Timedelta(days=7)])).to_numpy()-1
d[d.week_change.abs()>=.25].sort_values('week_change').to_csv(E/'large_moves.csv',index=False)
print('Absolute weekly moves of at least 25%',d.week_change.abs().ge(.25).sum(),'of',d.week_change.notna().sum())
print(d.groupby('product').week_change.apply(lambda x:x.abs().mean()*100).sort_values())
print(d.loc[d.price_pkr[d['product']=='Tomatoes'].idxmax(),['date','city','price_pkr']])
d.groupby(['product','unit']).price_pkr.agg(['size','min','median','max']).to_csv(E/'distribution.csv')
mpl.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
 'axes.edgecolor':'#c8d4cd','axes.labelcolor':'#34564d','axes.titlecolor':'#113f36','axes.titleweight':'bold',
 'xtick.color':'#38554c','ytick.color':'#38554c','xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True})
green='#05775a';orange='#ce5a17';muted='#587588'
def finish(fig,name):
    fig.tight_layout(pad=.7)
    fig.savefig(E/(name+'.png'),dpi=190,bbox_inches='tight')
    plt.close(fig)
fig,ax=plt.subplots(figsize=(10.5,4.05))
for c,color in zip(['Islamabad','Rawalpindi','Lahore','Karachi','Peshawar'],[green,'#9a99be','#5278b0',orange,'#c4933a']):
    g=d[(d.city==c)&(d['product']=='Tomatoes')]
    ax.plot(g.date,g.price_pkr,label=c,lw=2 if c in ['Islamabad','Karachi'] else 1.45,color=color)
ax.grid(axis='y',color='#dee9e3');ax.set_ylabel('PKR per kg')
ax.xaxis.set_major_locator(mpl.dates.MonthLocator(interval=1));ax.xaxis.set_major_formatter(mpl.dates.DateFormatter('%b'))
ax.legend(ncol=5,loc='upper center',bbox_to_anchor=(.5,1.16),frameon=False,fontsize=10)
finish(fig,'tomatoes')
fig,(a,b)=plt.subplots(1,2,figsize=(10.3,4.4),gridspec_kw={'width_ratios':[1.2,1]})
g=e[(e.city=='Karachi')&(e['product']=='Tomatoes')]
for col,name,color in [('actual','Actual',green),('predicted','Forecast',orange)]:
    a.plot(range(8),g[col],label=name,color=color,marker='o',lw=2.5)
a.set_xticks(range(8),[v.strftime('%d %b') for v in g.target_date],rotation=38,ha='right',fontsize=9)
a.set_ylabel('PKR per kg');a.set_title('Karachi tomatoes',pad=18);a.legend(frameon=False,loc='upper right');a.grid(axis='y',color='#dee9e3')
g=e.groupby('product').abs_error.mean().sort_values().tail(6)
b.barh(g.index,g.values,color=[muted]*5+[green],height=.5);b.set_xlim(0,43);b.set_title('Largest mean absolute errors',pad=18)
b.set_xlabel('PKR per listed unit');b.grid(axis='x',color='#dee9e3')
for i,x in enumerate(g):b.text(x+.7,i,f'{x:.2f}',va='center',fontsize=10)
finish(fig,'errors')
fig,ax=plt.subplots(figsize=(10.3,3.4))
p=d[d.date==d.date.max()].pivot(index='city',columns='product',values='price_pkr')
q={'Wheat flour':5,'Basmati rice':2,'Cooking oil':1,'Eggs':1,'Tomatoes':1}
cost=(p[list(q)]*pd.Series(q)).sum(axis=1).sort_values(ascending=False)
print(cost);ax.barh(cost.index,cost.values,height=.55,color=[muted]*4+[green]);ax.set_xlim(0,3000)
ax.grid(axis='x',color='#dee9e3');ax.set_xlabel('PKR per sample basket')
for i,x in enumerate(cost):ax.text(x+33,i,f'{x:,.2f}',va='center')
finish(fig,'basket')
