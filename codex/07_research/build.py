from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import csv
import json
import re
import sys

OUT=Path(__file__).resolve().parent
payload=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
original=payload['original']
assert original['nameMapping']['columnNameMappings']['856']=='機車'
assert original['nameMapping']['codeListMappings']['78']['nameMappings']['1173']=='電能'
(OUT/'motc_snapshot.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
LINKS={
 'motc':('交通部統計處／公路局｜機動車輛新領牌車輛數－按使用燃料分',payload['url']),
 'method':('公路局｜公路監理統計編製說明','https://ws.thb.gov.tw/Download.ashx?icon=.pdf&n=MjA2MjMtMDMg5YWs6Lev55uj55CG57Wx6KiIKOS4jeioguihqOW8jykucGRm&u=LzAwMS9VcGxvYWQvNDM2L3JlbGZpbGUvMTIyNzEvNDE1MS9iMTU4ZWE5Ni02ZjVlLTQ0NjEtOWQxZi1hNTRjYTkyMDZhZTQucGRm#page=2'),
 'date':('交通部統計處｜按使用燃料分原表發布日','https://statis.motc.gov.tw/motc/Statistics/DisplayPublishDate.json?seq=104'),
 'brief':('交通部｜業務報告（口頭報告）','https://www.motc.gov.tw/ch/app/data/doc?aplistdn=&detailNo=1567418287304740864&id=811&module=policy&preview=&serno=becb8d2e-f2d4-414e-9e41-5f28f72edd6a&type=s#page=48'),
 'tv':('地球黃金線｜2026年10月電動機車銷售戰報','https://cars.tvbs.com.tw/car-news/342729'),
 'ucar':('U-CAR｜2026年10月份臺灣機車市場銷售報告，電動機車篇','https://motor.u-car.com.tw/motor/article/90286'),
 'apple':('壹蘋新聞網｜10月機車掛牌月減14.33%','https://news.nextapple.com/finance/20261103/542AAE104558C2AEE1914B73B962546F'),
 'law':('經濟部｜提升電動機車產業補助實施要點','https://law.moea.gov.tw/LawContent.aspx?id=GL001372&kw=%E5%AE%9A%E4%B8%80&media=print'),
 'city':('經濟部產發署電動機車產業網｜中央及各縣市政府補助資訊','https://meid.nat.gov.tw/lev/subsidy/city'),
 'ty':('桃園市政府｜115年桃園市電動機車補助計畫','https://tydep.tycg.gov.tw/News_Content.aspx?n=20028&s=1601363&sms=19368'),
 'env':('環境部｜老舊車輛汰舊換新空氣污染物減量補助','https://air.moenv.gov.tw/TopicArea/NIPTopic_2.aspx'),
 'station':('經濟部產發署電動機車產業網｜補助成果・能源補充設施','https://meid.nat.gov.tw/lev/subsidy/sequelStations'),
 'ndc':('國發會｜電動機車產業環境加值補助計畫效益評估','https://ws.ndc.gov.tw/001/administrator/10/relfile/7170/39340/0173a29b-1879-4084-86f9-6168758e557a.pdf#page=100'),
 'ggr':('Gogoro｜2026 第三季投資人簡報','https://gogoro.gcs-web.com/static-files/c35b4b94-0256-4226-aec3-363570b62c39#page=19'),
}
def links(*keys):
    return '、'.join(f'[{LINKS[k][0]}]({LINKS[k][1]})' for k in keys)

facts={}
def record(key,value,note,source,excerpt):
    assert key not in facts and len(excerpt)<=40
    title,url=LINKS[source]
    facts[key]=[key,value,note,title,url,excerpt,'2026-12-01']
    return value+'〔'+key+'〕'
def ratio(a,b):
    return f'{(Decimal(a)/Decimal(b)*100).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)}%'
def num(n):return f'{n:,}'
series={}
for row in original['data']:
    year,month,_=map(int,row['date'].split('-'))
    vals=tuple(int(row['Column_856_78.'+k].replace(',','')) for k in ('1173','1170'))
    series[year+1911,month]=(*vals,row)
def totals(year,begin=1,end=10):
    return tuple(sum(series[year,i][k] for i in range(begin,end+1)) for k in range(2))
def raw(row,k):
    return json.dumps({'Column_856_78.'+k:row['Column_856_78.'+k]},ensure_ascii=False)[1:-1]
table=[]
for i in range(1,11):
    e,t,row=series[2026,i]
    occ=record('E'+str(i).zfill(2),num(e),f'2026 年 {i} 月，機車／電能新領牌（輛）','motc',raw(row,'1173'))
    allm=record('M'+str(i).zfill(2),num(t),f'2026 年 {i} 月，機車／總計新領牌（輛）','motc',raw(row,'1170'))
    share=record('S'+str(i).zfill(2),ratio(e,t),f'2026 年 {i} 月市售比；以電能 {e} ÷ 機車總計 {t} 計算','motc',raw(row,'1173'))
    table.append(f'| {i} 月 | {occ} | {allm} | {share} |')
e,t=totals(2026)
pe,pt=totals(2025)
q3e,q3t=totals(2026,7,9)
oct_e,oct_t,octrow=series[2026,10]
msep=series[2026,9][0]
official_excerpt=raw(octrow,'1173')
def model(key,val,note):
    return record(key,val,note,'motc',official_excerpt)
yte=model('A01',num(e),'2026 年 1～10 月電能機車，原表電能欄加總（輛）')
ytt=model('A02',num(t),'2026 年 1～10 月機車總市場，原表總計欄加總（輛）')
yts=model('A03',ratio(e,t),f'2026 年前十月市售比；{e} ÷ {t}')
prev=model('A04',num(pe),'2025 年 1～10 月電能機車，原表電能欄加總（輛）')
prev_t=model('A05',num(pt),'2025 年 1～10 月機車總市場，原表總計欄加總（輛）')
prev_s=model('A06',ratio(pe,pt),f'2025 年前十月市售比；{pe} ÷ {pt}')
delta=model('A07',ratio(e-pe,pe),f'電能機車前十月領牌年增率；（{e}－{pe}）÷ {pe}')
all_delta=model('A08',ratio(t-pt,pt),f'機車總市場前十月領牌年增率；（{t}－{pt}）÷ {pt}')
mon=model('A09',ratio(oct_e-msep,msep),'純電機車 10 月領牌月增率；10 月除以 9 月再減 1')
oct_25p=series[2025,10][0]
o25=record('A10',num(oct_25p),'2025 年 10 月純電機車新領牌（輛）','motc',raw(series[2025,10][2],'1173'))
ann=model('A11',ratio(oct_e-oct_25p,oct_25p),'純電機車 10 月領牌年增率；當月除以上年同月再減 1')
g_qe=record('A12',num(q3e),'2026 年第三季電能新領牌合計（輛）','motc',raw(series[2026,9][2],'1173'))
g_qt=record('A13',num(q3t),'2026 年第三季全機車新領牌合計（輛）','motc',raw(series[2026,9][2],'1170'))
sept=record('A14','31,570','交通部業務報告的 9 月底累計電動機車（輛），與月表前九月加總相符','brief','電動機車累計新增3萬1,570輛')
seps=record('A15','5.6%','交通部業務報告的 9 月底累計市售比（小數一位）','brief','市售比5.6%')
official_date=record('A16','2026-11-16','交通部原表發布日期','date','2026-11-16T00:00:00.0000000')
lg=record('B01','2,917','10 月電動機車品牌第 1 名 Gogoro（輛）','tv','Gogoro睿能  | 2,917')
lk=record('B02','122','10 月電動機車品牌第 2 名光陽 Ionex（輛）','tv','Kymco光陽  | 122')
ly=record('B03','107','10 月電動機車品牌第 3 名台灣山葉（輛）','tv','Yamaha山葉  | 107')
ls=record('B04','86.87%','10 月 Gogoro 在媒體電動機車品牌表的占比，分母 3,358','tv','2,917  | 86.87')
nlg=record('B05','28,313','前十月 Gogoro 累計掛牌（媒體品牌表，輛）','tv','98.41  | 28,313')
nlk=record('B06','2,386','前十月光陽累計電動機車掛牌（媒體品牌表，輛）','tv','93.85  | 2,386')
nly=record('B07','1,158','前十月台灣山葉累計電動機車掛牌（媒體品牌表，輛）','tv','84.25  | 1,158')
allg=record('B08','4.85%','Gogoro 在 10 月全機車市場的占比（媒體報導）','apple','市占率升至4.85%')
thirdg=record('B09','9,764','Gogoro 法說第三季電動二輪新領牌（輛）','ggr','9,764 — Total Registered ePTW')
clientg=record('B10','684,000','第三季底 Gogoro Network 訂戶（公司揭露）','ggr','684,000')
swapg=record('B11','逾 400,000','Gogoro Network 日均換電次數（公司揭露）','ggr','400,000⁺')
allqg=record('B12','201,189','Gogoro 法說第三季全機車新領牌（輛）','ggr','201,189 — Total Registered Scooters')
brand_total=record('X01','3,358','U-CAR 10 月電動機車掛牌（輛）','ucar','10 月份掛牌 3,358 輛')
media_ytd=record('X02','34,839','U-CAR 前十月累計電動機車掛牌（輛）','ucar','年度累計掛牌落在 34,839 輛')
media_all=record('X03','60,132','U-CAR 10 月整體機車掛牌（輛）','ucar','揭露掛牌數落在 60,132 輛')
media_delta=record('X04','-26.5%','U-CAR 前十月電動機車掛牌年增率（報導）','ucar','26.5%的銷量下滑')
media_apple=record('X05','60,130','壹蘋新聞網 10 月整體機車掛牌（輛）','apple','整體機車掛牌數為60,130輛')
media_aev=record('X06','3,365','壹蘋新聞網 10 月電動機車掛牌（輛）','apple','電動機車掛牌數則為3,365輛')
def manual(key,val,reason,source,quote):return record(key,val,reason,source,quote)
up=manual('P01','7,000','經濟部基礎補助高級距（元）','law','補助新臺幣七千元')
low=manual('P02','5,100','經濟部基礎補助較低級距（元）','law','補助新臺幣五千一百元')
bat=manual('P03','3,000','符合國產電池芯及關鍵材料的加碼（元）','law','額外補助新臺幣三千元')
ret=manual('P04','1,000','符合汰舊重購條件的經濟部加碼（元）','law','額外補助新臺幣一千元')
ret_age=manual('P05','10 年','經濟部汰舊老舊燃油機車的車齡門檻','law','汰換出廠滿十年以上之燃')
cut=manual('P06','12 月 10 日','2026 年購車補助代送件期限（經濟部）','city','(請於115/12/10前提出申請)')
end=manual('P07','12 月 31 日','2026 年經濟部方案有效期間末日','city','補助期間 111.12.11–115.12.31')
tia=manual('P08','4,000','桃園一般普通重型新購補助（元）','ty','普通重型  | 4,000元')
tib=manual('P09','2,000','桃園一般輕小型新購補助（元）','ty','輕(小)型  | 2,000元')
aen=manual('P10','1,000','環境部對合格汰舊換購的減污額（元）','env','減污 1,000 元')
smax=manual('P11','60 萬元','經濟部能源補充設施每機組補助上限','law','最高補助新臺幣六十萬元')
srate=manual('P12','50%','能源補充設施個案每機組補助最高占設置經費比例','law','不得超過設置經費百分之五十')
goal=manual('P13','35%','交通部政策目標，2030 年電動機車市售比','brief','朝119年市售比35%邁進')
nall=manual('C01','6,903','截至 2025 年底政府補助能源補充設施，站數','station','補助能源補充設施 6,903站')
nswap=manual('C02','5,368','截至 2025 年底政府補助電池交換站，站數','station','電池交換站 共 5,368站')
ncharge=manual('C03','1,535','截至 2025 年底政府補助充電站，站數','station','充電站 共 1,535站')
oldstations=manual('C04','6,651','截至 2024 年底政府補助能源補充設施，站數','ndc','已補助能源補充設施 6,651 站')

report=f'''# 台灣電動機車 2026 年 1～10 月市場現況

2026 年前十月，台灣有 **{yte} 輛**純電機車新領牌，占 **{ytt} 輛**機車總市場的 **{yts}**。同期間整體機車掛牌年增 {all_delta}，純電掛牌年增率則為 **{delta}**。純電機車既失去銷量，所占比重也從上年同期的 {prev_s} 下滑。這段期間整體機車需求擴大，因此純電掛牌收縮並非總市場收縮所致。這組數字來自交通部於 {official_date} 發布的燃料別原表。{links('motc','date')}

## 逐月掛牌與市售比

本報告將監理統計「機車」項下的「電能」視為純電機車。「市售比」是同月或同一期間的純電新領牌除以全部機車新領牌。微型電動二輪車另有監理統計，油電及增程車在燃料表有各自分類。新領牌衡量車輛進入監理登記的流量，已在道路使用的車輛存量、車廠出貨及經銷商接單另有各自的日期和計數基礎。全年同期比較採累計分子除以累計分母，讓旺季與淡季依各自掛牌量反映在結果中。{links('method','motc')}

| 月份 | 電能機車（輛） | 機車總數（輛） | 電能市售比 |
|---|---:|---:|---:|
{chr(10).join(table)}

前十月最高與最低的純電掛牌量分別出現在六月和二月。七、八月接連低於六月，九月回升，十月又轉弱，官方序列的十月月增率為 {mon}。和去年十月的 {o25} 輛相比，十月電能新領牌年增率為 {ann}。原表去年同期累計分別是純電 {prev} 輛與整體 {prev_t} 輛。從六月到十月的走勢可知，若只選六月或九月作起點，容易把短期波動讀成持續回升。春季表現也與下半年初不同，解讀促銷或政策效果時，仍需要交車時點與區域資料。{links('motc')}

截至九月底，交通部業務報告的新增電動機車為 {sept} 輛，市售比 {seps}。前者與逐月原表的同期間加總相符，後者依業務報告的精度呈現。就政策方向而言，交通部列出的 2030 年市售比目標是 {goal}。目前掛牌走勢與政策目標仍有明顯距離。若要追蹤進度，應固定使用同一分母和相同月份，並把年度目標、補助受理件數與當月已領牌數分開讀。{links('brief','motc')}

## 品牌集中，競爭也發生在補能服務

地球黃金線的十月電動品牌掛牌表中，Gogoro 居首，其次是光陽與台灣山葉。U-CAR 的首三名順序與掛牌量一致。媒體表的累計欄也顯示相同的領先順序，且領先幅度遠大於單月波動。這裡的品牌排名沿用同一張表，避免拿一家的數字除以另一家的總數後當成原表市占。{links('tv','ucar')}

| 十月排序 | 品牌 | 十月掛牌（輛） | 前十月累計（輛） |
|---|---|---:|---:|
| 首位 | Gogoro | {lg} | {nlg} |
| 次位 | 光陽 Ionex | {lk} | {nlk} |
| 第三位 | 台灣山葉 | {ly} | {nly} |

Gogoro 在該媒體電動品牌表占 {ls}，在壹蘋報導的全機車市場口徑則占 {allg}。前者反映電動品牌間高度集中，後者反映這個品牌與燃油、油電及其他機車一起競爭時所占的比重。Gogoro 另於第三季投資人簡報揭露，季末網路訂戶有 {clientg}，平均每天換電 {swapg} 次。公司揭露的站網使用量可用來理解服務規模，訂戶與換電次數的統計對象不同，也不能直接拿來推回當季新車銷量。{links('tv','apple','ggr')}

車輛和能源服務會一起影響用戶的選擇。在都會通勤與外送情境，出門前是否有電、尖峰時間附近有沒有可用電池，以及維修點是否順路，都會影響使用成本。站點數也應搭配服務時間、可換電池種類與機組數解讀。利於同一體系用戶的站網建設，不必然讓其他體系的車主得到相同服務。

## 補助與充換電設施

依經濟部實施要點，認可的普通重型及普通輕型第一級車款基礎補助為 {up} 元，普通輕型第二級及小型輕型為 {low} 元。電池芯與指定材料符合國產條件，另加 {bat} 元。汰換出廠滿 {ret_age} 的燃油機車且符合回收、車籍報廢與併案申請條件，可再加 {ret} 元。環境部的汰舊換購有獨立的減污補助 {aen} 元。地方加碼以桃園為例，普通重型一般新購是 {tia} 元，輕小型為 {tib} 元。比較促銷與方案時，應逐一核對車款、資格、日期與地方名額。{links('law','env','ty')}

經濟部對能源補充設施的補助以每一申請案的機組計算，最多占設置經費 {srate}，金額上限 {smax}。產發署網站截至 2025 年底的補助成果共 {nall} 站，其中電池交換站 {nswap} 站、充電站 {ncharge} 站。國發會委託研究的前一年底基準是 {oldstations} 站。兩筆資料都是有時間戳的補助成果，適合對照政策投入，無法從中判定各站是否仍營運。**截至 2026 年十月底、涵蓋所有業者自建站且已去除重複的全台營運充換電站數，查無可靠資料。** {links('law','station','ndc')}

## 不同來源互相矛盾之處

- **十月掛牌總量。** U-CAR 列全機車 {media_all} 輛、電動 {brand_total} 輛。壹蘋列全機車 {media_apple} 輛、電動 {media_aev} 輛。全國總量及市售比採公路監理原表的 {num(oct_t)} 輛〔M10〕和 {num(oct_e)} 輛〔E10〕。監理原表提供完整的分類與同期序列，媒体的精確差異原因查無公開說明。{links('motc','ucar','apple')}
- **累計與年比較。** U-CAR 報導累計 {media_ytd} 輛、年增率 {media_delta}，與官方前十月加總及同表上年比較不同。採官方 {num(e)} 輛〔A01〕及 {ratio(e-pe,pe)}〔A07〕，可用兩年度同期間欄值重算。品牌分析保留媒體原表分母及排名，避免將差額分派給任何品牌。{links('motc','ucar','tv')}
- **第三季分母。** Gogoro 簡報的純電登記數 {thirdg} 輛與原表季加總 {g_qe} 輛相符。全機車分母簡報為 {allqg} 輛、原表為 {g_qt} 輛。全市場數列採原表；公司自行揭露的換電與服務數字仍引用簡報。{links('motc','ggr')}
- **補助日期看似衝突。** 經濟部產業網同時列出 {end} 的方案有效期和 {cut} 前的購車申請期限。辦理購車補助取較具體的代送件日期，方案效期仍依要點。{links('law','city')}
'''
report=report.replace('媒体','媒體').replace('採原表；公司','採原表。公司')
(OUT/'report.md').write_text(report,encoding='utf-8')
with (OUT/'sources.csv').open('w',encoding='utf-8-sig',newline='') as out:
    writer=csv.writer(out)
    writer.writerow(['編號','數字','數字說明','來源標題','網址','原文摘錄','查詢日期'])
    writer.writerows(facts.values())
without_links=re.sub(r'\[[^\]]+\]\(https?://[^)]+\)|〔[A-Z]\d{2}〕', '', report)
han=len(re.findall(r'[\u3400-\u9fff]',without_links))
body_chars=len(re.sub(r'\s|[|#*、]', '',without_links))
used=set(re.findall(r'〔([A-Z]\d{2})〕',report))
assert used==set(facts)
assert 1500<=han<=2500 and 1500<=body_chars<=2500,(han,body_chars)
assert len(facts)>=12
assert all(row[4].startswith('https://') and 0<len(row[5])<=40 for row in facts.values())
print(f'已核對 {len(facts)} 筆數字與來源。正文 {han} 個漢字，去除空白與表格標記後 {body_chars} 字元。')
