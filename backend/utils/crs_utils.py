import geopandas as gpd
import rasterio
from rasterio.io import DatasetReader
from rasterio.warp import calculate_default_transform, reproject, Resampling
from typing import Union, Tuple, Optional

GeospatialLayer = Union[gpd.GeoDataFrame, DatasetReader]

def get_crs(layer: GeospatialLayer) -> Optional[rasterio.crs.CRS]:
    """
    Detects and returns the Coordinate Reference System (CRS) of a layer.

    Args:
        layer: A GeoPandas GeoDataFrame or a Rasterio dataset object.

    Returns:
        The rasterio.crs.CRS object of the layer, or None if input is invalid.
    """
    if hasattr(layer, 'crs'):
        return layer.crs
    else:
        print("Error: Input layer is not a valid GeoDataFrame or Rasterio dataset.")
        return None

def reproject_vector(gdf: gpd.GeoDataFrame, target_crs: Union[str, int, dict]) -> gpd.GeoDataFrame:
    """
    Reprojects a GeoDataFrame to a target CRS.

    Args:
        gdf: The GeoDataFrame to reproject.
        target_crs: The target CRS. Can be an EPSG code (e.g., 4326),
                    a WKT string, or a Proj4 dictionary.

    Returns:
        A new GeoDataFrame in the target CRS.
    """
    print(f"Reprojecting vector from '{gdf.crs}' to '{target_crs}'...")
    return gdf.to_crs(target_crs)

def reproject_raster(input_path: str, output_path: str, target_crs: Union[str, int, dict]):
    """
    Reprojects a raster file to a new CRS and saves it to disk.

    Args:
        input_path: Path to the source raster file.
        output_path: Path to save the new, reprojected raster file.
        target_crs: The target CRS (e.g., 'EPSG:4326').
    """
    print(f"Reprojecting raster '{input_path}' to '{target_crs}'...")
    with rasterio.open(input_path) as src:
        # Calculate the transformation matrix and dimensions for the new raster
        transform, width, height = calculate_default_transform(
            src.crs, target_crs, src.width, src.height, *src.bounds)

        kwargs = src.meta.copy()
        kwargs.update({
            'crs': target_crs,
            'transform': transform,
            'width': width,
            'height': height
        })

        with rasterio.open(output_path, 'w', **kwargs) as dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rasterio.band(src, i),
                    destination=rasterio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=target_crs,
                    resampling=Resampling.nearest
                )
    print(f"Reprojected raster saved to '{output_path}'")


def auto_match_crs(layer1: GeospatialLayer, layer2: GeospatialLayer, layer2_output_path: Optional[str] = None) -> Tuple[GeospatialLayer, GeospatialLayer]:
    """
    Automatically reprojects a second layer to match the CRS of a first layer.

    Args:
        layer1: The reference layer (GeoDataFrame or Rasterio dataset).
        layer2: The layer to be reprojected (GeoDataFrame or Rasterio dataset).
        layer2_output_path: Required path to save the new raster if layer2 is
                              a raster that needs reprojection.

    Returns:
        A tuple containing (layer1, reprojected_layer2).
        The reprojected layer will be an in-memory GeoDataFrame for vectors,
        or a newly opened Rasterio dataset from the output file for rasters.
    """
    crs1 = get_crs(layer1)
    crs2 = get_crs(layer2)

    if crs1 == crs2:
        print("CRS already match. No reprojection needed.")
        return layer1, layer2

    print("CRS do not match. Attempting to reproject the second layer.")
    target_crs = crs1

    # Case 1: The layer to be reprojected is a vector
    if isinstance(layer2, gpd.GeoDataFrame):
        reprojected_layer2 = reproject_vector(layer2, target_crs)
        return layer1, reprojected_layer2

    # Case 2: The layer to be reprojected is a raster
    elif isinstance(layer2, DatasetReader):
        if not layer2_output_path:
            raise ValueError("`layer2_output_path` must be provided to save reprojected raster.")
        # The input path for the raster is in its name attribute
        reproject_raster(layer2.name, layer2_output_path, target_crs)
        reprojected_layer2 = rasterio.open(layer2_output_path)
        return layer1, reprojected_layer2

    else:
        raise TypeError("Unsupported layer type for layer2.")