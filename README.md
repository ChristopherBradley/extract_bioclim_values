# WorldClim Bioclim Value Extractor

Extract climate bioclim values from WorldClim GeoTIFF files for location coordinates in a CSV file.

Note: I created this repo with the prompt "Extract WorldClim bioclim values from the zip file for each location in the CSV and output to a new CSV" using Claude Sonnet 4.5 in VSCode CoPilot.

## What it does

This tool takes:
- **Input CSV**: A file with location data (name, latitude, longitude)
- **WorldClim zip**: A file containing 19 bioclim GeoTIFF layers (wc2.1_30s_bio.zip)

And produces:
- **Output CSV**: A new file with all original columns plus 19 bioclim variables (bio_1 through bio_19)

## Setup

### 2. Install required packages

The script requires `rasterio` for reading GeoTIFF files:

```bash
pip install rasterio
```

### 3. Prepare your files

You'll need:
- **A CSV file** with location data and these required columns:
  - Latitude (or `lat`, `Lat`, etc.)
  - Longitude (or `lon`, `Lon`, etc.)
  - Any ID column (tree ID, plot ID, etc.) - will be in the first column

Example CSV format:
```csv
Mother tree,Latitude,Longitude
TREE001,-35.289,149.452
TREE002,-34.778,149.976

- **WorldClim bioclim zip file**: Download from https://www.worldclim.org/data/worldclim21.html
  - Select: Version 2.1, WorldClim 2.1 Climate Data, 30 second resolution
  - File name: `wc2.1_30s_bio.zip` (~10 GB)

## Usage

```bash
python extract_bioclim_values.py <input_csv> <bioclim_zip> <output_csv>
```

### Example

```bash
python extract_bioclim_values.py locations.csv wc2.1_30s_bio.zip output.csv
```


### Bioclim variable descriptions

| Variable | Description |
|----------|-------------|
| bio_1 | Annual Mean Temperature (°C × 10) |
| bio_2 | Mean Diurnal Range (°C × 10) |
| bio_3 | Isothermality (bio_2/bio_7) |
| bio_4 | Temperature Seasonality (standard deviation × 100) |
| bio_5 | Max Temperature of Warmest Month (°C × 10) |
| bio_6 | Min Temperature of Coldest Month (°C × 10) |
| bio_7 | Temperature Annual Range (°C × 10) |
| bio_8 | Mean Temperature of Wettest Quarter (°C × 10) |
| bio_9 | Mean Temperature of Driest Quarter (°C × 10) |
| bio_10 | Mean Temperature of Warmest Quarter (°C × 10) |
| bio_11 | Mean Temperature of Coldest Quarter (°C × 10) |
| bio_12 | Annual Precipitation (mm) |
| bio_13 | Precipitation of Wettest Month (mm) |
| bio_14 | Precipitation of Driest Month (mm) |
| bio_15 | Precipitation Seasonality (coefficient of variation) |
| bio_16 | Precipitation of Wettest Quarter (mm) |
| bio_17 | Precipitation of Driest Quarter (mm) |
| bio_18 | Precipitation of Warmest Quarter (mm) |
| bio_19 | Precipitation of Coldest Quarter (mm) |