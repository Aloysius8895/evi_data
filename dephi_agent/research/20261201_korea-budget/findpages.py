import sys, re, pypdf, json
sys.stdout.reconfigure(encoding='utf-8')
out={}
for f in sys.argv[1:]:
    r=pypdf.PdfReader(f)
    pages=[re.sub(r'\s+','',p.extract_text() or '') for p in r.pages]
    hits={'header':[0]}
    for i,t in enumerate(pages):
        if re.search(r'\(\d{1,2}시\d{1,2}분(개의|계속개의)\)',t): hits.setdefault('open',[]).append(i)
        if re.search(r'의사일정제\d+항20\d\d년도예산안',t) and '상정' in t: hits.setdefault('takenup',[]).append(i)
        if re.search(r'20\d\d년도예산안[^.]{0,30}가결되었음을선포',t): hits.setdefault('vote',[]).append(i)
        if re.search(r'\(\d{1,2}시\d{1,2}분산회\)',t): hits.setdefault('close',[]).append(i)
    out[f]={k:sorted(set(v)) for k,v in hits.items()}
    print(f, out[f])
json.dump(out,open(sys.argv[0].replace("findpages.py","pages_"+str(len(sys.argv))+".json"),"w"))
