# -*- coding: utf-8 -*-
"""
Created on Wed Apr  8 08:08:47 2026

@author: rosse

FROG-NY HotSpot AirNet Sensor - Tidying Data
"""

# %% importing libraries

# module imports with: conda install -c conda-forge missing_module_here

import os
from glob import glob
import re
import pandas as pd
import pytz
import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.lines import Line2D
from matplotlib.ticker import FormatStrFormatter
# from matplotlib import cbook
from matplotlib import colors
import matplotlib.colors as mcolors
from matplotlib.patches import Rectangle
#from matplotlib.ticker import MaxNLocator
from matplotlib.ticker import AutoMinorLocator #, MultipleLocator
#import matplotlib.patches as mpatches
#from matplotlib.cbook import boxplot_stats
import numpy as np
# import math as mat
import scipy.stats as scipy
#import statsmodels.api as sm
import matplotlib.dates as md
# from matplotlib.dates import DateFormatter
import datetime as datetime
from datetime import timedelta
from windrose import WindroseAxes
# from matplotlib.ticker import FormatStrFormatter
# from matplotlib.ticker import ScalarFormatter
# import time as time
from collections import defaultdict
#import molmass
from molmass import Formula
import warnings
# import random
import textwrap
#import seaborn as sns

from pathlib import Path

# turning off italicized subperscripts and such
plt.rcParams["mathtext.default"] = 'regular'

dt_format = '%Y-%m-%d %H:%M:%S'
today = datetime.date.today().strftime('%Y%m%d')

folder_path = r'C:\Users\rosse\OneDrive - Colostate\Desktop\CSU\Research\Research Projects\Field Campaigns\Frog 2023\2025\hotspot_data_workup\AirNet'

# %% tidying files
'''
this cell reads in the .csv files, splits them up by the text headings,
and puts each one into a results dictionary
'''

def split_datasets(df):
    col1 = df.iloc[:, 0].astype(str).str.strip()
    col2 = df.iloc[:, 1].astype(str).str.strip()

    # Parse types
    dt = pd.to_datetime(col1, errors='coerce')
    num = pd.to_numeric(col2, errors='coerce')

    # Valid data = datetime + numeric
    valid_mask = dt.notna() & num.notna()

    # Create groups when invalid rows appear
    groups = (~valid_mask).cumsum()

    datasets = []
    for _, group in df.groupby(groups):
        valid_rows = group[valid_mask.loc[group.index]]

        if not valid_rows.empty:
            cleaned = pd.DataFrame({
                "datetime": pd.to_datetime(valid_rows.iloc[:, 0]),
                "value": pd.to_numeric(valid_rows.iloc[:, 1])
            }).reset_index(drop=True)

            datasets.append(cleaned)

    return datasets



files = glob(os.path.join(folder_path, "*.csv"))

result = {}

for file in files:
    df = pd.read_csv(
        file,
        header=None,
        skiprows = [0,1, 2],
        usecols=[0, 1],
        engine='python',
        sep=',',
   #     on_bad_lines='skip'
    )
   

    datasets = split_datasets(df)
    
    eastern = pytz.timezone("US/Eastern")

    for i, ds in enumerate(datasets):
        # Parse datetime as UTC first
        ds['datetime'] = pd.to_datetime(ds['datetime'], utc=False)
        # Convert to Eastern Time
     #   ds['datetime'] = ds['datetime'].dt.tz_convert(eastern)
        # Remove timezone info for Excel
        ds['datetime'] = ds['datetime'].dt.tz_localize(None)

    result[os.path.basename(file)] = {
        "temp": datasets[0] if len(datasets) > 0 else None,
        "rh": datasets[1] if len(datasets) > 1 else None,
        "pm1": datasets[2] if len(datasets) > 2 else None,
        "pm2.5": datasets[3] if len(datasets) > 3 else None,
        "pm10": datasets[4] if len(datasets) > 4 else None,
        
    }
    
# %% Exporting the results dict.


output_file = folder_path + '\\' + today + '_' + 'FROG_HS_Combined_AirNet_Data.xlsx'

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

    for file_name, data_dict in result.items():

        dfs = []

        for i, key in enumerate(["temp", "rh", "pm1", 'pm2.5', 'pm10']):
            df = data_dict.get(key)

            if df is not None:
                temp = df.copy()
                
                temp.columns = [f"{key}_{col}" for col in temp.columns]
                
                dfs.append(temp)

        if dfs:
            # Combine datasets horizontally
            combined = pd.concat(dfs, axis=1)

            # Sheet name <=31 chars
            sheet_name = os.path.splitext(file_name)[0][:31]

            combined.to_excel(writer, sheet_name=sheet_name, index=False)
