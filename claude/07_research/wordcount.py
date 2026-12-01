import re,sys
t=open(sys.argv[1],encoding='utf-8').read()
t2=re.sub(r'[|#>*\-]',' ',t.replace('`',' '))
han=len(re.findall(r'[\u4e00-\u9fff]',t2)); punct=len(re.findall(r'[\u3000-\u303f\uff00-\uffef]',t2)); words=len(re.findall(r'[A-Za-z0-9.,%/:]+',t2))
print('漢字',han,'全形標點',punct,'英數詞',words,'Word式合計',han+punct+words)
