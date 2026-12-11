# Klang Valley Cadastral Lite

Lightweight 2D cadastral boundary polylines for preliminary transport and road alignment work.

## Start here
- [Local QGIS/Python instructions](docs/LITE_USAGE.md)
- [Primary GIS sources and extraction plan](docs/source_reference.md)
- [Alternative public GIS services](docs/alternative_sources.md)
- [Actual connectivity probe results](tests/probe_results_2026-12-10.md)
- [Synthetic converter validation](tests/synthetic_pilot_validation.json)

## Project layout
- `extract_kmz.py`: source polygon query/export tool, requiring permission confirmation.
- `cadastral_lite.py`: lightweight boundary converter; shared line deduplication and conservative simplification.
- `requirements.txt`: Python dependencies.
- `docs/`: source documentation and usage.
- `tests/`: recorded connectivity and synthetic pilot results.
- `data/`: local authorized source data; excluded from Git.
- `outputs/`: local KMZ, DXF and GeoPackage output; excluded from Git.
- `../.github/workflows/cadastral-probe.yml`: bounded connectivity test, counts only.

## Status (11 December 2026)
Connectivity: 3 of 5 queried sources returned positive counts in the initial pilot rectangle. This does not establish geometry download, coverage of the entire valley or permission to reuse.
Converter: tested with 100 synthetic parcels; 216 output lines, 2,067-byte KMZ, 45% reduction in duplicate-inclusive boundary length. These are synthetic results only.
Pending: authorized actual geometry extraction, laptop QGIS execution, screen-to-vector tracing, tiled full-valley processing and validation.

## Reproduce the demo
From this directory, use an installed Python 3.10+ environment:
```powershell
python -m pip install -r requirements.txt
python cadastral_lite.py --demo --output outputs/demo
```
For actual inputs, follow the local instructions. The public repository is for code and documentation, not restricted datasets. Real cadastral geometry has not been downloaded or committed. Use certified JUPEM data for legal boundaries and formal land acquisition.

Existing extractor script paths are preserved for compatibility. Previous versions and reorganized documents remain available in Git history.
