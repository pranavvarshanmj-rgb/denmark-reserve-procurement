# Replication data and code: Spatial dependence and the cost of electricity reserve procurement

**A data-driven stochastic optimisation study of Denmark (DK1 and DK2)**

Author: Pranav Varshan Mohanraj Jothimani (ORCID 0009-0009-7650-7493), independent researcher.

This package holds the data, notebooks, GIS files, result tables and figures behind the manuscript of the same title. Duplicate copies of files were removed, so each file appears once. The removed copies are listed in `10_Documentation/Removed_Duplicate_Files.csv`, and `MANIFEST_SHA256.txt` gives a checksum for every file.

## Folder structure

| Folder | Contents |
|---|---|
| `01_Raw_Data/` | Hourly DK1/DK2 load and forecast data for 2015-2019 (`DK1_DK2_2015_2019.csv`) and the Open Power System Data hourly time series (`time_series_60min_singleindex.csv`). |
| `02_Processed_Data/` | Cleaned historical data, forecast errors (`Denmark_Forecast_Errors.csv`) and the stochastic scenario sets used by the optimisation. |
| `03_Python_Notebooks/` | Notebooks 01-06, run in order: data acquisition and exploration; GIS and network modelling; scenario generation; stochastic reserve optimisation; out-of-sample economic evaluation; robustness and data quality. `Manuscript_Scripts/` holds the scripts that build the manuscript tables (`build_tables.py`) and the GIS network statistics and maps (`gis_analysis.py`). |
| `04_GIS/` | Danish PyPSA-Eur network extract (buses, lines, links), processed network layers (GeoJSON), interactive map and GIS summary tables. |
| `05_Results/` | Numbered result tables (`Table_NN_*.csv`) in `01_Statistical_Tables`, plus data-quality, model-parameter, optimisation, sensitivity and robustness outputs. `06_Robustness_and_Data_Quality/` includes `Research_Part_06_Raw_Source_Archive.zip` with the original monthly ENTSO-E CSV files (kept zipped because of their size). |
| `06_Figures/` | Figures 01-17 (PDF and PNG) and the two interactive HTML grid maps. |
| `07_Literature/` | Forsyningstilsynet (2018) report on reserve procurement in Denmark, used as a cost reference. |
| `08_Manuscript/` | Abstract and reference drafts. |
| `10_Documentation/` | Archive manifests, original checksums and the log of removed duplicate files. |

## Reproducing the results

* Python 3 with pandas, NumPy, SciPy, Matplotlib and Seaborn. The versions used for the robustness run are recorded in `05_Results/06_Robustness_and_Data_Quality/04_Documentation/Computational_Environment.json`.
* Run the notebooks in numerical order. They read and write the folders above. If a notebook cannot find a file, check the path at the top of the notebook against this layout, since duplicate copies of some files were removed.
* Random seeds are set inside the notebooks (42, 2026, 20261218 and 20261220).
* `Manuscript_Scripts/build_tables.py <results_dir> <output_dir>` regenerates the manuscript tables from the stored results.

## Data sources and terms

The raw data come from third parties, and their own terms apply:

* Open Power System Data, time series, 2020-10-06: https://doi.org/10.25832/time_series/2020-10-06
* ENTSO-E Transparency Platform (actual total load and day-ahead forecasts): https://transparency.entsoe.eu
* Energinet Data Service: https://www.energidataservice.dk
* PyPSA-Eur network data (Xiong et al., 2026): https://doi.org/10.5281/zenodo.18619025
* OpenStreetMap contributors (ODbL) and Natural Earth (public domain) for map layers.
