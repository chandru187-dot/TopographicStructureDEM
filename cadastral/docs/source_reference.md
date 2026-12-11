# Klang Valley cadastral GIS reference
Recorded: 2026-12-10 (Malaysia). Status: source metadata verified; parcel extraction, currency, accuracy, completeness and reuse permission not verified.

## Public source directory
- PLANMalaysia iPLAN: https://iplan.planmalaysia.gov.my/
- Selangor polygon layer: https://scharms.planmalaysia.gov.my/arcgis/rest/services/iPLAN/LOT_10/MapServer/0
- Kuala Lumpur polygon layer: https://scharms.planmalaysia.gov.my/arcgis/rest/services/iPLAN/LOT_14/MapServer/0
- JPS Selangor district cadastral service: https://jpsselgis.selangor.gov.my/gis/rest/services/Lot_Kadaster_MIL1/MapServer
- JUPEM official site: https://www.jupem.gov.my/
- JUPEM eBiz: https://ebiz.jupem.gov.my/

## Verified REST metadata
Both PLANMalaysia layers advertise polygon features, JSON/GeoJSON, pagination and native spatial reference 4742. The advertised maximum record counts are 1,500,000 (Selangor) and 1,000,000 (KL); these are service limits, not actual parcel counts. JPS service advertises spatial reference 3857, GeoJSON and a 2,000-record limit. District layer IDs: 1 Gombak, 2 Hulu Langat, 3 Hulu Selangor, 4 Klang, 5 Kuala Langat, 6 Kuala Selangor, 7 Petaling, 8 Sabak Bernam, 9 Sepang. Check individual layer capabilities before use.

PLANMalaysia fields: OBJECTID, Shape, NEGERI, DAERAH, MUKIM, SEKSYEN, LOT, UPI, KELUASAN. Area units are not confirmed by the layer metadata.

## Extraction plan
1. Confirm source terms and permission for extraction, storage and redistribution; public viewing does not imply an open data licence.
2. Select project-specific area of interest or district. Proposed example bounding box (west,south,east,north in WGS84): 101.25,2.75,101.95,3.50. This is a working rectangle, not an official Klang Valley boundary; revise as needed and include Putrajaya separately if required.
3. Use the read-only /query endpoint with spatial filter and inSR=4326. Obtain returnCountOnly and returnIdsOnly; compare counts. Retrieve small batches by OBJECTID, outSR=4326, f=geojson, outFields as listed above. Respect server limits and rate limits.
4. Validate IDs, polygon geometry, CRS, completeness, overlaps and comparison against independent survey control. Preserve original attributes and source date. Do not simplify master geometry without retaining the original.
5. Export KML/KMZ with transparent fills, visible parcel boundaries and clickable lot number/UPI. Store master data in GeoPackage; optional SHP and DXF for QGIS/Civil 3D, using appropriate verified projected CRS for CAD.
6. For large datasets, split KMZ by district or manageable tiles. For transport corridors, intersect with user-defined 50 m, 100 m, 500 m or 1 km buffers; clarify whether these represent distance on each side or full corridor width.
7. Record source endpoint, extraction time, AOI, CRS, IDs expected/received, failed batches, source vintage and licence. Avoid committing raw parcel data to this public repository until redistribution rights are established.

## Intended uses
Preliminary road and railway alignment screening, land parcel intersection, land acquisition scoping, Google Earth visualisation and Civil 3D reference. Coverage priorities: KL, Petaling, Klang, Gombak, Hulu Langat, Sepang and Kuala Langat. Coverage and geographic grouping must be checked for each project.

## Limitations
No actual parcel dataset or KMZ has been downloaded or validated. Public metadata was accessible on 2026-12-10, but successful live feature downloads have not been demonstrated. Use certified JUPEM cadastral plans/data and appropriate survey verification for formal land acquisition, boundaries and detailed engineering. Do not treat this reference as a legal survey.
