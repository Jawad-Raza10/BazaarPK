// Run the exported scikit-learn regressor offline, without accessing future prices.
function forecast(D,city,id){
  const h=D.history[city][id], [now,lo,hi]=h.at(-1);
  const [p1,p2,p3]=[2,3,4].map(i=>h.at(-i)[0]);
  const median=D.cities.map(c=>D.history[c][id].at(-1)[0]).sort((a,b)=>a-b)[2];
  const f={change:now-p1,previous_change:p1-p2,mean_gap:now-(now+p1+p2+p3)/4,
    city_gap:now-median,range:hi-lo,skew:now-(lo+hi)/2};
  const model=D.model, x=model.features.map(k=>f[k]);
  function leaf([left,right,feature,cut,value]){
    let i=0;
    while(left[i]!==-1) i=Math.fround(x[feature[i]])<=cut[i]?left[i]:right[i];
    return value[i];
  }
  const change=model.coef?x.reduce((s,v,i)=>s+v*model.coef[i],model.bias)
    :model.trees.map(leaf).reduce((a,b)=>a+b,0)/model.trees.length;
  return Math.max(0,now+change);
}
