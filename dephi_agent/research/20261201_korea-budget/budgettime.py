import sys, re, pypdf
sys.stdout.reconfigure(encoding='utf-8')
for f in sys.argv[1:]:
    r=pypdf.PdfReader(f)
    full=''
    for p in r.pages:
        full+=re.sub(r'\s+','',p.extract_text() or '')+' '
    print('=====',f,'pages',len(r.pages),'chars',len(full))
    print('HEADER:',full[:110])
    for m in re.finditer(r'\((\d{1,2})시(\d{1,2})분(개의|산회|정회|속개|계속개의)?\)',full):
        if m.group(3): print('  ',m.group(0), '...', full[max(0,m.start()-60):m.start()][-60:])
    # budget item
    for m in re.finditer(r'(\(\d{1,2}시\d{1,2}분\))[^()]{0,40}?◯[^◯]{0,30}?의사일정제\d+항20\d\d년도예산안',full):
        print('  BUDGET TAKEN UP:',full[m.start():m.end()+40])
    for m in re.finditer(r'재석\d+인중[^.]{0,80}20\d\d년도예산안[^.]{0,30}가결되었음을선포합니다',full):
        # find nearest previous and next timestamps
        prev=[x for x in re.finditer(r'\(\d{1,2}시\d{1,2}분[^)]{0,6}\)',full[:m.start()])]
        nxt=re.search(r'\(\d{1,2}시\d{1,2}분[^)]{0,6}\)',full[m.end():])
        print('  BUDGET VOTE:',m.group(0))
        print('     prev ts:',prev[-1].group(0) if prev else None,' next ts:',nxt.group(0) if nxt else None)
