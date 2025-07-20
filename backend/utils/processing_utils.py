import geopandas as gpd
import rasterio
from rasterio.io import DatasetReader
from rasterio.mask import mask
import numpy as np
from typing import Tuple, Any

def clip_vector(target_gdf: gpd.GeoDataFrame, aoi_gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """
    Clips a target vector layer to the boundary of an Area of Interest (AOI).

    Ensures both layers are in the same CRS before clipping. The target
    layer will be reprojected to the AOI's CRS if they differ.

    Args:
        target_gdf: The GeoDataFrame to be clipped.
        aoi_gdf: A GeoDataFrame representing the Area of Interest boundary.

    Returns:
        A new GeoDataFrame containing the clipped features.
    """
    # Ensure CRS match, reprojecting target if necessary
    if target_gdf.crs != aoi_gdf.crs:
        print(f"CRS mismatch. Reprojecting target from {target_gdf.crs} to {aoi_gdf.crs}.")
        target_gdf = target_gdf.to_crs(aoi_gdf.crs)

    # Perform the clip
    clipped_gdf = gpd.clip(target_gdf, aoi_gdf)
    return clipped_gdf

def mask_raster_by_polygon(raster: DatasetReader, polygon_gdf: gpd.GeoDataFrame) -> Tuple[np.ndarray, Any]:
    """
    Masks a raster using a polygon boundary.

    Crops the raster to the extent of the polygon. Assumes the raster's
    NoData value is set. Reprojects the polygon to the raster's CRS if
    they do not match.

    Args:
        raster: An open Rasterio dataset object.
        polygon_gdf: A GeoDataFrame with the polygon(s) to use for masking.

    Returns:
        A tuple containing:
        - out_image (np.ndarray): The masked raster data.
        - out_transform (affine.Affine): The transform of the masked raster.
    """
    # Ensure CRS match, reprojecting polygon if necessary
    if polygon_gdf.crs != raster.crs:
        print(f"CRS mismatch. Reprojecting polygon from {polygon_gdf.crs} to {raster.crs}.")
        polygon_gdf = polygon_gdf.to_crs(raster.crs)

    # Perform the mask
    out_image, out_transform = mask(raster, polygon_gdf.geometry, crop=True)
    return out_image, out_transform

def raster_threshold_mask(raster: DatasetReader, threshold: float, op: str) -> np.ndarray:
    """
    Creates a boolean mask from a raster by applying a threshold.

    Args:
        raster: An open Rasterio dataset object.
        threshold: The numeric value to use for the threshold.
        op: The comparison operator as a string.
            Supported operators: '>', '<', '>=', '<=', '=='.

    Returns:
        A NumPy boolean array (True where the condition is met).

    Raises:
        ValueError: If an unsupported operator is provided.
    """
    # Read the first band of the raster
    data = raster.read(1)

    # Define the mapping from string operator to function
    operators = {
        '>': np.greater,
        '<': np.less,
        '>=': np.greater_equal,
        '<=': np.less_equal,
        '==': np.equal
    }

    if op not in operators:
        raise ValueError(f"Unsupported operator '{op}'. Use one of {list(operators.keys())}.")

    # Apply the operation
    boolean_mask = operators[op](data, threshold)
    return boolean_mask
