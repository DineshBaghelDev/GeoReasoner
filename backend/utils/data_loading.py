import os
import pandas as pd
import geopandas as gpd
import glob
import fiona
import rasterio
from rasterio.io import DatasetReader
from typing import Optional, List


def load_vector(path: str) -> Optional[gpd.GeoDataFrame]:
    """
    Loads a vector file from the specified path into a GeoDataFrame.

    This function supports various vector formats including .shp, .geojson, .kml,
    and others supported by the underlying Fiona and GDAL drivers. It also
    explicitly enables the KML driver for convenience.

    Args:
        path: The absolute or relative path to the vector file.

    Returns:
        A GeoDataFrame containing the vector data if the file is loaded
        successfully. Returns None if the file is not found or an error

        occurs during loading.
    """
    try:
        # Explicitly enabling the KML driver for Fiona, pulled from docs IDK what it really does
        fiona.drvsupport.supported_drivers['KML'] = 'r'

        gdf = gpd.read_file(path)
        return gdf
    except fiona.errors.DriverError as e:
        print(f"Error loading file: {e}")
        print("Please ensure the file path is correct and the format is supported.")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def load_raster(path: str) -> Optional[DatasetReader]:
    """
    Loads a raster file from the specified path.

    This function supports various raster formats including .tif, .img, .nc,
    and others supported by the underlying GDAL drivers.

    Args:
        path: The absolute or relative path to the raster file.

    Returns:
        A rasterio dataset object if the file is loaded successfully.
        Returns None if the file is not found or an error occurs.
    """
    try:
        dataset = rasterio.open(path)
        return dataset
    except rasterio.errors.RasterioIOError as e:
        print(f"Error opening raster file: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def load_csv_as_points(path: str, lat_col: str, lon_col: str) -> Optional[gpd.GeoDataFrame]:
    """
    Reads a CSV file and converts it into a GeoDataFrame of points.

    Args:
        path: The path to the CSV file.
        lat_col: The name of the column containing latitude values.
        lon_col: The name of the column containing longitude values.

    Returns:
        A GeoDataFrame with point geometries, or None if an error occurs.
    """
    try:
        # Read the csv file using pandas
        df = pd.read_csv(path)

        if lat_col not in df.columns or lon_col not in df.columns:
            print(f"Error: Latitude ('{lat_col}') or Longitude ('{lon_col}') column not found in the CSV.")
            return None

        # Create a GeoDataFrame
        gdf = gpd.GeoDataFrame(
            df,
            geometry=gpd.points_from_xy(df[lon_col], df[lat_col]),
            crs="EPSG:4326"  # WGS84 projection
        )
        return gdf
    except FileNotFoundError:
        print(f"Error: The file was not found at {path}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def list_layers(folder: str) -> List[str]:
    """
    Scans a folder and returns a list of paths to usable geospatial files.

    Args:
        folder: The path to the folder to scan.

    Returns:
        A list of file paths for found geospatial layers.
    """
    if not os.path.isdir(folder):
        print(f"Error: Folder not found at '{folder}'")
        return []

    # Common geospatial file extensions for vector and raster format
    extensions = [
        ".shp", ".geojson", ".kml", ".gpkg", #these are vector format
        ".tif", ".tiff", ".img", ".nc" # these are raster format
    ]

    found_files = []
    for ext in extensions:
        # The '**' pattern enables recursive search in subdirectories
        pattern = os.path.join(folder, '**', f'*{ext}')
        found_files.extend(glob.glob(pattern, recursive=True))

    return found_files
