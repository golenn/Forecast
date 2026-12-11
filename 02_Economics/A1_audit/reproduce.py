import csv, pathlib, math, statistics, zipfile
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=pathlib.Path(__file__).resolve().parent
def save(name,headers,rows):
    with (p/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(headers.split(',')); w.writerows(rows)
S=[]
def src(org,title,date,period,url,loc,typ,method,group,status='opened'):
    id=f'A1-S{len(S)+1:03}'; S.append([id,org,title,date,period,url,loc,typ,method,'2026-12-11',group,status]); return id
s1=src('UNSD','ISIC Rev.4 Section F','2008','NA','https://unstats.un.org/unsd/classifications/Econ/Detail/EN/27/F','Section F, divisions 41–43','official classification','activity classification','UNSD')
s2=src('BEA','Guide to GDP by Industry Accounts Tables','NA','NA','https://www.bea.gov/resources/guide-interactive-gdp-industry-accounts-tables','Value added, gross output, chain-type measures','official methodology','national accounts','BEA')
s3=src('Oxford Economics','Future of Construction','2021-10-14','2020–2030','https://www.oxfordeconomics.com/resource/Future-of-Construction/','report summary','original forecast','2017 prices and exchange rates','Oxford2021')
s4=src('Marsh / Oxford Economics','Global Construction Outlook','2021-09-21','2020–2030','https://www.marsh.com/en/industries/construction/insights/global-construction-outlook.html','Global outlook; regional and sector growth','coauthor forecast','same study as S003','Oxford2021')
s5=src('Oxford Economics','Global Construction Futures','2023','2022–2037','https://www.oxfordeconomics.com/resource/global-construction-futures/','report summary','original forecast','price basis not established from summary','Oxford2023')
s6=src('Росстат','Российский статистический ежегодник 2025','2025','2010–2024','https://rosstat.gov.ru/storage/mediabank/Ejegodnik_2025.pdf','табл. 18.1, с.403; 18.8, с.407','official statistics','работы в текущих ценах; индекс в сопоставимых; ввод м²','Rosstat2025')
s7=src('Росстат','Социально-экономическое положение России, январь–декабрь 2025','2026','2024–2025','https://rosstat.gov.ru/storage/mediabank/osn-12-2025.pdf','раздел 1.6, табл.1 с.88; табл.5 с.92–93','official statistics','оперативные данные и ревизии','Rosstat2026')
s8=src('US Census Bureau','Value of Construction Put in Place, December 2025','2026-02-27','2024–2025','https://www.census.gov/construction/c30/pdf/pr202512.pdf#page=7','table 4, p.7','official statistics','value put in place, current USD','Census2025')
s9=src('US Census Bureau','Construction spending October 2026','2026-12-01','2026 Jan–Oct','https://www.census.gov/construction/c30/pdf/release.pdf?partner_types=118154487330#page=1','p.1 year-to-date','official statistics','current USD, cumulative; URL may be updated','Census2026')
s10=src('BEA','2026 Annual Update of the National Economic Accounts','2026-09','2021–2025','https://apps.bea.gov/scb/issues/2026/09-september/0926-nea-annual-update.htm','tables 10 and 12, construction','official statistics','real value added and gross output changes','BEA2026')
s11=src('BEA via FRED','Real Value Added by Industry: Construction (RVAC)','2026-08 snapshot','2010–2025','https://fred.stlouisfed.org/data/RVAC','quarterly observations, SAAR','official series via distributor','chained 2017 USD, billion; prior vintage','BEA2025')
s12=src('Eurostat','Construction production (volume) index overview','NA','2020–2023','https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Construction_production_(volume)_index_overview','historical evolution; methodology','official statistics','volume index, EU','Eurostat')
s13=src('Eurostat','Production in construction, December 2025','2026-02-19','2025','https://ec.europa.eu/eurostat/web/products-euro-indicators/w/4-19022026-ap','annual average 2025; breakdown','official statistics','EU27 vs euro area','Eurostat')
s14=src('Eurostat','Production in construction, September 2026','2026-11-19','2026-09','https://ec.europa.eu/eurostat/web/products-euro-indicators/w/4-19112026-ap','EU annual/monthly comparison','official statistics','monthly volume index','Eurostat')
s15=src('NBS China','Preliminary Accounting Results of GDP for the Fourth Quarter and the Whole Year of 2025','2026-01-21','2025','https://www.stats.gov.cn/english/PressRelease/202601/t20260121_1962363.html','table, GDP and construction','official statistics','current RMB, real growth','NBSGDP')
s16=src('NBS China','National Real Estate Development and Sales in 2025','2026-01-20','2025','https://www.stats.gov.cn/english/PressRelease/202601/t20260120_1962353.html','main indicators table; notes','official statistics','developer investment and physical area','NBSRE')
s17=src('Банк России','Ключевая ставка Банка России','dynamic','2026-08-10','https://www.cbr.ru/hd_base/keyrate/','row 10.08.2026','official statistics','policy rate, percent per annum','CBR')
s18=src('European Commission','Energy renovation of buildings','NA','2030–2033','https://energy.ec.europa.eu/topics/energy-efficiency/energy-performance-buildings/energy-performance-buildings-directive/energy-renovation-buildings_en','residential and non-residential requirements','official policy','regulatory targets, not forecast','EU_EPBD')
s19=src('UK government / Experian / CPA','Monthly Statistics of Building Materials and Components, February 2020','2020-02','2020–2022','https://assets.publishing.service.gov.uk/media/5e59115886650c53a202380b/20-cs3_-_Construction_Building_Materials_-_Commentary_February_2020.pdf#page=13','pp.13–14, January forecasts','official archive of forecasts','model not disclosed in summary','UK_forecasts')
s20=src('ONS','Construction output in Great Britain: December 2022','2023-02-10','2020–2022','https://cy.ons.gov.uk/businessindustryandtrade/constructionindustry/bulletins/constructionoutputingreatbritain/constructionoutputingreatbritaindecember2022newordersandconstructionoutputpriceindicesoctobertodecember2022/pdf#page=7','p.7 figure 4; text','official statistics','annual volume growth; 2020 from figure text extraction','ONS2023')
s21=src('Росстат','Строительство','dynamic','2000–2025','https://rosstat.gov.ru/folder/14458/','historical tables XLS','official dataset route','files not retrieved','Rosstat','landing only / data unavailable')
s22=src('Eurostat','Annual production in construction (sts_copr_a)','dynamic','2010–2025','https://ec.europa.eu/eurostat/databrowser/view/STS_COPR_A/default/table','dataset ID','official dataset route','annual data not retrieved','Eurostat','landing only / data unavailable')
s23=src('UNSD','National Accounts Main Aggregates Database','dynamic','2010–2025','https://unstats.un.org/unsd/Snaama/','construction GVA; country coverage','official dataset route','access failed','UNSD','not opened')
s24=src('US Census Bureau','Historical construction spending data','dynamic','2010–2025','https://www.census.gov/construction/c30/historical_data.html','annual historical spreadsheets','official dataset route','files not retrieved','Census','landing opened / data unavailable')
s25=src('ТАСС','В России с начала года запустили свыше 23,4 млн кв. м новых проектов жилья','NA','2026 partial','https://tass.ru/nedvizhimost/28002861','title and source metadata from prior report','secondary','launches not completions; independently not reopened','TASS','prior citation metadata only')
s26=src('NBS China','2026 Jan–Oct real estate release','2026-11-16','2026 Jan–Oct','https://www.stats.gov.cn/sj/zxfb/202611/t20261116_1965840.html','release','official dataset route','opening failed; values excluded','NBSRE','not opened')
s27=src('World Bank','Urban population (% of total population)','dynamic','NA','https://data.worldbank.org/indicator/SP.URB.TOTL.IN.ZS?locations=RU','SP.URB.TOTL.IN.ZS','official dataset route','not retrieved','WDI','not verified')
C=[]; I=[]; K=[]; A=[]
def claim(q,statement,typ,geo,seg,period,sid,loc,value=None,unit='NA',grade='E2',limits='',calc='NA',status='VERIFIED'):
    cid=f'A1-C{len(C)+1:04}'; iid=f'A1-I{len(I)+1:04}' if value is not None and typ!='CALC' else 'NA'; date=';'.join(dict.fromkeys(row[3] for row in S if row[0] in sid.split(';'))) or 'NA'; C.append([cid,q,statement,typ,iid,value if value is not None else 'NA','NA','NA',unit,geo,seg,period,date,sid,loc,calc,grade,limits,status]);
    if iid!='NA': I.append([iid,statement,value,unit,'USD' if 'USD' in unit else 'RUB' if 'RUB' in unit else 'CNY' if 'CNY' in unit else 'NA','2017 chained' if 'chained' in unit else 'current' if 'current' in unit else 'NA',geo,seg,period,sid,loc,value,unit,'identity',limits]);
    return cid
def calc(q,statement,geo,seg,period,sid,formula,inputs,result,unit,limits='',aid='NA'):
    kid=f'A1-K{len(K)+1:03}'; K.append([kid,formula,';'.join(inputs),aid,result,unit,'NA','arithmetic recomputed from registry values']); return claim(q,statement,'CALC',geo,seg,period,sid,'calculation register',round(result,6),unit,'E2',limits,kid,'VERIFIED')
def q(n): return 'A1-'+n
# annual housing series
housing=[58.4,62.3,65.7,70.5,84.2,85.3,80.2,79.2,75.7,82.0,82.2,92.6,102.7,110.4,107.8,108.1]
individual=[25.5,26.8,28.4,30.7,36.2,35.2,31.8,33.0,32.4,38.5,39.8,49.1,57.2,58.7,62.3,63.5]
P=[]; hc=[]; ic=[]
for j,(h,ind) in enumerate(zip(housing,individual)):
    y=2010+j; sid=s6 if y<2025 else s7; loc='табл.18.8' if y<2025 else 'разд.1.6 табл.5'; hc.append(claim(q('Q02'),'Ввод жилья','FACT','Россия','жилье',str(y),sid,loc,h,'million m²','E3','не ВДС; возможны изменения учета')); ic.append(claim(q('Q03'),'Ввод жилья населением','FACT','Россия','индивидуальное',str(y),sid,loc,ind,'million m²','E3','не денежный объем')); P.extend([['Россия',y,'housing completions',h,'million m²',h,'million m²',sid,hc[-1],'annual physical quantity'],['Россия',y,'individual housing completions',ind,'million m²',ind,'million m²',sid,ic[-1],'annual physical quantity']])
for a,b in [(0,9),(9,15)]: calc(q('Q02'),'CAGR ввода жилья','Россия','жилье',f'{2010+a}–{2010+b}',s6+';'+s7,f'(({housing[b]}/{housing[a]})**(1/{b-a})-1)*100',[hc[a],hc[b]],((housing[b]/housing[a])**(1/(b-a))-1)*100,'%/year','физический объем, не рост ВДС')
calc(q('Q03'),'Доля индивидуального ввода в 2025','Россия','жилье','2025',s7,'63.5/108.1*100',[ic[-1],hc[-1]],63.5/108.1*100,'%')
# Rosstat work vintages
for year,val,idx,sid in [(2010,4454.156,105,s6),(2022,13149.370,107.5,s6),(2023,15244.343,109,s6),(2024,16780.080,102.1,s6),(2024,17062.4,103.8,s7),(2025,18815.1,102.5,s7)]:
    c=claim(q('Q02'),'Объем работ по виду деятельности «Строительство»','FACT','Россия','все',str(year),sid,'табл.18.1 / разд.1.6 табл.1',val,'billion current RUB','E3','редакции не склеивать'); P.append(['Россия',year,'construction work',val,'billion current RUB',val,'billion current RUB',sid,c,'vintage '+sid]); c2=claim(q('Q02'),'Индекс физического объема работ','FACT','Россия','все',str(year),sid,'табл.18.1 / разд.1.6 табл.1',idx,'previous year=100','E3','редакция '+sid); P.append(['Россия',year,'construction work real index',idx,'previous year=100',idx-100,'% yoy',sid,c2,'vintage '+sid])
# US historic real VA
raw=[[651.8,663.5,658.2,653.6],[640.1,651.2,652.4,652.1],[668.5,666.8,665.2,680.3],[689.7,691.9,704.8,703.9],[707.2,719.9,721.9,735.9],[746.1,763.3,770.8,777.4],[796.5,795.9,805.3,819.8],[836.1,833.2,837.2,854.4],[864.9,859.9,865.3,864.9],[877.3,881.5,887.6,882.7],[870.1,826.2,873.4,884.1],[894.7,902.1,883.7,859.8],[872.6,837.2,806.0,806.3],[810.8,819.0,842.3,852.2],[863.2,870.0,872.5,880.5],[882.3,890.9,889.1,885.0]]
means=list(map(statistics.mean,raw)); mc=[]
for j,vs in enumerate(raw):
    y=2010+j; ids=[]
    for k,v in enumerate(vs): ids.append(claim(q('Q02'),'Real construction GVA, quarterly SAAR','FACT','США','все',f'{y}Q{k+1}',s11,'RVAC',v,'billion chained 2017 USD','E2','архивная редакция, до ревизии сентября 2026'))
    c=calc(q('Q02'),'Среднее четырех квартальных SAAR','США','все',str(y),s11,'mean('+','.join(map(str,vs))+')',ids,means[j],'billion chained 2017 USD','архивная редакция; не актуальные уровни'); mc.append(c); P.append(['США',y,'real GVA archived',means[j],'billion chained 2017 USD',means[j]/means[0]*100,'2010=100',s11,c,'archived vintage'])
for a,b in [(0,9),(9,15)]: calc(q('Q02'),'CAGR реальной ВДС архивной редакции','США','все',f'{2010+a}–{2010+b}',s11,f'(({means[b]}/{means[a]})**(1/{b-a})-1)*100',[mc[a],mc[b]],((means[b]/means[a])**(1/(b-a))-1)*100,'%/year','не подменяет сентябрьскую ревизию 2026')
real=[2.6,-6.3,-1.0,5.2,-0.2]; gross=[1.6,-3.4,4.0,5.2,-1.8]; rc=[]
for y,r,g in zip(range(2021,2026),real,gross):
    for met,v,t in [('real GVA growth',r,'табл.10'),('real gross output growth',g,'табл.12')]:
        c=claim(q('Q02'),met,'FACT','США','все',str(y),s10,t,v,'% yoy','E3','September 2026 vintage'); P.append(['США',y,met,v,'% yoy',v,'% yoy',s10,c,'September 2026 vintage']);
        if met=='real GVA growth': rc.append(c)
claim(q('Q02'),'Доля строительства в ВВП США','FACT','США','все','2025',s10,'табл.10',4.3,'%','E3')
# US segment data
us=[('Total',2164373,2194752),('Residential',917389,940671),('Nonresidential',1246985,1254081),('Lodging',24140,24353),('Office',106399,104374),('Commercial',121979,132345),('Health care',69101,69036),('Educational',138089,138223),('Religious',4900,4219),('Public safety',19543,18622),('Amusement',43225,40963),('Transportation',68410,65683),('Communication',29483,29553),('Power',158253,155898),('Highway and street',142981,144406),('Sewage and waste disposal',52527,46136),('Water supply',35219,32887),('Conservation and development',12333,11653),('Manufacturing',220401,235730),('Public',516844,498708),('Private',1647529,1696044),('Private residential',905154,929547),('Private new single family',419636,433280),('Private new multifamily',114593,125113)]
US=[]; usids={}
for name,v,w in us:
    ids=[claim(q('Q03'),f'Value put in place: {name}','FACT','США',name,str(y),s8,'table 4',x,'million current USD','E3','preliminary vintage; categories overlap') for y,x in [(2025,v),(2024,w)]]; usids[name]=ids; d=(v/w-1)*100; cid=calc(q('Q03'),f'Номинальное изменение: {name}','США',name,'2024–2025',s8,f'({v}/{w}-1)*100',ids,d,'%','не реальный рост'); US.append([name,w,v,round(d,3),round(v/us[0][1]*100,3),';'.join(ids),cid,s8])
for y,v in [(2025,1841.9),(2024,1895.5)]: pass
claim(q('Q02'),'Construction spending Jan–Oct','FACT','США','все','2026 Jan–Oct',s9,'p.1',1841.9,'billion current USD','E3','YTD, не SAAR')
claim(q('Q02'),'Construction spending Jan–Oct comparator','FACT','США','все','2025 Jan–Oct',s9,'p.1',1895.5,'billion current USD','E3','YTD')
claim(q('Q02'),'Construction spending change Jan–Oct','FACT','США','все','2026 Jan–Oct',s9,'p.1',-2.8,'% yoy nominal','E3','±1.0 percentage point')
# China and EU
cn_gdp=claim(q('Q02'),'GDP','FACT','Китай','все','2025',s15,'GDP table',1401879,'100 million current CNY','E3'); cn_va=claim(q('Q02'),'Construction value added','FACT','Китай','все','2025',s15,'GDP table',86425,'100 million current CNY','E3'); calc(q('Q02'),'Доля строительства в ВВП','Китай','все','2025',s15,'86425/1401879*100',[cn_gdp,cn_va],86425/1401879*100,'%'); claim(q('Q02'),'Real construction GVA growth','FACT','Китай','все','2025',s15,'GDP table',-1.1,'% yoy','E3'); claim(q('Q04'),'Real GDP growth','FACT','Китай','все','2025',s15,'GDP table',5.0,'% yoy','E3')
CN=[]
for name,val,unit,yoy in [('Developer investment',82788,'100 million current CNY',-17.2),('Residential investment',63514,'100 million current CNY',-16.3),('Office investment',3203,'100 million current CNY',-22.8),('Commercial investment',5947,'100 million current CNY',-14.0),('Starts total',58770,'10000 m²',-20.4),('Residential starts',42984,'10000 m²',-19.8),('Completions total',60348,'10000 m²',-18.1),('Residential completions',42830,'10000 m²',-20.2),('Sold floor area',88101,'10000 m²',-8.7),('Completed unsold floor area',76632,'10000 m²',1.6)]:
    c=claim(q('Q03'),name,'FACT','Китай','девелоперы','2025',s16,'main indicators table',val,unit,'E3','охват девелоперов, не вся отрасль'); d=claim(q('Q03'),name+' change','FACT','Китай','девелоперы','2025',s16,'main indicators table',yoy,'% yoy','E3','NBS comparable basis'); CN.append([name,val,unit,yoy,c,d,s16])
for name,v in [('Domestic loans',-7.3),('Personal mortgage loans',-17.8),('Deposits and advance receipts',-16.2)]: claim(q('Q04'),name+' received by developers, change','FACT','Китай','девелоперы','2025',s16,'funds table',v,'% yoy','E3','потоки финансирования, не кредитный портфель')
for name,per,v,sid in [('EU construction output', '2020',-5.6,s12),('EU annual construction output','2025',0.5,s13),('Euro area annual construction output','2025',0,s13),('EU construction output','2026-09',-1.4,s14),('EU building construction','2026-09',-3.8,s14),('EU civil engineering','2026-09',-1.7,s14),('EU specialised activities','2026-09',-1.3,s14)]:
    c=claim(q('Q02'),name,'FACT','ЕС','все',per,sid,'annual / monthly comparison',v,'% yoy','E2','2026: месяц, не YTD'); P.append(['ЕС',per,name,v,'% yoy',v,'% yoy',sid,c,'monthly or annual as specified'])
claim(q('Q04'),'Ключевая ставка на 10.08.2026','FACT','Россия','все','2026-08-10',s17,'daily row',14,'% annual','E3','не значение на 11 декабря')
for name,v,per in [('Worst-performing nonresidential buildings threshold',16,'2030'),('Worst-performing nonresidential buildings threshold',26,'2033'),('Average residential primary energy use reduction vs 2020',16,'2030')]: claim(q('Q04'),name,'TARGET','ЕС','здания',per,s18,'renovation requirements',v,'%','E3','национальная реализация и исключения; не прогноз спроса')
# forecasts
f0=claim(q('Q06'),'Global construction output estimate','EST','Мир','все','2020',s3,'summary',10.7,'trillion USD, 2017 prices/FX','E2'); f1=claim(q('Q06'),'Global construction output forecast','FORECAST','Мир','все','2025',s3,'summary',13.3,'trillion USD, 2017 prices/FX','E2'); f2=claim(q('Q06'),'Global construction output forecast','FORECAST','Мир','все','2030',s3,'summary',15.2,'trillion USD, 2017 prices/FX','E2'); f3=claim(q('Q06'),'Global construction output estimate','EST','Мир','все','2022',s5,'summary',9.7,'trillion USD, price base unverified','E2'); f4=claim(q('Q06'),'Global construction output forecast','FORECAST','Мир','все','2037',s5,'summary',13.9,'trillion USD, price base unverified','E2')
g1=(15.2/10.7)**.1-1; g2=(13.9/9.7)**(1/15)-1
calc(q('Q06'),'Implied CAGR Oxford 2021','Мир','все','2020–2030',s3,'((15.2/10.7)**(1/10)-1)*100',[f0,f2],g1*100,'%/year','endpoint-based'); calc(q('Q06'),'Implied CAGR Oxford 2023','Мир','все','2022–2037',s5,'((13.9/9.7)**(1/15)-1)*100',[f3,f4],g2*100,'%/year','not a comparable revision of level')
claim(q('Q03'),'Residential share of global construction','EST','Мир','жилье','2020',s4,'sector breakdown',44,'%','E2','2020 only'); claim(q('Q06'),'Four countries share of projected growth','FORECAST','Мир','все','2020–2030',s4,'regional growth',58.3,'%','E2','China India US Indonesia combined'); claim(q('Q06'),'Residential growth forecast','FORECAST','Мир','жилье','2021',s4,'sector growth',7.1,'% yoy','E2'); claim(q('Q06'),'Infrastructure growth forecast','FORECAST','Мир','инфраструктура','2021',s4,'sector growth',6.8,'% yoy','E2')
F=[]
actual={2020:-14.7,2021:12.8,2022:5.6}; ac={y:claim(q('Q05'),'GB all construction output real annual growth','FACT','Великобритания (GB)','все',str(y),s20,'p.7 figure 4/text',v,'% yoy','E2' if y==2020 else 'E3','2020 figure text extraction; outside core geography') for y,v in actual.items()}
for org,y,v in [('Experian',2020,-.1),('Experian',2021,2.1),('Experian',2022,2.9),('CPA',2020,-.3),('CPA',2021,1.2)]:
    c=claim(q('Q05'),org+' forecast all construction output growth','FORECAST','Великобритания (GB)','все',str(y),s19,'pp.13–14',v,'% yoy','E2','forecast model not disclosed; Jan 2020 vintage'); e=actual[y]-v; k=calc(q('Q05'),'Forecast error '+org,'Великобритания (GB)','все',str(y),s19+';'+s20,f'{actual[y]}-({v})',[c,ac[y]],e,'percentage points','same metric; common pandemic shock'); F.append([org,'2020-01',y,v,actual[y],round(e,2),c,ac[y],k,'forecast method/assumptions not fully disclosed',s19,s20])
A.append(['A1-A001','Условный индекс 2026=100; темпы Oxford endpoint CAGR как иллюстративные ориентиры, не прогноз на 2040','сравнение разных темпов без склейки уровней',round((g2-.01)*100,4),round(g2*100,4),round(g1*100,4),'%/year',s3+';'+s5,'scenario values','±1 п.п. к g2 — произвольный стресс, не оцененная эластичность','не учитывает макроусловия и не задает вероятности'])
SC=[]
for label,g in [('stress lower',g2-.01),('Oxford2023 implied',g2),('Oxford2021 implied',g1),('stress upper',g2+.01)]:
    for y in [2030,2035,2040]:
        v=100*(1+g)**(y-2026); c=calc(q('Q06'),'Условный индекс '+label,'Мир','все',str(y),s3+';'+s5,f'100*(1+{g})**({y}-2026)',[f0,f2,f3,f4],v,'index 2026=100','hypothetical constant rates, not forecast','A1-A001'); SC.append([label,round(g*100,5),y,round(v,3),c,'conditional calculation'])
# write registers
save('sources.csv','source_id,organization,title,publication_date,data_period,url_or_doi,locator,source_type,method,access_date,provenance_group,access_status',S)
save('claims.csv','claim_id,question_id,statement,claim_type,indicator_id,value,lower,upper,unit,geography,segment,period,publication_date,source_ids,locator,calculation_id,evidence_grade,limitations,audit_status',C)
save('indicators.csv','indicator_id,definition,original_value,original_unit,currency,price_base,geography,segment,period,source_id,locator,normalized_value,normalized_unit,normalization_formula,limitations',I)
save('calculations.csv','calculation_id,formula,input_claim_ids,assumptions_ids,result,unit,range,checks',K)
save('assumptions.csv','assumption_id,statement,rationale,lower,base,upper,unit,source_ids,affected_claims,sensitivity,limitations',A)
save('annual_panel.csv','geography,period,indicator,original_value,original_unit,normalized_value,normalized_unit,source_id,claim_id,limitations',P)
save('us_segments.csv','segment,2024_million_USD,2025_million_USD,nominal_change_pct,share_total_pct,input_claim_ids,calc_claim_id,source_id',US)
save('china_segments.csv','indicator,original_value,unit,yoy_pct,level_claim_id,growth_claim_id,source_id',CN)
save('forecast_backtest.csv','publisher,forecast_vintage,target_year,forecast_pct,actual_pct,actual_minus_forecast_pp,forecast_claim,actual_claim,error_claim,limitations,forecast_source,actual_source',F)
save('conditional_scenarios.csv','scenario,growth_pct,year,index,claim_id,status',SC)
# Charts
plt.rcParams.update({'font.size':10,'figure.dpi':150}); fig,ax=plt.subplots(figsize=(8,4)); ax.bar(range(2021,2026),real,label='Real GVA'); ax.plot(range(2021,2026),gross,marker='o',label='Real gross output'); ax.axhline(0,color='gray',linewidth=.8); ax.set(ylabel='% year on year',title='US construction: revised real growth (BEA, September 2026)'); ax.legend(); fig.tight_layout(); fig.savefig(p/'real_growth_US.png'); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4)); ax.plot(range(2010,2026),housing,marker='o',label='All housing'); ax.plot(range(2010,2026),individual,marker='o',label='Individual housing'); ax.set(ylabel='million m²',title='Russia: housing completions (Rosstat)'); ax.legend(); fig.tight_layout(); fig.savefig(p/'housing_RU.png'); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4)); names=['Residential','Manufacturing','Power','Highway and street','Commercial','Office']; vals=[next(x[1] for x in us if x[0]==n)/1000 for n in names]; ax.barh(names[::-1],vals[::-1]); ax.set(xlabel='billion current USD',title='US construction spending, selected categories, 2025'); fig.tight_layout(); fig.savefig(p/'segments_US.png'); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4));
for name,g in [('Stress lower',g2-.01),('Oxford 2023 implied',g2),('Oxford 2021 implied',g1)]: ax.plot(range(2026,2041),[100*(1+g)**(y-2026) for y in range(2026,2041)],label=name)
ax.set(ylabel='conditional index (2026=100)',title='Illustrative constant-rate trajectories, not forecasts'); ax.legend(); fig.tight_layout(); fig.savefig(p/'conditional_index.png'); plt.close(fig)
print('claims',len(C),'sources',len(S),'calc',len(K),'housing CAGR',((housing[9]/housing[0])**(1/9)-1)*100,((housing[-1]/housing[9])**(1/6)-1)*100,'US',((means[9]/means[0])**(1/9)-1)*100,((means[-1]/means[9])**(1/6)-1)*100,'global',g1,g2)
