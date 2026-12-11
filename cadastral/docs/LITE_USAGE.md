# Cadastral Lite — local workflow

Use only parcel geometry that you are authorized to process. The successful server count probe is not a geometry download or a licence. Export a small authorized QGIS polygon selection to a GeoPackage (right-click layer > Export > Save Selected Features As). Retain the source CRS, and do not overwrite the original. Use Windows PowerShell with an installed Python 3.10+:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install "shapely>=2.0" pyproj fiona ezdxf
.\.venv\Scripts\python.exe cadastral_lite.py --demo --output demo
.\.venv\Scripts\python.exe cadastral_lite.py parcels.gpkg --output lite --permission-confirmed
```

Run from the cadastral folder. Use --layer NAME if necessary. Outputs: yellow 1-pixel KMZ, 2D LWPOLYLINE DXF in WGS84 UTM zone 47N metres (EPSG:32647), GeoPackage line layer, validation.json. No parcel attributes or labels. Default maximum simplification tolerance 0.25 m, tested candidates 0/0.1/0.25/0.5/1 m; selects smallest KMZ passing conservative topology and deviation screens within tolerance. Use --max-tolerance 0 to avoid simplification. Import DXF into Civil 3D with the stated coordinate system, not as latitude/longitude. Output names are reused within the chosen output folder; use a new folder for each area.

Verified local synthetic pilot, 2026-12-10: 100 rectangular parcels (20 x 30 m), 216 merged line features, 436 vertices; 5,500 m unique line length versus 10,000 m summed original perimeters, 45% reduction. All five tolerance candidates produce identical 2,067-byte KMZ; zero tolerance selected. GeoPackage 131,072 bytes, DXF 46,659 bytes. ZIP CRC, XML parsing, line counts in all three formats and independent expected grid length checked. This is a synthetic software test, NOT real land boundaries or an estimate of full-valley size. QGIS itself not available in the test environment. Full-valley streaming/tiling, screen tracing, automatic live downloads and resume not implemented in this converter. Existing extract_kmz.py is a separate source query tool and requires permission confirmation. Do not publish restricted raw data in the public repository.
