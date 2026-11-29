import zipfile,sys,re,html
import xml.etree.ElementTree as ET
z=zipfile.ZipFile(sys.argv[1]); x=z.read('content.xml')
ns={'table':'urn:oasis:names:tc:opendocument:xmlns:table:1.0','text':'urn:oasis:names:tc:opendocument:xmlns:text:1.0','office':'urn:oasis:names:tc:opendocument:xmlns:office:1.0'}
root=ET.fromstring(x)
T='{%s}'%ns['table']
for t in root.iter(T+'table'):
    name=t.get(T+'name')
    if len(sys.argv)>2 and name not in sys.argv[2:]: print('sheet',name); continue
    print('=== sheet',name)
    for row in t.iter(T+'table-row'):
        rep=int(row.get(T+'number-rows-repeated','1'))
        cells=[]
        for c in row:
            n=int(c.get(T+'number-columns-repeated','1'))
            v=c.get('{%s}value'%ns['office']) or ''.join(c.itertext())
            cells += [v]*min(n,30)
        cells=[c for c in cells]
        while cells and cells[-1]=='': cells.pop()
        if cells: print('|'.join(cells[:16]))
        if rep>100: break
