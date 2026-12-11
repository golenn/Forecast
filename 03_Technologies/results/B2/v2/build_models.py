import csv, math
from pathlib import Path
import numpy as np
import numpy_financial as nf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent
plt.rcParams['font.family']='DejaVu Sans'
def save(name,rows):
    with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def pb(flows):
    c=flows[0]
    for t,x in enumerate(flows[1:],1):
        if c<0 and c+x>=0 and x>0:return t-1-c/x
        c+=x
    return None
# Все параметры — условные (HYP), млн RUB в постоянных ценах 2026, без налогов и финансирования.
# BIM: единица = один строительный проект; FDD = одно здание/год. 
models={
 'B2-M01':dict(name='BIM/CDE',cap=dict(software=.6,integration=1.1,training=.7,equipment=.3,transition=.3),fixed=dict(licenses=.55,admin=.4,maintenance=.25,security=.15,training=.15),variable=.08,base=(8, .42, .65),low=(4,.25,.35),high=(12,.60,.85)),
 'B2-M02':dict(name='FDD / мониторинг эксплуатации',cap=dict(sensors=1.3,integration=.9,commissioning=.6,training=.2,transition=.2),fixed=dict(licenses=.35,maintenance=.25,security=.15,staff=.25,training=.1),variable=.09,base=(10,.45,.75),low=(6,.25,.5),high=(15,.6,.9))}
N=5;r=.12;ramp=[.6,.85,1,1,1]
# g: валовые потенциально устранимые потери (BIM: переделки; FDD: энергия), q: доля фактически монетизируемой экономии.
def evaluate(m,v,g,q,rate=r,capmult=1,fixmult=1):
    cap=sum(m['cap'].values())*capmult; fixed=sum(m['fixed'].values())*fixmult; var=m['variable']; flows=[-cap]; benefits=[0];costs=[cap]
    for a in ramp:
        benefits.append(v*g*q*a);costs.append(fixed+v*var*a);flows.append(benefits[-1]-costs[-1])
    disc=[x/(1+rate)**t for t,x in enumerate(flows)]; ann=sum(1/(1+rate)**t for t in range(1,N+1)); ar=sum(a/(1+rate)**t for t,a in enumerate(ramp,1)); margin=g*q-var
    irr=nf.irr(flows)
    return dict(capex=cap,annual_fixed=fixed,variable_per_unit=var,benefits=sum(benefits),costs=sum(costs),ROI=(sum(benefits)-sum(costs))/sum(costs),NPV=sum(disc),IRR=float(irr) if np.isfinite(irr) else None,payback=pb(flows),discounted_payback=pb(disc),break_even_volume=(cap+fixed*ann)/(margin*ar) if margin>0 else None,break_even_gross_saving=(var+(cap+fixed*ann)/(v*ar))/q,break_even_q=(var+(cap+fixed*ann)/(v*ar))/g,max_capex=(v*margin*ar-fixed*ann),max_fixed=(v*margin*ar-cap)/ann,flows=flows,benefit_t=benefits,cost_t=costs)
def fmt(x):return 'NA' if x is None else round(x,8) if isinstance(x,(float,np.floating)) else x
rows=[];cash=[];sens=[]
for id,m in models.items():
    for sc in ['low','base','high']:
        v,g,q=m[sc]; e=evaluate(m,v,g,q)
        rows.append(dict(model_id=id,model=m['name'],scenario=sc,unit='млн RUB 2026',volume=v,gross_saving_per_unit=g,realized_share=q,discount_rate=r,horizon=N,**{k:fmt(x) for k,x in e.items() if not isinstance(x,list)}))
        for t,(x,b,c) in enumerate(zip(e['flows'],e['benefit_t'],e['cost_t'])):
            cash.append(dict(model_id=id,scenario=sc,year=t,utilization=0 if t==0 else ramp[t-1],benefit=fmt(b),cost=fmt(c),net=fmt(x),discounted=fmt(x/(1+r)**t),cumulative=fmt(sum(e['flows'][:t+1]))))
    v,g,q=m['base']; vs=range(2,19); qs=np.arange(.2,1.001,.05); Z=[];T=[]
    for qq in qs:
        zz=[];tt=[]
        for vv in vs:
            e=evaluate(m,vv,g,qq);zz.append(e['NPV']);tt.append(e['payback'] if e['payback'] is not None else np.nan)
            sens.append(dict(model_id=id,kind='grid',volume=vv,gross_saving=g,realized_share=fmt(qq),discount_rate=r,capex_multiplier=1,fixed_multiplier=1,NPV=fmt(e['NPV']),payback=fmt(e['payback']),discounted_payback=fmt(e['discounted_payback']),IRR=fmt(e['IRR'])))
        Z.append(zz);T.append(tt)
    for key in ['volume','gross_saving','realized_share','discount_rate','capex_multiplier','fixed_multiplier']:
        for mult in [.9,1.1]:
            args=dict(v=v,g=g,q=q,rate=r,capmult=1,fixmult=1);k={'volume':'v','gross_saving':'g','realized_share':'q','discount_rate':'rate','capex_multiplier':'capmult','fixed_multiplier':'fixmult'}[key];args[k]*=mult
            e=evaluate(m,**args);sens.append(dict(model_id=id,kind=key+str(mult),volume=args['v'],gross_saving=args['g'],realized_share=args['q'],discount_rate=args['rate'],capex_multiplier=args['capmult'],fixed_multiplier=args['fixmult'],NPV=fmt(e['NPV']),payback=fmt(e['payback']),discounted_payback=fmt(e['discounted_payback']),IRR=fmt(e['IRR'])))
    for data,filename,title,cmap,lab in [(Z,'npv','NPV: млн руб.','RdYlGn','NPV, млн руб.'),(T,'payback','Простая окупаемость, лет','viridis_r','лет (белое: нет за 5 лет)')]:
        fig,ax=plt.subplots(figsize=(8,5)); im=ax.imshow(np.array(data),origin='lower',aspect='auto',extent=[min(vs)-.5,max(vs)+.5,qs[0]-.025,qs[-1]+.025],cmap=cmap); ax.scatter([v],[q],marker='x',s=90,c='black',label='base'); ax.set(xlabel='Проектов / зданий в год',ylabel='Доля монетизации',title=m['name']+' — '+title); ax.legend(loc='upper left');fig.colorbar(im,ax=ax,label=lab);fig.tight_layout();fig.savefig(P/f'{id}_{filename}.png',dpi=180);plt.close(fig)
    # IRR independent of discount rate, NPV at IRR zero, payback not projected past horizon.
    a=evaluate(m,v,g,q,.08);b=evaluate(m,v,g,q,.2);assert abs(a['IRR']-b['IRR'])<1e-10
    for sc in ['low','base','high']:
        x=evaluate(m,*m[sc]);assert abs(sum(x['flows'])-(x['benefits']-x['costs']))<1e-9
        if x['IRR'] is not None:assert abs(nf.npv(x['IRR'],x['flows']))<1e-7
save('economic_models.csv',rows);save('cashflows.csv',cash);save('sensitivity.csv',sens)
# Visual evidence: same ratio direction, separate operation types. Exclude portfolios/estimates and non-comparable metrics.
with (P/'case_effects.csv').open(encoding='utf-8-sig') as f: cases=list(csv.DictReader(f))
sel=[x for x in cases if x['plot_group'] in ('robot_task_cost','bridge_inspection_cost')]
fig,axs=plt.subplots(1,2,figsize=(12,5),sharey=True)
for ax,group,title in zip(axs,['robot_task_cost','bridge_inspection_cost'],['Роботы: стоимость отдельной операции','БПЛА: стоимость обследования моста']):
    data=[x for x in sel if x['plot_group']==group]
    for i,x in enumerate(data):
        p=float(x['relative_saving_pct']);grade=int(x['evidence_grade'][1:]);ax.scatter(p,grade,s=75,marker='o' if p>=0 else 's');ax.annotate(x['short_name'],(p,grade),xytext=(0,8+(i%3)*12),textcoords='offset points',ha='center',fontsize=8)
    ax.axvline(0,c='gray',ls='--');ax.set(xlabel='Снижение затрат, % (минус = рост затрат)',title=title,ylim=(.7,3.8),yticks=[1,2,3]);ax.grid(alpha=.2)
axs[0].set_ylabel('Качество источника E (не причинность)');fig.suptitle('B2: сопоставление внутри групп, не общий рейтинг технологий');fig.tight_layout();fig.savefig(P/'evidence_matrix.png',dpi=180);plt.close(fig)
print('models verified',len(rows),len(cash),len(sens))
