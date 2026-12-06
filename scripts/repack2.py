import zipfile,sys,os,glob,re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update_link import patch_metadata
src,dst,bundle,catalog,datadir=sys.argv[1:6]
rootdir=sys.argv[6] if len(sys.argv)>6 else None
extra={'assets/bin/Data/'+os.path.basename(f):f for f in glob.glob(datadir+'/*') if 'split' not in f}
zi=zipfile.ZipFile(src); zo=zipfile.ZipFile(dst,'w')
rmap={'assets/aa/Android/'+os.path.basename(bundle):bundle,'assets/aa/catalog.json':catalog}
rmap.update(extra); print('extra',list(extra))
if rootdir:
    rmap.update({os.path.basename(f):f for f in glob.glob(rootdir+'/*')})
split_ct=None
for i in zi.infolist():
    fn=i.filename
    if fn.startswith('META-INF/') and fn.split('.')[-1] in('SF','RSA','EC','DSA','MF'): continue
    if re.match(r'assets/bin/Data/sharedassets0\.assets\.split\d+$',fn):
        split_ct=i.compress_type; continue
    data=open(rmap[fn],'rb').read() if fn in rmap else zi.read(i)
    if fn == 'assets/bin/Data/Managed/Metadata/global-metadata.dat': data = patch_metadata(data)
    ni=zipfile.ZipInfo(fn,i.date_time); ni.compress_type=i.compress_type; ni.external_attr=i.external_attr; zo.writestr(ni,data)
n=len(glob.glob(datadir+'/sharedassets0.assets.split*'))
for k in range(n):
    ni=zipfile.ZipInfo(f'assets/bin/Data/sharedassets0.assets.split{k}',(1981,1,1,1,1,2)); ni.compress_type=split_ct
    zo.writestr(ni,open(f'{datadir}/sharedassets0.assets.split{k}','rb').read())
zo.close(); print('splits',n,'ct',split_ct)
