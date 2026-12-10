# Alternative cadastral sources and live query test
2026-12-10. The following are public REST directory entries, not verified downloaded parcel datasets.
- DBKL CPS Public FeatureServer, layer 3 LotKadaster_JUPEM: https://cps.dbkl.gov.my/server/rest/services/CPS_Public/CPS_Public/FeatureServer/3
- JPS Selangor FeatureServer (districts): https://jpsselgis.selangor.gov.my/gis/rest/services/Lot_Kadaster_MIL1/FeatureServer/layers
- Forestry Department Selangor cadastral layer: https://geoformatik.forestry.gov.my/arcgis/rest/services/SISTEM_EGP_PERHUTANAN/Negeri_Selangor/MapServer/51
- Forestry alternative layer 60: https://geoformatik.forestry.gov.my/arcgis/rest/services/SELANGOR_EGP/MapServer/60
- JPS flood mapping Selangor lot layer 4: https://jpsselgis.selangor.gov.my/gis/rest/services/AppHydro/Banjir/MapServer/4

Forestry layer 51 advertises polygon geometry, JSON/GeoJSON, FID, LOT, PA, LUAS_HA, LUAS_MTR and 2000 records per response. No pagination support; use ID batches only if allowed. JPS FeatureServer district layers advertise polygon features, No_Lot and GeoJSON. DBKL public service lists layer 3 as LotKadaster_JUPEM.

Direct live queries on PLANMalaysia (KL and Selangor) and JPS Petaling failed in the assistant environment due to DNS/network restrictions; browser retrieval also failed. DBKL and JPS alternative query retrieval failed. This does not establish that the servers reject normal external clients. No raw parcels obtained. No redistribution licence confirmed.
