"""Convert authorized local polygon data to a lightweight 2D boundary network.
Python 3.10+; pip install shapely pyproj fiona ezdxf
Example: python cadastral_lite.py parcels.gpkg --output lite --permission-confirmed
"""
import argparse, json, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
import fiona, ezdxf
from pyproj import CRS, Transformer
from shapely import force_2d, make_valid, union_all, line_merge
from shapely.geometry import shape, mapping, MultiLineString, box
from shapely.ops import transform


def parts(g, kind):
    if g.is_empty: return
    if g.geom_type == kind: yield g
    elif hasattr(g, 'geoms'):
        for x in g.geoms: yield from parts(x, kind)


def network(polygons):
    boundaries = [p.boundary for g in polygons for p in parts(make_valid(force_2d(g)), 'Polygon')]
    if not boundaries: raise ValueError('No polygon boundaries found')
    return list(parts(line_merge(union_all(boundaries)), 'LineString'))


def variants(lines):
    original = MultiLineString(lines)
    for tol in (0, .1, .25, .5, 1):
        result = [g.simplify(tol, preserve_topology=True) for g in lines] if tol else lines
        out = MultiLineString(result)
        # Preserve junction endpoints and reject newly non-simple networks.
        endpoints_ok = all(a.coords[0] == b.coords[0] and a.coords[-1] == b.coords[-1] for a,b in zip(lines,result))
        safe = tol == 0 or (endpoints_ok and original.is_simple and out.is_simple and all(g.is_valid and g.length>0 for g in result))
        yield tol, result, safe, sum(len(g.coords) for g in result), max(a.hausdorff_distance(b) for a,b in zip(lines,result))


def kmz(path, lines, crs, name):
    tx = Transformer.from_crs(crs, 'EPSG:4326', always_xy=True).transform
    ns = 'http://www.opengis.net/kml/2.2'; ET.register_namespace('',ns)
    def child(parent, tag, value=None):
        e=ET.SubElement(parent, '{'+ns+'}'+tag); e.text=value; return e
    root=ET.Element('{'+ns+'}kml'); doc=child(root,'Document'); child(doc,'name',name)
    style=child(doc,'Style'); style.set('id','boundary'); ls=child(style,'LineStyle'); child(ls,'color','ff00ffff'); child(ls,'width','1')
    for i in range(0,len(lines),500):
        pm=child(doc,'Placemark'); child(pm,'styleUrl','#boundary'); mg=child(pm,'MultiGeometry')
        for g in lines[i:i+500]:
            line=child(mg,'LineString'); child(line,'tessellate','1'); child(line,'coordinates',' '.join(f'{x:.8f},{y:.8f}' for x,y in transform(tx,g).coords))
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z: z.writestr('doc.kml',ET.tostring(root,encoding='utf-8',xml_declaration=True))
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None: raise RuntimeError('KMZ CRC check failed')
        ET.fromstring(z.read('doc.kml'))


def run(polygons, crs, output, name, max_tol):
    output.mkdir(parents=True,exist_ok=True); lines=network(polygons); results=[]; selected=None
    for tol, candidate, safe, vertices, deviation in variants(lines):
        path=output/f'candidate_{tol:g}m.kmz'; kmz(path,candidate,crs,name)
        size=path.stat().st_size; path.unlink()
        results.append(dict(tolerance_m=tol, vertices=vertices, max_segment_hausdorff_m=deviation, kmz_bytes=size, topology_screen_passed=safe))
        if safe and tol<=max_tol and deviation<=max_tol and (selected is None or size<selected[0]): selected=(size,tol,candidate)
    _,tol,lines=selected
    stem=output/name; kmz(stem.with_suffix('.kmz'),lines,crs,name)
    gpkg=stem.with_suffix('.gpkg')
    if gpkg.exists(): gpkg.unlink()
    with fiona.open(gpkg,'w',driver='GPKG',layer='boundaries',schema={'geometry':'LineString','properties':{}},crs_wkt=crs.to_wkt()) as dst:
        dst.writerecords({'geometry':mapping(g),'properties':{}} for g in lines)
    doc=ezdxf.new(); doc.units=6; doc.layers.new('CADASTRAL_LITE',dxfattribs={'color':2})
    for g in lines: doc.modelspace().add_lwpolyline(list(g.coords),dxfattribs={'layer':'CADASTRAL_LITE'})
    dxf=stem.with_suffix('.dxf'); doc.saveas(dxf)
    with fiona.open(gpkg) as src: assert len(src)==len(lines)
    assert len(ezdxf.readfile(dxf).modelspace().query('LWPOLYLINE'))==len(lines)
    report={'dataset':name,'input_features':len(polygons),'output_lines':len(lines),'selected_tolerance_m':tol,'projected_crs':crs.to_string(),'candidates':results,'outputs':{p.suffix:p.stat().st_size for p in [stem.with_suffix('.kmz'),gpkg,dxf]},'limitations':'Exact shared lines deduplicated. Near-coincident boundaries are not snapped. Simplification screen is not a cadastral accuracy certification. Process pilot areas separately; full-valley memory and tile stitching not implemented.'}
    (output/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',nargs='?'); p.add_argument('--layer'); p.add_argument('--output',default='cadastral_lite_output'); p.add_argument('--max-tolerance',type=float,default=.25); p.add_argument('--permission-confirmed',action='store_true'); p.add_argument('--demo',action='store_true'); a=p.parse_args()
    if not 0<=a.max_tolerance<=1: p.error('Tolerance must be 0 to 1 metre')
    crs=CRS.from_epsg(32647) # WGS84 UTM 47N, metres, not legal survey datum
    if a.demo:
        polys=[box(800000+x*20,350000+y*30,800000+(x+1)*20,350000+(y+1)*30) for x in range(10) for y in range(10)]
        name='SYNTHETIC DEMO NOT CADASTRAL'
    else:
        if not a.input or not a.permission_confirmed: p.error('Provide authorized local input and --permission-confirmed')
        with fiona.open(a.input,layer=a.layer) as src:
            if not src.crs: p.error('Input has no verified CRS')
            tx=Transformer.from_crs(src.crs,crs,always_xy=True).transform
            polys=[transform(tx,shape(f['geometry'])) for f in src if f['geometry']]
        name='Cadastral Lite - Source Reference'
    run(polys,crs,Path(a.output),name,a.max_tolerance)

if __name__=='__main__': main()
