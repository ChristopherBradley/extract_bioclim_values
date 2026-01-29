#!/usr/bin/env python3
"""
Extract WorldClim bioclim values for location data.

This script reads a CSV file with coordinates and extracts bioclim values
from a WorldClim GeoTIFF zip file for each location.

Usage:
    python extract_bioclim_values.py <input_csv> <bioclim_zip> <output_csv>

Or use the function directly:
    extract_bioclim_values('locations.csv', 'wc2.1_30s_bio.zip', 'output.csv')

CSV Format:
    The input CSV must have columns for latitude and longitude. The following
    column names are automatically detected:
    - Latitude variants: 'Latitude', 'latitude', 'Lat', 'lat'
    - Longitude variants: 'Longitude', 'longitude', 'Lon', 'lon'
    
    The first column (any name) will be treated as the location identifier.
"""

import csv
import zipfile
import sys
from rasterio.io import MemoryFile


def find_column(headers, possible_names):
    """Find a column by checking multiple possible names (case-insensitive)."""
    for col in headers:
        if col.lower() in [name.lower() for name in possible_names]:
            return col
    return None


def extract_bioclim_values(csv_file, zip_file, output_file):
    """
    Extract bioclim values from WorldClim data for locations in CSV.
    
    Args:
        csv_file: Path to CSV with latitude and longitude columns
        zip_file: Path to WorldClim bioclim zip file
        output_file: Path to output CSV file
    
    Raises:
        FileNotFoundError: If input files don't exist
        ValueError: If required columns are not found
    """
    
    try:
        import rasterio
    except ImportError:
        print("Error: rasterio is required. Install it with:")
        print("  pip install rasterio")
        sys.exit(1)
    
    # Read the input CSV
    print(f"Reading {csv_file}...")
    locations = []
    
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        
        # Find column names
        lat_col = find_column(reader.fieldnames, ['Latitude', 'latitude', 'Lat', 'lat'])
        lon_col = find_column(reader.fieldnames, ['Longitude', 'longitude', 'Lon', 'lon'])
        id_col = reader.fieldnames[0]  # Use first column as identifier
        
        if not lat_col or not lon_col:
            raise ValueError(
                f"Could not find latitude and longitude columns.\n"
                f"Available columns: {reader.fieldnames}\n"
                f"Expected columns named something like: Latitude, Longitude"
            )
        
        print(f"  ID column: {id_col}")
        print(f"  Latitude column: {lat_col}")
        print(f"  Longitude column: {lon_col}")
        
        for row in reader:
            if row[lat_col] and row[lon_col]:  # Skip empty rows
                try:
                    locations.append({
                        'id': row[id_col],
                        'latitude': float(row[lat_col]),
                        'longitude': float(row[lon_col])
                    })
                except ValueError:
                    continue
    
    print(f"Found {len(locations)} valid locations\n")
    
    # Extract and process bioclim files from zip
    bioclim_data = {}
    
    print(f"Processing bioclim data from {zip_file}...")
    with zipfile.ZipFile(zip_file, 'r') as zf:
        # Get list of bioclim files (bio_1 through bio_19)
        bio_files = sorted([f for f in zf.namelist() if f.endswith('.tif')])
        print(f"Found {len(bio_files)} bioclim files\n")
        
        # Process each bioclim variable
        for i, bio_file in enumerate(bio_files, 1):
            print(f"[{i:2d}/{len(bio_files)}] Processing {bio_file}...", end=' ', flush=True)
            
            # Extract bioclim variable number
            bio_num = int(bio_file.split('_bio_')[1].split('.')[0])
            
            # Read the GeoTIFF from zip
            with zf.open(bio_file) as f:
                with MemoryFile(f.read()) as memfile:
                    with memfile.open() as dataset:
                        # Extract values for each location
                        for loc in locations:
                            loc_id = loc['id']
                            if loc_id not in bioclim_data:
                                bioclim_data[loc_id] = {
                                    'id': loc_id,
                                    'latitude': loc['latitude'],
                                    'longitude': loc['longitude']
                                }
                            
                            # Get the raster value at the location
                            try:
                                values = list(dataset.sample([(loc['longitude'], loc['latitude'])]))
                                if values and values[0]:
                                    value = values[0][0]
                                    bioclim_data[loc_id][f'bio_{bio_num}'] = value
                                else:
                                    bioclim_data[loc_id][f'bio_{bio_num}'] = None
                            except Exception as e:
                                bioclim_data[loc_id][f'bio_{bio_num}'] = None
            
            print("Done")
    
    # Write output CSV
    print(f"\nWriting results to {output_file}...", end=' ', flush=True)
    
    # Prepare header
    header = ['id', 'latitude', 'longitude'] + [f'bio_{i}' for i in range(1, 20)]
    
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        
        for loc_id in sorted(bioclim_data.keys()):
            row = bioclim_data[loc_id].copy()
            writer.writerow(row)
    
    print("Done!")
    print(f"\n✓ Successfully saved {len(bioclim_data)} locations to {output_file}")


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print(__doc__)
        print("Example:")
        print("  python extract_bioclim_values.py locations.csv bioclim.zip output.csv")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    zip_file = sys.argv[2]
    output_file = sys.argv[3]
    
    try:
        extract_bioclim_values(csv_file, zip_file, output_file)
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
