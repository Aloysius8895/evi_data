import sys, os, io
import matplotlib
matplotlib.use('pdf')
import matplotlib.pyplot as plt
matplotlib.rcParams['pdf.fonttype']=42
from matplotlib.backends.backend_pdf import PdfPages
import pypdf
srcdir, out = sys.argv[1], sys.argv[2]
U='https://record.assembly.go.kr/assembly/viewer/minutes/download/pdf.do?id='
rows=[
# FY, minutes id(s), vote date, budget taken up, next time stamp, tally, by 23:59 Dec 2?
('2015','38908','2014-12-02','21:37','22:24','273: 225-28-20','YES'),
('2016','40074 / 40075','2015-12-03','00:18','01:00','275: 197-49-29','no'),
('2017','41876 / 41877','2016-12-03','03:26','04:09','281: 221-30-30','no'),
('2018','42693','2017-12-06','(00:02 open)','00:44','178: 160-15-3','no'),
('2019','43538','2018-12-08','03:33','04:36','212: 168-29-15','no'),
('2020','44258','2019-12-10','(20:38 resumed)','21:15','162: 156-3-3','no'),
('2021','45563','2020-12-02','20:23','20:49','287: 249-26-12','YES'),
('2022','46397 / 46398','2021-12-03','(09:01 open)','09:45','236: 159-53-24','no'),
('2023','47095','2022-12-24','00:32','01:07','273: 251-4-18','no'),
('2024','48008','2023-12-21','16:07','16:44','259: 237-9-13','no'),
('2025','52605','2024-12-10','16:36','17:18','278: 183-94-1','no'),
('2026','55912','2025-12-02','23:29','23:52','262: 248-8-6','YES'),
]
pages=[ # (file, 0-based page index, label)
('min_38908_20141202.pdf',24,'FY2015 | id 38908 | budget taken up 21:37'),
('min_38908_20141202.pdf',30,'FY2015 | id 38908 | budget vote'),
('min_40074_20151202.pdf',11,'FY2016 | id 40074 | 2015-12-02 adjourned 23:59 to change session number'),
('min_40075_20151203.pdf',4,'FY2016 | id 40075 | 2015-12-03 budget taken up 00:18'),
('min_40075_20151203.pdf',10,'FY2016 | id 40075 | budget vote'),
('min_41876_20161202.pdf',10,'FY2017 | id 41876 | 2016-12-02 adjourned 23:33'),
('min_41877_20161203.pdf',0,'FY2017 | id 41877 | 2016-12-03 opened 03:25, budget taken up 03:26'),
('min_41877_20161203.pdf',5,'FY2017 | id 41877 | budget vote'),
('min_45563_20201202.pdf',10,'FY2021 | id 45563 | 2020-12-02 budget taken up 20:23'),
('min_45563_20201202.pdf',13,'FY2021 | id 45563 | budget vote'),
('min_46397_20211202.pdf',27,'FY2022 | id 46397 | 2021-12-02 suspended 22:01, not resumed'),
('min_46398_20211203.pdf',0,'FY2022 | id 46398 | 2021-12-03 9 a.m. sitting, opened 09:01'),
('min_46398_20211203.pdf',6,'FY2022 | id 46398 | budget vote'),
('min_55912_20251202.pdf',0,'FY2026 | id 55912 | 2025-12-02 p.1 header (8:30 p.m.)'),
('min_55912_20251202.pdf',7,'FY2026 | id 55912 | opened 20:39'),
('min_55912_20251202.pdf',59,'FY2026 | id 55912 | budget (item 96) taken up 23:29'),
('min_55912_20251202.pdf',61,'FY2026 | id 55912 | budget vote 262: 248-8-6'),
('min_55912_20251202.pdf',64,'FY2026 | id 55912 | next item (99) taken up 23:52'),
('min_55912_20251202.pdf',65,'FY2026 | id 55912 | adjourned 23:55 to change session number'),
]
buf=io.BytesIO()
with PdfPages(buf) as pp:
    fig=plt.figure(figsize=(8.27,11.69))
    fig.text(0.06,0.96,'Korean National Assembly plenary minutes (국회본회의 회의록):',fontsize=12,weight='bold',family='Malgun Gothic')
    fig.text(0.06,0.94,'clock time of the annual budget-bill vote, FY2015 to FY2026 budgets',fontsize=12,weight='bold')
    txt=('Publisher: National Assembly Secretariat. Original of each minutes file: '+U+'<id>\n'
         'Minutes ids were found through the Assembly open API (open.assembly.go.kr, service nzbyfwhwaoanttzje, by date).\n'
         'All files downloaded and read 2026-11-26 (KST). The 19 pages after this cover are unaltered pages\n'
         'copied from those originals; the labels in the list below are added in this cover only.\n'
         'The minutes print a clock stamp (HH시MM분) before each agenda item, not for each vote, so each vote\n'
         'lies between the stamp at which the budget was taken up and the next stamp after the vote.')
    fig.text(0.06,0.83,txt,fontsize=7.6,family='Malgun Gothic',va='bottom')
    hdr=['Budget FY','Minutes id','Vote date','Taken up','Next stamp','Present: yes-no-abst.','By 23:59 Dec 2?']
    xs=[0.06,0.15,0.30,0.42,0.55,0.66,0.86]
    y=0.80
    for x,h in zip(xs,hdr): fig.text(x,y,h,fontsize=7.6,weight='bold')
    for r in rows:
        y-=0.018
        for x,v in zip(xs,r): fig.text(x,y,v,fontsize=7.4)
    y-=0.03
    fig.text(0.06,y,'Pages that follow (in order):',fontsize=8,weight='bold'); 
    for i,(f,p,l) in enumerate(pages):
        y-=0.0165
        fig.text(0.06,y,f'{i+2:>2}. {l}  (original page {p+1}; '+U+f.split("_")[1]+')',fontsize=6.6)
    pp.savefig(fig); plt.close(fig)
buf.seek(0)
w=pypdf.PdfWriter()
w.append(pypdf.PdfReader(buf))
cache={}
for f,p,l in pages:
    if f not in cache: cache[f]=pypdf.PdfReader(os.path.join(srcdir,f))
    w.add_page(cache[f].pages[p])
w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
with open(out,'wb') as fh: w.write(fh)
print('pages',len(w.pages),'bytes',os.path.getsize(out))
