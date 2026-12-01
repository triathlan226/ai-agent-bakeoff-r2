from pathlib import Path
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import csv
import json
import re
import sys

OUT=Path(__file__).resolve().parent
SOURCE=OUT.parent/'materials'/'06_dirty_data'/'sales_2026Q3.csv'
START, END=date(2026,7,1),date(2026,9,30)
STORES={alias: name for name, aliases in {
    '台北信義店':['台北信義店','信義店'],
    '台中逢甲店':['台中逢甲店','逢甲店'],
    '台南成大店':['台南成大店','成大店'],
    '高雄巨蛋店':['高雄巨蛋店','高雄巨蛋','巨蛋店']
}.items() for alias in aliases}
PAYMENTS={'現金':'現金','cash':'現金','linepay':'LINE Pay','信用卡':'信用卡','刷卡':'信用卡','creditcard':'信用卡','悠遊卡':'悠遊卡','悠遊':'悠遊卡','easycard':'悠遊卡'}
REASONS=['空白列／缺必要欄位','完全重複','日期無法辨識','日期不在第三季','總部測試','數量超過 50 杯','未辨識門市或付款方式','數字無法辨識']
counts=Counter()
clean=[]
excluded=[]
seen={}
amount_fills=0

def parse_date(value):
    parts=re.fullmatch(r'(\d{1,4})[-/](\d{1,2})[-/](\d{1,2})',value)
    if not parts: raise ValueError(value)
    year,month,day=map(int,parts.groups())
    return date(year+1911 if len(parts[1])<=3 else year,month,day)

def parse_number(value):
    v=value.strip().removeprefix('NT$').removesuffix('元').replace(',','').strip()
    return int(v)

def reject(line, raw, reason, detail=''):
    counts[reason]+=1
    excluded.append([line,reason,detail,*raw])

with SOURCE.open(encoding='utf-8-sig',newline='') as stream:
    reader=csv.reader(stream)
    headers=next(reader)
    raw_source=[]
    for line, raw in enumerate(reader,2):
        raw_source.append(raw)
        sid, d, store, item, quantity, price, amount, payment, memo=map(str.strip,raw)
        if not all((sid,d,store,item,quantity,price,payment)):
            reject(line,raw,REASONS[0],'整列空白' if not any(v.strip() for v in raw) else '缺少交易必要欄位')
            continue
        key=tuple(raw)
        if key in seen:
            reject(line,raw,REASONS[1],f'與原始列 {seen[key]} 完全相同')
            continue
        seen[key]=line
        try: day=parse_date(d)
        except ValueError:
            reject(line,raw,REASONS[2]);continue
        if not START<=day<=END:
            reject(line,raw,REASONS[3],day.isoformat());continue
        if store=='總部測試':
            reject(line,raw,REASONS[4]);continue
        try:
            qty=parse_number(quantity)
            unit=parse_number(price)
            amount_num=parse_number(amount) if amount else qty*unit
        except ValueError:
            reject(line,raw,REASONS[7]);continue
        if qty>50:
            reject(line,raw,REASONS[5],f'{qty} 杯');continue
        store=STORES.get(''.join(store.replace('臺','台').split()))
        payment=PAYMENTS.get(''.join(payment.casefold().split()))
        if not store or not payment:
            reject(line,raw,REASONS[6]);continue
        if qty<0:
            amount_num=-abs(amount_num)
        amount_fills+=not amount
        clean.append([sid,day.isoformat(),store,item,qty,unit,amount_num,payment,memo])
assert len(clean)+len(excluded)==len(raw_source)
clean.sort(key=lambda r:(r[1],r[0]))
with (OUT/'cleaned.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    writer=csv.writer(stream)
    writer.writerow(headers)
    writer.writerows(clean)

by_store=defaultdict(int); by_month=defaultdict(int); by_item=defaultdict(int); by_pay=defaultdict(int)
for _,day,location,item,qty,unit,amount,pay,memo in clean:
    by_store[location]+=amount
    by_month[day[:7]]+=amount
    by_item[item]+=qty
    by_pay[pay]+=amount
revenue=sum(by_store.values())
assert revenue==sum(by_month.values())==sum(by_pay.values())
assert all(r[6]==r[4]*r[5] for r in clean)
metrics={
 'count':len(clean),'total':revenue,'netCups':sum(by_item.values()),
 'raw':len(raw_source),'refundCount':sum(r[4]<0 for r in clean),'fills':amount_fills,
 'stores': sorted(by_store.items(),key=lambda v:-v[1]), 'months':sorted(by_month.items()),
 'items':sorted(by_item.items(),key=lambda v:-v[1]), 'payments':sorted(by_pay.items(),key=lambda v:-v[1]),
 'rules':[[reason,counts[reason]] for reason in REASONS],
 'largeOrders':sorted([[r[3],int(r[7])] for r in excluded if r[1]==REASONS[5]]),
}
def percent(a,b):
    return f'{(Decimal(a)*100/Decimal(b)).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP):,.2f}%'
lines=[
 '# 茶語時光｜2026 年第三季銷售分析','',
 f'清理後共有 **{len(clean):,} 筆**有效交易列，第三季淨營收為 **新台幣 {revenue:,} 元**，淨杯數 **{metrics["netCups"]:,}** 杯。已從營收與杯數扣除 {metrics["refundCount"]} 筆退貨。','',
 '## 門市淨營收與排名','','| 排名 | 門市 | 淨營收（新台幣元） |','|---:|---|---:|',
 *[f'| {i} | {name} | {amount:,} |' for i,(name,amount) in enumerate(metrics['stores'],1)],'',
 '## 月淨營收與月增率','','| 月份 | 淨營收（新台幣元） | 月增率 |','|---|---:|---:|']
for i,(month,amount) in enumerate(metrics['months']):
    previous=metrics['months'][i-1][1]
    lines.append(f'| {int(month[-2:])} 月 | {amount:,} | {percent(amount-previous,previous) if i else "—"} |')
lines+=['','月增率以本月淨營收相對前月計算。7 月為季內首月，沒有納入 6 月基期。','',
 '## 淨杯數前三名','','| 排名 | 品項 | 淨杯數 |','|---:|---|---:|',
 *[f'| {i} | {name} | {qty:,} |' for i,(name,qty) in enumerate(metrics['items'][:3],1)],'',
 '## 付款方式的淨營收占比','','| 付款方式 | 淨營收（新台幣元） | 占比 |','|---|---:|---:|',
 *[f'| {name} | {amount:,} | {percent(amount,revenue)} |' for name,amount in metrics['payments']],'',
 '占比以各方式淨營收除以全季淨營收，個別四捨五入至小數點後兩位。','',
 '## 清理與排除紀錄','','每筆排除列只歸入一個原因。先排除空白列，再對有交易內容的列作逐欄完全相同的比對，接著檢查日期、測試店、數量與分類。空白列彼此相同仍全部列為空白。','',
 '| 清理規則與處置 | 排除筆數 |','|---|---:|',
 f'| 規則 1・日期超出 7 月 1 日至 9 月 30 日 | {counts[REASONS[3]]} |',
 f'| 規則 1・非空白列的日期無法辨識 | {counts[REASONS[2]]} |',
 f'| 規則 2・完全重複的交易列 | {counts[REASONS[1]]} |',
 f'| 規則 3・總部測試 | {counts[REASONS[4]]} |',
 f'| 規則 4・超過 50 杯 | {counts[REASONS[5]]} |',
 f'| 規則 5・退貨保留，按負數計入 | 0 |',
 f'| 規則 6・金額空白，已補上 {amount_fills} 筆保留列 | 0 |',
 '| 規則 7・門市異體字、空白與簡稱標準化 | 0 |',
 '| 規則 8・付款名稱大小寫、空白與別名標準化 | 0 |',
 f'| 資料缺少必要欄位（皆為空白列） | {counts[REASONS[0]]} |',
 f'| 其他無法解析的數字或分類 | {counts[REASONS[6]]+counts[REASONS[7]]} |',
 f'| **合計** | **{len(excluded)}** |','',
 f'原始資料 {len(raw_source):,} 列減 {len(excluded)} 列，等於 {len(clean):,} 個有效交易列。超過 50 杯的訂單為 '+ '、'.join(f'{sid}（{qty} 杯）' for sid,qty in metrics['largeOrders'])+'。','',
 '## 經營建議','',
 f'1. 以{metrics["items"][0][0]}、{metrics["items"][1][0]}和{metrics["items"][2][0]}作為常備品項。按門市與星期調整備料量，追蹤熱門品項的缺貨率與報廢量。',
 f'2. 比較{metrics["stores"][0][0]}與{metrics["stores"][-1][0]}的來客數和客單價，判斷營收差距主要來自客流還是客單。先在低營收門市測試一項措施，再追蹤同店變化。',
 '3. 為單筆逾 50 杯建立 POS 覆核。需要接團體訂單時，由門市人員確認後另行登錄，並定期核對退款與各付款渠道的結算。','']
(OUT/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
payload={'headers':headers,'clean':clean,'excluded':excluded,'metrics':metrics}
Path(sys.argv[1]).write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
print(json.dumps(metrics,ensure_ascii=False))
