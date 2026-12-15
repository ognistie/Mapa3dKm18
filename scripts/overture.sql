-- Executar na raiz com DuckDB 1.4.3 e a pasta .cache existente.
SET extension_directory='.cache/duckdb';
INSTALL httpfs;
LOAD httpfs;
INSTALL spatial;
LOAD spatial;
SET threads=4;
SET memory_limit='750MB';

COPY (
  SELECT id, names.primary AS title, ST_X(geometry) AS lon, ST_Y(geometry) AS lat,
         bbox, confidence, basic_category, addresses, sources, operating_status
  FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=places/type=place/*')
  WHERE bbox.xmin BETWEEN -46.8067 AND -46.7882
    AND bbox.ymin BETWEEN -23.5342 AND -23.5227 AND confidence >= 0.75
) TO '.cache/exact.json' (FORMAT JSON, ARRAY TRUE);

COPY (
  SELECT id, ST_AsGeoJSON(geometry) AS shape, height, num_floors, sources
  FROM read_parquet('s3://overturemaps-us-west-2/release/2026-11-18.0/theme=buildings/type=building/*')
  WHERE bbox.xmin BETWEEN -46.8067 AND -46.7882
    AND bbox.ymin BETWEEN -23.5342 AND -23.5227
) TO '.cache/structures.json' (FORMAT JSON, ARRAY TRUE);
