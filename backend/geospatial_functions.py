"""Real geospatial helper functions for the GeoReasoner MVP.

These helpers intentionally use the libraries already present in the project
(GeoPandas, Shapely, NumPy, and Pandas) so the predefined tools are backed by
actual data operations instead of placeholder returns.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, MutableMapping, Sequence

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import Point, box


@dataclass
class RasterData:
    array: np.ndarray
    x_min: float = 0.0
    y_max: float = 0.0
    cell_size: float = 1.0
    crs: str | None = None

    def bounds(self) -> tuple[float, float, float, float]:
        height, width = self.array.shape[:2]
        x_max = self.x_min + width * self.cell_size
        y_min = self.y_max - height * self.cell_size
        return (self.x_min, y_min, x_max, self.y_max)


class GeospatialFunctionError(ValueError):
    pass


def _ensure_path(path_or_data: Any) -> Path:
    path = Path(str(path_or_data))
    if not path.exists():
        raise GeospatialFunctionError(f"File does not exist: {path}")
    return path


def _ensure_geodataframe(data: Any) -> gpd.GeoDataFrame:
    if isinstance(data, gpd.GeoDataFrame):
        return data.copy()

    if isinstance(data, Mapping) and "features" in data:
        return gpd.GeoDataFrame.from_features(data["features"], crs=data.get("crs"))

    if isinstance(data, (str, Path)):
        path = _ensure_path(data)
        suffix = path.suffix.lower()
        if suffix in {".geojson", ".json", ".gpkg", ".shp"}:
            return gpd.read_file(path)

    raise GeospatialFunctionError("Expected a GeoDataFrame, GeoJSON-like mapping, or supported vector file path.")


def _ensure_raster_data(raster: Any) -> RasterData:
    if isinstance(raster, RasterData):
        return raster

    if isinstance(raster, np.ndarray):
        return RasterData(array=raster)

    if isinstance(raster, Mapping):
        array = np.asarray(raster.get("array"))
        if array.size == 0:
            raise GeospatialFunctionError("Raster mapping must contain a non-empty 'array'.")
        return RasterData(
            array=array,
            x_min=float(raster.get("x_min", 0.0)),
            y_max=float(raster.get("y_max", 0.0)),
            cell_size=float(raster.get("cell_size", 1.0)),
            crs=raster.get("crs"),
        )

    if isinstance(raster, (str, Path)):
        path = _ensure_path(raster)
        suffix = path.suffix.lower()
        if suffix == ".npy":
            return RasterData(array=np.load(path, allow_pickle=False))
        if suffix == ".npz":
            loaded = np.load(path, allow_pickle=False)
            array = loaded["array"] if "array" in loaded else loaded[loaded.files[0]]
            return RasterData(
                array=array,
                x_min=float(loaded["x_min"]) if "x_min" in loaded else 0.0,
                y_max=float(loaded["y_max"]) if "y_max" in loaded else 0.0,
                cell_size=float(loaded["cell_size"]) if "cell_size" in loaded else 1.0,
                crs=str(loaded["crs"]) if "crs" in loaded else None,
            )
        if suffix == ".csv":
            return RasterData(array=np.genfromtxt(path, delimiter=","))
        if suffix == ".json":
            payload = pd.read_json(path, typ="series").to_dict()
            return _ensure_raster_data(payload)

    raise GeospatialFunctionError("Expected a RasterData, numpy array, mapping, or supported raster file path.")


def _cells_as_points(raster: RasterData) -> Iterable[tuple[int, int, Point]]:
    rows, cols = raster.array.shape[:2]
    for row in range(rows):
        y = raster.y_max - (row + 0.5) * raster.cell_size
        for col in range(cols):
            x = raster.x_min + (col + 0.5) * raster.cell_size
            yield row, col, Point(x, y)


def _subset_for_geometry(raster: RasterData, geometry) -> np.ndarray:
    min_x, min_y, max_x, max_y = geometry.bounds
    raster_min_x, raster_min_y, raster_max_x, raster_max_y = raster.bounds()
    if max_x < raster_min_x or min_x > raster_max_x or max_y < raster_min_y or min_y > raster_max_y:
        return np.array([], dtype=float)

    values: List[float] = []
    for row, col, point in _cells_as_points(raster):
        if geometry.contains(point) or geometry.touches(point):
            values.append(float(raster.array[row, col]))

    return np.asarray(values, dtype=float)


def load_vector(file_path: str) -> gpd.GeoDataFrame:
    """Load a vector dataset from disk and normalize the column order."""

    gdf = _ensure_geodataframe(file_path)
    if gdf.empty:
        raise GeospatialFunctionError(f"Vector file has no features: {file_path}")
    return gdf


def load_raster(file_path: str) -> Dict[str, Any]:
    """Load a raster-like dataset from disk.

    Supported formats for the MVP are `.npy`, `.npz`, `.csv`, and JSON payloads
    with an `array` key. The function returns a serializable dictionary.
    """

    raster = _ensure_raster_data(file_path)
    return {
        "array": raster.array,
        "x_min": raster.x_min,
        "y_max": raster.y_max,
        "cell_size": raster.cell_size,
        "crs": raster.crs,
        "bounds": raster.bounds(),
    }


def reproject(data: Any, target_crs: str) -> gpd.GeoDataFrame:
    """Reproject vector data to the requested CRS."""

    gdf = _ensure_geodataframe(data)
    if gdf.crs is None:
        raise GeospatialFunctionError("Input vector data must have a CRS before reprojection.")
    return gdf.to_crs(target_crs)


def clip_to_region(data: Any, region: Any) -> gpd.GeoDataFrame:
    """Clip a vector layer to a region boundary."""

    gdf = _ensure_geodataframe(data)
    region_gdf = _ensure_geodataframe(region)
    if region_gdf.empty:
        raise GeospatialFunctionError("Region geometry is empty.")

    if gdf.crs and region_gdf.crs and gdf.crs != region_gdf.crs:
        region_gdf = region_gdf.to_crs(gdf.crs)

    clipped = gpd.clip(gdf, region_gdf)
    if clipped.empty:
        return gpd.GeoDataFrame(columns=gdf.columns, geometry=[], crs=gdf.crs)
    return clipped


def calculate_slope(dem_raster: Any) -> Dict[str, Any]:
    """Compute a simple slope surface from a DEM array using finite differences."""

    raster = _ensure_raster_data(dem_raster)
    array = raster.array.astype(float)
    grad_y, grad_x = np.gradient(array, raster.cell_size)
    slope = np.degrees(np.arctan(np.sqrt(grad_x ** 2 + grad_y ** 2)))
    return {
        "array": slope,
        "x_min": raster.x_min,
        "y_max": raster.y_max,
        "cell_size": raster.cell_size,
        "crs": raster.crs,
        "bounds": raster.bounds(),
    }


def buffer_geometry(gdf: Any, distance: float) -> gpd.GeoDataFrame:
    """Buffer each geometry by the requested distance."""

    frame = _ensure_geodataframe(gdf)
    if frame.crs and frame.crs.is_geographic:
        frame = frame.to_crs(3857)
        buffered = frame.copy()
        buffered["geometry"] = frame.geometry.buffer(distance)
        return buffered.to_crs(gdf.crs if isinstance(gdf, gpd.GeoDataFrame) and gdf.crs else "EPSG:4326")

    buffered = frame.copy()
    buffered["geometry"] = frame.geometry.buffer(distance)
    return buffered


def intersect(gdf1: Any, gdf2: Any) -> gpd.GeoDataFrame:
    """Intersect two vector layers."""

    left = _ensure_geodataframe(gdf1)
    right = _ensure_geodataframe(gdf2)
    if left.crs and right.crs and left.crs != right.crs:
        right = right.to_crs(left.crs)
    return gpd.overlay(left, right, how="intersection")


def overlay_union(gdf1: Any, gdf2: Any) -> gpd.GeoDataFrame:
    """Union two vector layers."""

    left = _ensure_geodataframe(gdf1)
    right = _ensure_geodataframe(gdf2)
    if left.crs and right.crs and left.crs != right.crs:
        right = right.to_crs(left.crs)
    return gpd.overlay(left, right, how="union")


def rasterize_vector(gdf: Any, reference_raster: Any) -> Dict[str, Any]:
    """Rasterize a vector layer into the grid of a reference raster."""

    frame = _ensure_geodataframe(gdf)
    raster = _ensure_raster_data(reference_raster)
    output = np.zeros_like(raster.array, dtype=float)

    for row, col, point in _cells_as_points(raster):
        mask = frame.geometry.apply(lambda geometry: geometry.contains(point) or geometry.touches(point))
        output[row, col] = 1.0 if bool(mask.any()) else 0.0

    return {
        "array": output,
        "x_min": raster.x_min,
        "y_max": raster.y_max,
        "cell_size": raster.cell_size,
        "crs": raster.crs,
        "bounds": raster.bounds(),
    }


def vectorize_raster(raster: Any) -> gpd.GeoDataFrame:
    """Convert non-zero raster cells to point features."""

    raster_data = _ensure_raster_data(raster)
    records: List[Dict[str, Any]] = []
    for row, col, point in _cells_as_points(raster_data):
        value = raster_data.array[row, col]
        if np.isnan(value) or value == 0:
            continue
        records.append({"value": float(value), "geometry": point})

    return gpd.GeoDataFrame(records, geometry="geometry", crs=raster_data.crs or "EPSG:4326")


def calculate_ndvi(nir_band: Any, red_band: Any) -> Dict[str, Any]:
    """Calculate NDVI from two raster arrays."""

    nir = _ensure_raster_data(nir_band)
    red = _ensure_raster_data(red_band)
    if nir.array.shape != red.array.shape:
        raise GeospatialFunctionError("NIR and red bands must have the same shape.")

    numerator = nir.array.astype(float) - red.array.astype(float)
    denominator = nir.array.astype(float) + red.array.astype(float)
    denominator[denominator == 0] = np.nan
    ndvi = np.divide(numerator, denominator)
    return {
        "array": ndvi,
        "x_min": nir.x_min,
        "y_max": nir.y_max,
        "cell_size": nir.cell_size,
        "crs": nir.crs,
        "bounds": nir.bounds(),
    }


def resample_raster(raster: Any, scale: float) -> Dict[str, Any]:
    """Resample a raster array by a scale factor using nearest-neighbour slicing."""

    raster_data = _ensure_raster_data(raster)
    if scale <= 0:
        raise GeospatialFunctionError("Scale must be greater than zero.")

    array = raster_data.array
    if scale == 1:
        resampled = array.copy()
    elif scale > 1:
        step = int(round(scale))
        resampled = array[::step, ::step]
    else:
        repeat = int(round(1 / scale))
        resampled = np.repeat(np.repeat(array, repeat, axis=0), repeat, axis=1)

    return {
        "array": resampled,
        "x_min": raster_data.x_min,
        "y_max": raster_data.y_max,
        "cell_size": raster_data.cell_size * (scale if scale > 0 else 1.0),
        "crs": raster_data.crs,
        "bounds": raster_data.bounds(),
    }


def mask_raster(raster: Any, mask: Any) -> Dict[str, Any]:
    """Mask raster cells to the provided vector geometry."""

    raster_data = _ensure_raster_data(raster)
    mask_gdf = _ensure_geodataframe(mask)
    if mask_gdf.crs and raster_data.crs and str(mask_gdf.crs) != str(raster_data.crs):
        mask_gdf = mask_gdf.to_crs(raster_data.crs)

    combined = mask_gdf.unary_union
    masked = np.full_like(raster_data.array, np.nan, dtype=float)
    for row, col, point in _cells_as_points(raster_data):
        if combined.contains(point) or combined.touches(point):
            masked[row, col] = float(raster_data.array[row, col])

    return {
        "array": masked,
        "x_min": raster_data.x_min,
        "y_max": raster_data.y_max,
        "cell_size": raster_data.cell_size,
        "crs": raster_data.crs,
        "bounds": raster_data.bounds(),
    }


def fill_nulls_raster(raster: Any) -> Dict[str, Any]:
    """Fill NaN cells using the mean of available neighbors."""

    raster_data = _ensure_raster_data(raster)
    array = raster_data.array.astype(float)
    filled = array.copy()

    nan_positions = np.argwhere(np.isnan(filled))
    for row, col in nan_positions:
        row_min = max(0, row - 1)
        row_max = min(filled.shape[0], row + 2)
        col_min = max(0, col - 1)
        col_max = min(filled.shape[1], col + 2)
        window = filled[row_min:row_max, col_min:col_max]
        neighbors = window[~np.isnan(window)]
        filled[row, col] = float(neighbors.mean()) if neighbors.size else 0.0

    return {
        "array": filled,
        "x_min": raster_data.x_min,
        "y_max": raster_data.y_max,
        "cell_size": raster_data.cell_size,
        "crs": raster_data.crs,
        "bounds": raster_data.bounds(),
    }


def compute_zonal_stats(raster: Any, zones: Any) -> pd.DataFrame:
    """Compute per-zone summary statistics for a raster."""

    raster_data = _ensure_raster_data(raster)
    zones_gdf = _ensure_geodataframe(zones)
    if zones_gdf.empty:
        raise GeospatialFunctionError("Zones layer is empty.")

    if zones_gdf.crs and raster_data.crs and zones_gdf.crs != raster_data.crs:
        zones_gdf = zones_gdf.to_crs(raster_data.crs)

    stats: List[Dict[str, Any]] = []
    for index, row in zones_gdf.iterrows():
        values = _subset_for_geometry(raster_data, row.geometry)
        if values.size == 0:
            stats.append({"zone_index": index, "count": 0, "mean": np.nan, "min": np.nan, "max": np.nan})
            continue

        stats.append(
            {
                "zone_index": index,
                "count": int(values.size),
                "mean": float(np.nanmean(values)),
                "min": float(np.nanmin(values)),
                "max": float(np.nanmax(values)),
            }
        )

    return pd.DataFrame(stats)


def merge_rasters(rasters: List[str]) -> Dict[str, Any]:
    """Merge rasters by averaging their arrays."""

    if not rasters:
        raise GeospatialFunctionError("At least one raster is required.")

    raster_data = [_ensure_raster_data(raster) for raster in rasters]
    arrays = [item.array.astype(float) for item in raster_data]
    shapes = {array.shape for array in arrays}
    if len(shapes) != 1:
        raise GeospatialFunctionError("All rasters must share the same shape to be merged.")

    merged = np.nanmean(np.stack(arrays, axis=0), axis=0)
    base = raster_data[0]
    return {
        "array": merged,
        "x_min": base.x_min,
        "y_max": base.y_max,
        "cell_size": base.cell_size,
        "crs": base.crs,
        "bounds": base.bounds(),
    }


def merge_vectors(gdfs: List[Any]) -> gpd.GeoDataFrame:
    """Merge multiple vector layers into a single GeoDataFrame."""

    frames = [_ensure_geodataframe(gdf) for gdf in gdfs]
    if not frames:
        raise GeospatialFunctionError("At least one vector dataset is required.")

    base_crs = frames[0].crs
    aligned_frames = []
    for frame in frames:
        if base_crs and frame.crs and frame.crs != base_crs:
            aligned_frames.append(frame.to_crs(base_crs))
        else:
            aligned_frames.append(frame)

    return gpd.GeoDataFrame(pd.concat(aligned_frames, ignore_index=True), geometry="geometry", crs=base_crs)


def reclassify_raster(raster: Any, rules: Dict[Any, Any]) -> Dict[str, Any]:
    """Map raster values to new categories according to the supplied rules."""

    raster_data = _ensure_raster_data(raster)
    array = raster_data.array.astype(float)
    output = np.full_like(array, np.nan, dtype=float)

    sorted_rules = sorted(rules.items(), key=lambda item: float(item[0]))
    thresholds = [float(key) for key, _ in sorted_rules]
    categories = [float(value) for _, value in sorted_rules]

    for row in range(array.shape[0]):
        for col in range(array.shape[1]):
            value = array[row, col]
            if np.isnan(value):
                continue
            category = categories[-1]
            for threshold, mapped_value in zip(thresholds, categories):
                if value <= threshold:
                    category = mapped_value
                    break
            output[row, col] = category

    return {
        "array": output,
        "x_min": raster_data.x_min,
        "y_max": raster_data.y_max,
        "cell_size": raster_data.cell_size,
        "crs": raster_data.crs,
        "bounds": raster_data.bounds(),
    }


def normalize_raster(raster: Any) -> Dict[str, Any]:
    """Normalize raster values to the 0-1 range."""

    raster_data = _ensure_raster_data(raster)
    array = raster_data.array.astype(float)
    min_value = float(np.nanmin(array))
    max_value = float(np.nanmax(array))
    if max_value == min_value:
        normalized = np.zeros_like(array, dtype=float)
    else:
        normalized = (array - min_value) / (max_value - min_value)

    return {
        "array": normalized,
        "x_min": raster_data.x_min,
        "y_max": raster_data.y_max,
        "cell_size": raster_data.cell_size,
        "crs": raster_data.crs,
        "bounds": raster_data.bounds(),
    }


def calculate_distance(gdf: Any) -> Dict[str, Any]:
    """Calculate point-to-point distance from the first geometry centroid."""

    frame = _ensure_geodataframe(gdf)
    if frame.empty:
        raise GeospatialFunctionError("Vector data is empty.")

    if frame.crs and frame.crs.is_geographic:
        projected = frame.to_crs(3857)
    else:
        projected = frame.copy()

    origin = projected.geometry.iloc[0].centroid
    distances = projected.geometry.centroid.distance(origin)
    result = projected.copy()
    result["distance_from_origin"] = distances
    return result


AVAILABLE_FUNCTIONS = [
    load_vector,
    load_raster,
    reproject,
    clip_to_region,
    calculate_slope,
    buffer_geometry,
    intersect,
    overlay_union,
    rasterize_vector,
    vectorize_raster,
    calculate_ndvi,
    resample_raster,
    mask_raster,
    fill_nulls_raster,
    compute_zonal_stats,
    merge_rasters,
    merge_vectors,
    reclassify_raster,
    normalize_raster,
    calculate_distance,
]
