"""Read-only PLANMalaysia cadastral export. Python 3.9+, no dependencies.
Check source terms and obtain any required permission before bulk extraction.
Default extent is an approximate working rectangle, not an official boundary.
"""
import argparse, json, urllib.parse, urllib.request, time, zipfile, tempfile, pathlib, sys, math
from xml.sax.saxutils import escape
BASE='https://scharms.planmalaysia.gov.my/arcgis/rest/services/iPLAN/'
LAYERS={'Kuala Lumpur':'LOT_14','Selangor':'LOT_10'}
FIELDS='OBJECTID,LOT,UPI,NEGERI,DAERAH,MUKIM,SEKSYEN,KELUASAN'
def query(layer, **params):
    url=BASE+layer+'/MapServer/0/query?'+urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Cadastral research export / Python'}),timeout=90) as r:
                data=json.load(r)
            if 'error' in data: raise RuntimeError(str(data['error']))
            return data
        except Exception:
            if attempt==2: raise
            time.sleep(3*(attempt+1))
def ring(points):
    if len(points)<4 or points[0][:2]!=points[-1][:2]: raise ValueError('Invalid polygon ring')
    coords=[]
    for p in points:
        x,y=map(float,p[:2])
        if not (math.isfinite(x) and math.isfinite(y) and 100<x<103 and 1<y<5): raise ValueError('Unexpected coordinates; check projection')
        coords.append(f'{x:.9f},{y:.9f},0')
    return '<LinearRing><coordinates>'+' '.join(coords)+'</coordinates></LinearRing>'
def polygon(rings):
    return '<Polygon><outerBoundaryIs>'+ring(rings[0])+'</outerBoundaryIs>'+''.join('<innerBoundaryIs>'+ring(r)+'</innerBoundaryIs>' for r in rings[1:])+'</Polygon>'
def geom(g):
    if not g: raise ValueError('Missing geometry')
    if g['type']=='Polygon': return polygon(g['coordinates'])
    if g['type']=='MultiPolygon': return '<MultiGeometry>'+''.join(map(polygon,g['coordinates']))+'</MultiGeometry>'
    raise ValueError('Unexpected geometry '+g['type'])
def export(name,layer,bbox,folder):
    spatial=dict(where='1=1',geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects')
    ids=query(layer,**spatial,returnIdsOnly='true',f='json').get('objectIds')
    if ids is None: raise RuntimeError('No ID list received')
    ids=sorted(set(ids)); count=query(layer,**spatial,returnCountOnly='true',f='json').get('count')
    if count!=len(ids): raise RuntimeError(f'ID/count mismatch: {len(ids)} / {count}')
    print(f'{name}: {count} matching records',flush=True)
    if not ids: return
    dest=folder/(name+' Cadastral.kmz'); pending=dest.with_suffix('.kmz.partial')
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path=pathlib.Path(tmp)/'doc.kml'
            with path.open('w',encoding='utf-8') as f:
                f.write('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>'+escape(name)+' cadastral reference</name><description>PLANMalaysia iPLAN; preliminary reference only. Source completeness and survey currency unverified.</description><Style id="lot"><LineStyle><color>ff00ffff</color><width>1</width></LineStyle><PolyStyle><fill>0</fill><outline>1</outline></PolyStyle><LabelStyle><scale>0</scale></LabelStyle></Style>')
                for start in range(0,len(ids),250):
                    batch=ids[start:start+250]
                    data=query(layer,objectIds=','.join(map(str,batch)),outFields=FIELDS,returnGeometry='true',outSR=4326,f='geojson')
                    features=data.get('features',[])
                    got=[int(a['properties']['OBJECTID']) for a in features]
                    if len(got)!=len(batch) or set(got)!=set(batch): raise RuntimeError('Batch missing or duplicate records; no completed KMZ published')
                    for a in features:
                        p=a['properties']; label=p.get('LOT') or p.get('UPI') or p['OBJECTID']
                        attrs=''.join('<Data name="'+escape(k)+'"><value>'+escape(str(v) if v is not None else '')+'</value></Data>' for k,v in p.items() if k in FIELDS.split(','))
                        f.write('<Placemark><name>'+escape(str(label))+'</name><styleUrl>#lot</styleUrl><ExtendedData>'+attrs+'</ExtendedData>'+geom(a['geometry'])+'</Placemark>')
                    print(f'  {min(start+250,len(ids))}/{len(ids)}',flush=True)
                    time.sleep(.35)
                f.write('</Document></kml>')
            with zipfile.ZipFile(pending,'w',zipfile.ZIP_DEFLATED,allowZip64=True) as z: z.write(path,'doc.kml')
            with zipfile.ZipFile(pending) as z:
                if z.testzip() is not None: raise RuntimeError('KMZ checksum failed')
            pending.replace(dest)
            print('Saved:',dest,flush=True)
    finally:
        if pending.exists(): pending.unlink()
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--bbox',nargs=4,type=float,default=[101.25,2.75,101.95,3.50],metavar=('WEST','SOUTH','EAST','NORTH')); p.add_argument('--area',choices=['both','kl','selangor'],default='both'); p.add_argument('--output',default='Klang Valley Cadastral'); p.add_argument('--permission-confirmed',action='store_true',help='Confirm you checked terms and have any required permission for extraction')
    a=p.parse_args(); w,s,e,n=a.bbox
    if not a.permission_confirmed: p.error('Check source data terms and obtain permission if required; then use --permission-confirmed.')
    if not (100<w<e<103 and 1<s<n<5): p.error('Invalid bounding box')
    folder=pathlib.Path(a.output); folder.mkdir(parents=True,exist_ok=True)
    failures=[]
    for name,layer in LAYERS.items():
        if a.area!='both' and (a.area=='kl')!=(name=='Kuala Lumpur'): continue
        try: export(name,layer,a.bbox,folder)
        except Exception as ex: failures.append(name); print(f'{name}: FAILED: {ex}',file=sys.stderr)
    return int(bool(failures))
if __name__=='__main__': sys.exit(main())
