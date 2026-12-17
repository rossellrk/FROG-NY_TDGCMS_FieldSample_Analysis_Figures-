# -*- coding: utf-8 -*-
"""
Created on Wed Apr  8 09:31:52 2026
Updated on Thur Aug 6 12:53 pm 2026
@author: rosse

Analysis of the HotSpot Samples - no camsco samples

ND in the ground-site data has been replaced with propagated DL/2!!!!!!!!!!!

"""

# %% importing libraries

# module imports with: conda install -c conda-forge missing_module_here

import os
from glob import glob
import re
import pandas as pd
import pytz
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib import cm
from matplotlib.lines import Line2D
from matplotlib.ticker import FormatStrFormatter
from matplotlib.colors import TwoSlopeNorm
import matplotlib.ticker as mticker
# from matplotlib import cbook
from matplotlib import colors
import matplotlib.colors as mcolors
from matplotlib.patches import Rectangle
#from matplotlib.ticker import MaxNLocator
from matplotlib.ticker import AutoMinorLocator #, MultipleLocator
import matplotlib.patches as mpatches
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
import seaborn as sns

from pathlib import Path
import collections

#import distinctipy

# turning off italicized subperscripts and such
plt.rcParams["mathtext.default"] = 'regular'

dt_format = '%Y-%m-%d %H:%M:%S'
today = datetime.date.today().strftime('%Y%m%d')


# %% switching between personal and work computers

# Uncomment to switch between b/c this is redonk:
# work
drive_folder = Path(r'C:\Users\rossellr\OneDrive - Colostate\Desktop')

# home
#drive_folder = Path(r'C:\\Users\\rosse\\OneDrive - Colostate\\Desktop')

# %% fuctions

plt.rcParams["mathtext.default"] = 'regular' # getting rid of italics with subscripts
plt.rcParams["mathtext.fontset"] = 'dejavusans' # setting font for subscripted numbers

# function to read in most recent csv file given a folder path and a file end string
def find_updated_csv(path, string):
    folder = Path(path)
    matching_files = [
        f for f in folder.glob("*.csv")
        if string in f.name
    ]
    if not matching_files:
        raise FileNotFoundError(f"No CSV files found containing '{string}'")
    most_recent_file = max(
        matching_files,
        key=lambda f: int(f.stem[:8])
    )
    print(f"Most recent file: {most_recent_file.name}")
    return most_recent_file


def find_updated_excel(path, string):
    folder = Path(path)
    matching_files = [
        f for f in folder.glob("*.xlsx")
        if string in f.name
    ]
    if not matching_files:
        raise FileNotFoundError(f"No files found containing '{string}'")
    most_recent_file = max(
        matching_files,
        key=lambda f: int(f.stem[:8])
    )
    print(f"Most recent file: {most_recent_file.name}")
    return most_recent_file

# removing commas and replace with underscores
def remove_commas(text):
    chars_to_replace = [','] # text to remove
    for char in chars_to_replace:
        text = str(text)
        text = text.replace(char, '_') 
    return text

# removing 'peak' labels and other text from cmpd names
def remove_text(text, to_replace):
    text = str(text)
    if isinstance(to_replace, str):
        to_replace = [to_replace]
    for char in to_replace:
        text = text.replace(char, '') 
    return text

# function to add totals to the top of each bar in the bar plot
def add_bar_totals(ax, df, fontsize, fontweight, units):
    n_rows = len(df)
    n_cols = len(df.columns)

    totals = df.sum(axis=1)

    for i in range(n_rows):
        # Get all bars for this row (group)
        group_bars = [ax.patches[j * n_rows + i] for j in range(n_cols)]
        
        # Center of the group
        x_positions = [bar.get_x() + bar.get_width() / 2 for bar in group_bars]
        x_center = sum(x_positions) / len(x_positions)

        # Top of tallest bar in the group
        max_height = max(bar.get_height() for bar in group_bars)

        # Offset (dynamic)
        offset = max(max_height * 0.05, 0.1)

        ax.text(
            x_center,
            max_height + offset,
            f'{totals.iloc[i]:0.1f} {units}',
            ha='center',
            va='top',
            fontsize=fontsize,
            fontweight=fontweight
        )

# function to plot a heatmap
def heatmap_plot(
        df,
        x_size, 
        y_size, 
        dpi,
        cmap,
        linewidths,
        xlabel,
        xlabel_fontsize,
        ylabel,
        ylabel_fontsize,
        title,
        title_fontsize,
        x_rotation,
        y_rotation,
        linecolor,
        xticklabel_fontsize,
        yticklabel_fontsize,
        square,
        colorbar_label,
        colorbar_fontsize,
        colorbar_ticks_fontsize
        ):
    df = df.copy() # dont want to over-write anything
    
    fig, ax = plt.subplots(
        figsize = (x_size, y_size), 
                           dpi = dpi
                           )
  #  norm = TwoSlopeNorm(vmin = df.values.min(), vcenter = 0, vmax = df.values.max()) # normalizing colorbar to center around zero
    #plot
    ax = sns.heatmap(df,
                         annot = False, 
                         cmap = cmap,
                         linewidths = linewidths,
                         linecolor = linecolor,
                         norm = mcolors.LogNorm(),
                         square = square)
    # colorbar:
    cbar = ax.collections[0].colorbar
    tick_values = np.linspace(df.values.min(), df.values.max(), 10) 
    cbar.set_ticks(tick_values)
    cbar.ax.tick_params(labelsize = colorbar_ticks_fontsize)
    cbar.set_label(colorbar_label, fontsize = colorbar_fontsize)
    # plot labels:
    plt.title(label = title, fontsize = title_fontsize)
    plt.xlabel(xlabel = xlabel, fontsize = xlabel_fontsize)
    plt.ylabel(ylabel = ylabel, fontsize = ylabel_fontsize)
    # axis ticks
    ax.set_xticks(range(len(df.columns)), labels = df.columns, 
                  rotation = x_rotation, fontsize = xticklabel_fontsize)
    ax.set_yticks(range(len(df.index)), labels = df.index, 
                  rotation = y_rotation, fontsize = yticklabel_fontsize)
    
    plt.show()
    
# function to simple correlation plots
def simple_corr_plot (axis, x, y, df, num_dec, sci_note, show_slope, show_r, show_both,
                   color, linecolor, lw, linestyle, label_fontsize, tick_fontsize, 
                   fontweight, markersize, legend_fontsize, loc,
                   x_unit, y_unit):
    
    import statsmodels.api as sm
    df_all = df.copy()
    
    # OLS model:
    y_variable_all = df_all[y]
    x_variable_all = df_all[x]
    pearson_all = scipy.pearsonr(x_variable_all, y_variable_all).statistic # getting r-value
    x_variable_all = sm.add_constant(x_variable_all)
    model_all = sm.OLS(y_variable_all, x_variable_all).fit() # running ols model
    y_pred_all = model_all.predict(x_variable_all)
    
    
    if sci_note == True:
        note = 'E'
    else:
        note = 'f'
    
    if show_both == True:
        label = f'slope = {model_all.params.iloc[1]:{num_dec}{note}} (±{model_all.bse.iloc[1]:{num_dec}{note}})\nr: {pearson_all:.2f}'
    elif show_slope == True:
        label = f'slope = {model_all.params.iloc[1]:{num_dec}f} (±{model_all.bse.iloc[1]:{num_dec}f})'
    elif show_r == True:
        label = f'r: {pearson_all:.2f}'
    else:
        label = ''
    
    # creating the plot
    axis.plot(df_all[x], df_all[y],
            linestyle = '',
            marker = 'o',
            markersize = markersize,
            color = color,
            mec = 'black',
            )
    axis.plot(df_all[x], y_pred_all,
            color = linecolor,
            lw = lw,
            alpha = 0.8,
            linestyle = linestyle,
           # dashes = (5, 10), # manually changing the dash spacing of the line
           # label = f'{model_all.params.iloc[1]:0.2E}'
            label = label
            )
    axis.legend(
        fontsize = legend_fontsize,
        loc = loc
        )
    axis.set_xticks(
        ticks = np.linspace(df_all[x].min(), df_all[x].max(), 5),
        labels = np.linspace(df_all[x].min(), df_all[x].max(), 5),
        fontsize = tick_fontsize,
        weight = fontweight
        )
    axis.set_yticks(
        ticks = np.linspace(df_all[y].min(), df_all[y].max(), 5),
        labels = np.linspace(df_all[y].min(), df_all[y].max(), 5),
        fontsize = tick_fontsize,
        weight = fontweight
        )
    axis.set_xlabel(f'{x} ({x_unit})', 
                  size = label_fontsize, 
                  fontweight = fontweight)
    axis.set_ylabel(f'{y} ({y_unit})',
                  size = label_fontsize, 
                  fontweight = fontweight)
    axis.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    axis.xaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    


# %% reading in metadata

# turning off "A value is trying to be set on a copy of a slice " warning b/c its annoying
pd.options.mode.chained_assignment = None  # default='warn' 

# airnet metadata
path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'hotspot_data_workup' / 'python' / 'input'
string = '_FROG_HS_Combined_AirNet_Data'
# function will read in most recently generated file
updated_file = find_updated_excel(path, string)

data = pd.read_excel(updated_file, sheet_name = None)
meta_data = {}
variables = [
    'temp',
    'rh',
    'pm1',
    'pm2.5',
    'pm10'
    ]

for sample_name, df in data.items():
    sample_dict = {}
    datetime = df.iloc[:, 0].copy()
    for i, name in enumerate(variables):
        block = df.iloc[:, i*2:(i*2) + 2].copy()
        block.columns = ["datetime", name]

        # ensure datetime format
        block["datetime"] = pd.to_datetime(block["datetime"])
        sample_dict[name] = block

    meta_data[sample_name] = sample_dict

# getting list of locations
keys_list = list(meta_data.keys())
sample_locations = []
for i in keys_list:
    new_i = re.sub(r'[\d+^_]', '', i)
    sample_locations.append(new_i)
# re-naming some specific vales
sample_locations[0] = 'botanicalgarden'
sample_locations[1] = 'botanicalgardenfb'
sample_locations[4] = 'WWTP'
sample_locations.insert(8, 'fb')
# putting in correct order
order = [0, 1, 2, 3, 5, 4, 6, 7, 8, 9, 10, 12, 11, 14, 13]
sample_locations = [sample_locations[i] for i in order]
del sample_locations[11:15] # removing camsco samples

# reading in logbook
path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'hotspot_data_workup'  
file = 'HotSpot_Logbook.xlsx'

hs_logbook = pd.read_excel(path / file, 
                           skiprows = [0, 1, 2],
                           parse_dates = ['Collection Start Time', 'Collection End Time'])
hs_logbook.rename(
    columns = {
        'Collection Start Time' : 'start_time',
        'Collection End Time' : 'end_time'
        }, inplace = True)
hs_logbook.drop([11, 12, 13, 14, 15], inplace = True)


# compound reference data
path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'hotspot_data_workup' / 'python' / 'input'
string = '_hotspot_compound_ref_data.csv'
updated_file = find_updated_csv(path, string) 
cmpd_ref_data = pd.read_csv(updated_file,
                            usecols = [
                                'Compound',
                                'Interesting',
                                'Standard Code',
                                'CAS',
                                'Molecular Weight (g/mol)',
                                'Molecular Formula'
                                ]
                            )
# dropping compounds w/ "non-interesting flag"
rows = cmpd_ref_data[cmpd_ref_data["Interesting"] == 'N'].index
cmpd_ref_data.drop(rows, inplace = True)
cmpd_ref_data.set_index('Compound', inplace = True)
# cleaning up names
replace_text_list = [
    'EIC', 'RT Match', 'Millet', 'Std-', ' Std', 'VOC3/4/', 'VOC4/', 'VOC3', 'VOC4', '/', 'Terp', 
    '( 4)', '(4)', '*', 
    '()', '( )'
    ]
# need compounds as columns 
cmpd_ref_data = cmpd_ref_data.transpose()
for df in [cmpd_ref_data]: 
  #  df.columns = [remove_commas(x) for x in df.columns] # replacing all commas with underscores
    df.columns = [remove_text(x, replace_text_list) for x in df.columns]
    df.columns = df.columns.str.rstrip() # weird spaces after the text removal
    df.columns = df.columns.str.lstrip()
    df.rename(columns = { # just manually  changing the problem children
        'Dibutoxymethane' : 'dibutoxymethane',
        'pentanoic acid_ 2-ethylhexyl ester' : 'pentanoic acid_2-ethylhexyl ester',
        'homosalate 2' : 'homosalate',
        '2-tert-butylcyclohexyl acetate peak 2' : '2-tert-butylcyclohexyl acetate 2',
        '2-tert-butylcyclohexyl acetate peak 1' : '2-tert-butylcyclohexyl acetate 1',
        '2-tert-butylcyclohexyl acetate' : '2-tert-butylcyclohexyl acetate 1',
        '4-chlorobenzotrifluoride  1' : '4-chlorobenzotrifluoride 1',
        'methylnapthalene 2' : 'methylnaphthalene 2',
        'methyl isobutyl ketone .1' : 'methyl isobutyl ketone',
        'decamethylcyclopentasiloxane' : 'D5-siloxane',
        'pentanoic acid, 2-ethylhexyl ester' : 'pentanoic acid_2-ethylhexyl ester',
        '1,2,4-trifluorobenzene' : '1_2_4-trifluorobenzene'
        }, inplace = True)
    df.columns = df.columns.str.rstrip() #cleaning up the final names
    df.columns = df.columns.str.lstrip()
# resetting df
cmpd_ref_data = cmpd_ref_data.transpose()
cmpd_ref_data.reset_index(inplace = True)
cmpd_ref_data.rename(columns = {'index' : 'Compound'}, inplace = True)

# # building a df to check what mismatches between reference and another df 
# # need column names as indicies
# ref = cmpd_ref_data.copy()
# ref.set_index('Compound', inplace = True)
# # these df look for differences between the two indicies
# only_in_ref = ref.index.difference(test.index) 
# only_in_ground = test.index.difference(ref.index)
# mismatches = pd.DataFrame( # putting them all together
#     [(entry, 'ref') for entry in only_in_ref]
#     + [(entry, 'test') for entry in only_in_ground],
#     columns = ['entry', 'source']
# )

# progagated DL (ppb)
path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'hotspot_data_workup' / 'python' / 'input'
string = '_DL_propagated_ppb.csv'
updated_file = find_updated_csv(path, string) 
DL_ppb = pd.read_csv(updated_file)
DL_ppb.rename(columns = {'code' : 'std_code'}, inplace = True)
DL_ppb.set_index('std_code', inplace = True)
DL_ppb['half_DL_ppb'] = DL_ppb['DL_ppb'] / 2

# %% reading in ground-site data

path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'ground_data_workup' / 'python' / 'outputs'
string = '_groundVOCs_all_compounds_requant.csv'
updated_file = find_updated_csv(path, string) 

ground_data_full = pd.read_csv(updated_file,parse_dates = ['start_time', 'end_time'])
ground_data_full.rename(
    columns = {'decamethylcyclopentasiloxane' : 'D5-siloxane',
               '1_4-dichlorobenzene' : '1,4-dichlorobenzene',
               },
    inplace = True
    )
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
ground_data_full.replace('ND', np.nan, inplace = True)
for col in  ground_data_full.columns[3:]:
    ground_data_full[col] = pd.to_numeric(ground_data_full[col], errors = 'coerce') 

# need to replace all ND w/ 1/2 DL
ground_data = ground_data_full.copy() # columns = cmpd names
ground_data.drop(columns = ['start_time', 'end_time', 'sample_id'], inplace = True)
ground_data = ground_data.transpose() # index = cmpd names now
# mapping compound names to their std_code
ground_data['std_code'] = ground_data.index.map(
    cmpd_ref_data.set_index('Compound')['Standard Code'])
col = ground_data.pop('std_code')
ground_data.insert(0, 'std_code', col) # just putting the column in front
# visually check make sure all compounds have a std code

# need std_codes as indicies
ground_data.reset_index(inplace = True)
ground_data.set_index('std_code', inplace = True)
ground_data.rename(columns = {'index' : 'compounds'}, inplace = True)
# getting replacement DL/2 values
replacement_values = pd.Series(
    DL_ppb.loc[ground_data.index, 'half_DL_ppb'].values,
    index = ground_data.index
)
for column in ground_data.columns:
    ground_data[column] = ground_data[column].fillna(replacement_values)
# okay now flip back and add back in start_times, compound names, etc
ground_data.set_index('compounds', inplace = True) # dropping std code data
ground_data = ground_data.transpose()
copy_cols = ['start_time', 'end_time', 'sample_id']
ground_data[copy_cols] = ground_data_full[copy_cols]
# moving them to the front
ground_data = ground_data[copy_cols + [c for c in ground_data if c not in copy_cols]]

# grouping cmpd data by hour of the day to compare with hotspots
ground_data['hour'] = ground_data['start_time'].round('H')
ground_data['hour'] = ground_data['hour'].dt.hour
hour = ground_data.pop('hour')
ground_data.insert(3, 'hour', hour) # just putting the hour column in front
ground_data.rename(
    columns = {'decamethylcyclopentasiloxane' : 'D5-siloxane',
               '1_4-dichlorobenzene' : '1,4-dichlorobenzene'
               },
    inplace = True
    )
# setting up timeblocks to compare TOD
df = ground_data.copy()
df['timeblock'] = df['hour'].apply(lambda x: 'am' if x  <= 12 and x >= 6
                                   else 
                                   'pm'
                                   )
start_time = df['start_time']
df.drop(columns = ['start_time', 'hour'], inplace = True)
     
am = df[df['timeblock'] == 'am'] # filtering by timeblock
pm = df[df['timeblock'] == 'pm']

block_dfs = [am, pm]
#block_strings = ['am1', 'am2', 'pm1', 'pm2']
blocks = ['FROG (06:00 - 12:00)', 'FROG (12:00 - 18:00)']

block_dfs = [df.median(numeric_only = True) for df in block_dfs]  # getting median values
block_dfs = [pd.DataFrame(df) for df in block_dfs]
for df, value in zip(block_dfs, blocks):
    df.rename(columns = {0 : value}, inplace = True)
concat = pd.concat(block_dfs, axis = 1)
grouped_ground_data = concat.transpose()

# %% tidying concentration data

"""
Quant df consists of rows of samples. Each compound has 3 columns: ppb, abs_error, and relative_error.
"""

path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'hotspot_data_workup' / 'quantification'
string = '_hotspot_tenax_quant.csv'
updated_file = find_updated_csv(path, string)
tenax = pd.read_csv(updated_file,
                    skiprows = [0])
# updating specific cells so naming is consistent
tenax.at[1, 'Sample ID'] = 'FNY_HS07_359432'
tenax.at[2, 'Sample ID'] = 'FNY_HS08_359419'
tenax.at[10, 'Sample ID'] = 'FNY_HS09_359466'
# sorting by HS sample
tenax['key'] =  tenax["Sample ID"].str.extract(r'HS(\d+)').astype(int) # extracting HS # from sample name for sorting
tenax.sort_values(by = 'key', axis = 0, inplace = True)

tenax.drop(columns = ['Unit', 'key'], inplace = True)
# bc the relative error is the same for each compound, we're going to drop it.
tenax.drop(tenax.filter(regex = '_relerr'), axis = 1, inplace = True)
# dropping compounds that were flagged as interesting but didn't appear in samples
for col in tenax.columns: 
    if len(tenax[col].unique()) == 1: 
        tenax.drop(col,inplace = True, axis = 1)

# now, we are going to split the uncert_df from the conc_df
tenax_conc = tenax.copy()
tenax_uncert = tenax.copy()
for df in [tenax_uncert, tenax_conc]:
    df.set_index('Sample ID', inplace  = True)

# dropping columns that contain "_err"
tenax_conc.drop(tenax_conc.filter(regex = '_err'), axis = 1, inplace = True)
# sorting for columns that contain that string value
tenax_uncert = tenax_uncert.loc[:,tenax_uncert.columns.str.contains('_err', case = False)] 
# need uncert + conc column names to match
tenax_uncert.columns = tenax_uncert.columns.str.removesuffix('_err')

# seperating targeted and untargeted compounds
targeted_conc = tenax_conc.copy()
targeted_conc = targeted_conc.loc[:,targeted_conc.columns.str.contains('Std', case = False)]
targeted_uncert = tenax_uncert.copy()
targeted_uncert = targeted_uncert.loc[:,targeted_uncert.columns.str.contains('Std', case = False)]

untargeted_conc = tenax_conc.copy()
untargeted_uncert = tenax_uncert.copy()
for df in [untargeted_conc, untargeted_uncert]:
    df.drop(df.filter(regex = 'Std'), axis = 1, inplace = True)
    
# updating the column names
replace_text_list = [
    'EIC', 'RT Match', 'Millet', 'Std-', ' Std', 'VOC3/4/', 'VOC4/', 'VOC3', 'VOC4', '/', 'Terp', 
    '( 4)', '(4)', '*', 
    '()', '( )'
    ]
df_list = [targeted_conc, targeted_uncert, untargeted_conc, untargeted_uncert]
for df in df_list: 
  #  df.columns = [remove_commas(x) for x in df.columns] # replacing all commas with underscores
    df.columns = [remove_text(x, replace_text_list) for x in df.columns]
    df.columns = df.columns.str.rstrip() # weird spaces after the text removal
    df.columns = df.columns.str.lstrip()
    df.rename(columns = { # just manually  changing the problem children
        'Dibutoxymethane' : 'dibutoxymethane',
        'pentanoic acid_ 2-ethylhexyl ester' : 'pentanoic acid_2-ethylhexyl ester',
        'homosalate 2' : 'homosalate',
        '2-tert-butylcyclohexyl acetate peak 2' : '2-tert-butylcyclohexyl acetate 2',
        '2-tert-butylcyclohexyl acetate peak 1' : '2-tert-butylcyclohexyl acetate 1',
        '2-tert-butylcyclohexyl acetate' : '2-tert-butylcyclohexyl acetate 1',
        '4-chlorobenzotrifluoride  1' : '4-chlorobenzotrifluoride 1',
        'methylnapthalene 2' : 'methylnaphthalene 2',
        'methyl isobutyl ketone .1' : 'methyl isobutyl ketone',
        'decamethylcyclopentasiloxane' : 'D5-siloxane'
        }, inplace = True)
    df.columns = df.columns.str.rstrip() #cleaning up the final names
    df.columns = df.columns.str.lstrip()
# need to switch phenoxyisopropanol into the targeted list
targeted_conc.insert(23, 'phenoxyisopropanol', untargeted_conc['phenoxyisopropanol'])
targeted_uncert.insert(23, 'phenoxyisopropanol', untargeted_uncert['phenoxyisopropanol'])
for df in [untargeted_conc, untargeted_uncert]:
    df.drop(columns = ['nonanal', 'decanal', 'phenoxyisopropanol'], inplace = True)
# getting cmpd lists
targeted_list = targeted_conc.columns 
untargeted_list = untargeted_conc.columns
    
# okay putting them back together
conc_concat = pd.concat([targeted_conc, untargeted_conc], axis = 1)
uncert_concat = pd.concat([targeted_uncert, untargeted_uncert], axis = 1)
# adding in some meta_data
for df in [conc_concat, uncert_concat]:
    df.insert(0, 'sample_location', sample_locations)
    df.reset_index(inplace = True)
    
# %% field blank subtraction

'''
The 3 fbs were averaged together and then subtracted from the main samples. 
'''

indices = [1, 2, 8] # blank index values
blanks = conc_concat.loc[indices] # only getting fbs
blanks.drop(columns = ['Sample ID', 'sample_location'], inplace = True)
# Replacing "ND" w/ 0 for the subtracting 
blanks.replace('ND', 0, inplace = True)
for col in blanks.columns: # need numeric values to take the average
    blanks[col] = pd.to_numeric(blanks[col], errors = 'coerce')

blanks = pd.DataFrame(data = blanks.mean(axis = 0)) # averaging by compound
blanks.rename(columns = {0 : 'fb_avg_ppb'}, inplace = True)

for df in [conc_concat, uncert_concat]:
    df.drop([1, 2, 8], inplace = True) # dropping the blanks
conc_concat.set_index('sample_location', inplace = True) 
conc_concat.drop(columns = ['Sample ID'], inplace = True)
for col in conc_concat.columns: # need numeric values to take the average
    conc_concat[col] = pd.to_numeric(conc_concat[col], errors = 'coerce')
conc_concat = conc_concat.transpose() # need the index (compounds) to match the blank df 
# doing the blank subtraction
conc_concat = conc_concat.sub(blanks['fb_avg_ppb'], axis = 0) 
conc_concat = conc_concat.transpose() # going back to match the uncert. df 
 
# %% exporting concated dfs - skip this cell!

save_path = r'C:\\Users\rossellr\\OneDrive - Colostate\\Desktop\\CSU\\Research\\Research Projects\\Field Campaigns\\Frog 2023\\2025\\hotspot_data_workup\\python\\output\\'
string = today + '_' + 'frog_hotspots_tenax_quant_ppb' + '.csv'  

df = conc_concat.copy()
df = df.astype(object)
df.fillna('ND', inplace = True)

#df.to_csv(save_path + string, index = True)

# %% building and exporting a compound stats table 

df = conc_concat.copy() # no overwriting!
locations = list(df.index)
df.reset_index(inplace = True, drop = True)

stats_table = df.describe()
stats_table = stats_table.transpose()
stats_table.reset_index(inplace = True)
stats_table.rename(columns = {'index' : 'compounds', '50%' : 'median'}, inplace = True)

#  add column about calibration method
stats_table['cal_method'] = stats_table['compounds'].isin(targeted_conc[targeted_list])
stats_table.replace({True : 'direct', False : 'indirect'}, inplace = True)
# moving df columns to the front if needed
stats_table = stats_table[['cal_method'] + [col for col in stats_table.columns if col != 'cal_method']]
# arranging table by alphabetical order 
stats_table.sort_values('compounds', ascending = True, inplace = True)
stats_table.reset_index(inplace = True, drop = True)

# adding in surrogate codes
ref_data = cmpd_ref_data.copy() # this keeps getting overwritten during debuging
ref_data.set_index('Compound', inplace = True)
ref_data.drop(columns = ['Interesting'], inplace = True)

stats_table['standard code'] = stats_table['compounds'].map(ref_data['Standard Code'])

# adding in the other compound information (CAS, formula, etc)
stats_table['CAS'] = stats_table['compounds'].map(ref_data['CAS'])
stats_table['molecular formula'] = stats_table['compounds'].map(ref_data['Molecular Formula'])

# organizing the columns
stats_table = stats_table[['molecular formula'] + [col for col in stats_table.columns if col != 'molecular formula']]
stats_table = stats_table[['CAS'] + [col for col in stats_table.columns if col != 'CAS']]
stats_table = stats_table[['compounds'] + [col for col in stats_table.columns if col != 'compounds']]
stats_table = stats_table[[col for col in stats_table.columns if col != 'cal_method'] + ['cal_method']]

save_path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'hotspot_data_workup' / 'python' / 'output'
full_path = save_path / (today + '_' + 'frog_hotspots_summary_table' + '.csv')

df = stats_table.copy()
df = df.astype(object)
df.fillna('ND', inplace = True)

#df.to_csv(full_path, index = False)

# %% hotspot stats table

df = conc_concat.copy() # no overwriting!
df = df.transpose()

stats_table = df.describe()
stats_table.reset_index(inplace = True)

save_path = drive_folder / 'CSU' / 'Research' / 'Research Projects' / 'Field Campaigns' / 'Frog 2023' / '2025' / 'hotspot_data_workup' / 'python' / 'output'
full_path = save_path / (today + '_' + 'frog_hotspots_location_summary_table' + '.csv')

df = stats_table.copy()
df = df.astype(object)
df.fillna('ND', inplace = True)

#df.to_csv(full_path, index = False)



# %% setting up time info with the hs data (if needed)

# need the start times in the conc_concat df 
hs_start_times = pd.DataFrame(data = hs_logbook['start_time'])
hs_start_times.drop(hs_start_times.index[[1, 2, 8]], inplace = True) # dropping the fb
hs_start_times.reset_index(inplace = True, drop = True)
hs_start_times['start_time'] = pd.to_datetime(hs_start_times['start_time'])

conc_concat_time = conc_concat.copy()
conc_concat_time.reset_index(inplace = True)
conc_concat_time.insert(1, 'start_time', hs_start_times['start_time'])
conc_concat_time['hour'] = conc_concat_time['start_time'].round('H')
conc_concat_time['hour'] = conc_concat_time['hour'].dt.hour
hour = conc_concat_time.pop('hour')
conc_concat_time.insert(2, 'hour', hour) # just putting the hour column in front

# %% colors

cmpd_colors_dict = { # setting color of cmpd based on source
    'toluene' : '#80798b', 
    'ethylbenzene' : '#727a91', 
    'decamethylcyclopentasiloxane' : '#ffcc75', 
    'D5-siloxane' : '#ffcc75',
    'benzyl acetate' : '#AA336A', 
    'allyl heptanoate' : '#e493a1', 
    'naphthalene' : '#5e7b93', 
    '2-methyl-undecanal' : '#e4cbd1', 
    'diphenyl ether' : '#ff859c', 
    'o-xylene' : '#708090', 
    'a-pinene' : '#559b39', 
    'benzaldehyde' : '#dc8e43', 
    '3-ethyl toluene' : '#899499', 
    'limonene' : '#41772c', 
    'benzyl alcohol' : '#F5477E',
    'camphor' : '#c44f69', 
    'methyl salicylate' : '#d577af', 
    'benzothiazole' : '#777793', 
    '4-tert-butylcyclohexyl acetate 1' : '#ffd2da',
    '4-tert-butylcyclohexyl acetate 2' : '#ffe3ea', 
    'hexadecane' : '#715412',
    'dodecane' : '#795C34',
    'benzene' : '#766856',
    'hexamethylcyclotrisiloxane' : '#DAC17C',
    'tetrachloroethylene' : '#b6a999', 
    '4-chlorobenzotrifluoride' : '#b19b9b', 
    'm-xylene' : '#9ba6b1',
    'propylbenzene' : '#702b18', 
    'phenol' : '#7b4a43', 
    'acetophenone' : '#ffbdd3', 
    'nonanal' : '#6892ec',  
    'nopinone' : '#665d1e' ,
    'sabina ketone' : '#cc8899',
    'decanal' : '#219ed6',
    'phenoxyacetone' : '#d8b6e6', 
    'phenoxyisopropanol' : '#ec5fbe',
    'bornyl acetate' : '#ba7dd2', 
    '2-tert-butylcyclohexyl acetate 1' : '#a63375',  
    'methylnaphthalene 1' :  '#54424a', 
    '6-tert-butyl-o-cresol' : '#ffb8f8', 
    'methylnaphthalene 2' : '#86727b', 
    'dodecamethylcyclohexasiloxane' : '#F9E076',
    'tetradecane' : '#532915', 
    'tricyclodecenyl acetate' : '#F33A6A', 
    '2-ethyl-1-hexanol' : '#D3D3D3',
    'ethylhexyl benzoate' : '#C9BB8E',
    'heptadecane' : '#412e33',
    'txib' : '#4a3e20',
    'other' : '#87ceeb',
    'total_oh' : 'darkmagenta',
    'summed_ofp' : 'lightpink',
    'Total OH Reactivity' : 'darkmagenta',
    'homosalate' : '#BE6E46',
    'butyl acetate' : '#d17f66',
    'octadecane' : '#776f2c',
    '1_4-dichlorobenzene' : '#E6BE8A',
    '3-carene' : '#98FB98',
    'B-pinene' : '#50C878',
    'B-myrcene' : '#2E8B57',
    'camphene' : '#00563B',
    'a-terpineol' : '#588157',
    'B-ocimene' : '#3A5A40',
    'sabinene' : '#04471C',
    'dimethylsilanediol' : '#FFE135',
    'm-ethylstyrene' : '#7D7D7D',
    '1,2,4-trifluorobenzene' : '#7C6E7F',
    '1,4-dichlorobenzene' : '#C0C0C0',
    'decane' : '#E2C28E',
    'octamethylcyclotetrasiloxane' : '#FFFACD',
    'carbitol' : '#D9C2EA',
    'propylene glycol' : '#F1C3DD',
    'geranyl acetone' : '#FADDE1',
    'a-terpinyl acetate' : '#F4ACB7',
    'methyl laurate' : '#FF97B7',
    '4-chlorobenzotrifluoride 1' : '#b19b9b',
    'propyltoluene' : '#848482',
    '2-ethylhexyl ester' : '#4A3728',
    'eicosane' : '#EFDECD',
    'component of texanol' : '#E3DAC9',
    'o-tert-butylphenol' : '#ffebfd',
    'methyl isobutyl ketone' : '#EEDC82',
    'pentanoic acid, 2-ethylhexyl ester' : '#FFB7C5',
    'pentanedioic acid, dimethyl ester' : '#A94064',
    'trimethylsilanol' : '#98817B'
    }

# Check for duplicate collors
value_to_keys = defaultdict(list)
for key, value in cmpd_colors_dict.items():
    value_to_keys[value].append(key)

duplicates = {value: keys for value, keys in value_to_keys.items() if len(keys) > 1}

if duplicates:
    print("Duplicate colors found:\n")
    for value, keys in duplicates.items():
        print(f"{value}: {keys}")
else:
    print("No duplicate colors found.")
    
missing_cols = set(conc_concat.columns) - set(cmpd_colors_dict.keys())
print(missing_cols)

# %% sweater plot by total mixing ratio

df = conc_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

# avoiding the extreme ends of the colorbar to get rid of light colors
variable_count = len(df.columns)
colormap = plt.get_cmap('cubehelix')
colors = [colormap(0.4 + (i / (variable_count - 1)) * 0.80) for i in range(variable_count)]

#colors = distinctipy.get_colors(variable_count)

df = df.transpose()

traditional = df[['train', 'asphalt', 'LIEoverpass']]
trad_labels = ['train station', 'asphalt', 'highway overpass']
gas_station = df[['gasstation']]
gas_labels = ['gas station']
gas_station = gas_station.transpose()
traditional = traditional.transpose()
non_traditional = df[['botanicalgarden', 'cooking', 'regaldump', 'WWTP']]
non_trad_labels = ['botanical garden', 'cooking', 'landfill', 'WWTP']
non_traditional = non_traditional.transpose()

gridspec = {'wspace' : 0.1, 
            'hspace' : 0.25,
            'width_ratios' : [2, 0.5]}

fig = plt.figure(figsize = (24, 14), 
                 dpi = 100)
gs = fig.add_gridspec(2, 2, **gridspec)

# top row (2 subplots)
ax1 = fig.add_subplot(gs[0, 0]) # zero-based indexing
ax2 = fig.add_subplot(gs[0, 1])
# bottom row (one subplot spanning both columns)
ax3 = fig.add_subplot(gs[1, :])


traditional.plot(ax = ax1, 
               stacked = True,
                 kind = 'bar', 
                 subplots = False, 
                 sharex = False, 
                 use_index = True, 
                 width = 0.95,
             #    position = 1,
                 fontsize = 20,
                 edgecolor = 'black',
                 linewidth = 0.75,
                 rot = 360,
                 color = colors
                 )
ax1.set_xticks(
    ticks = range(len(traditional.index)),
    labels = trad_labels
    )
gas_station.plot(ax = ax2,
                stacked = True,
                kind = 'bar',
                subplots = False,
                sharex = False,
                use_index = True,
                width = 0.95,
                edgecolor = 'black',
                linewidth = 0.75,
                rot = 360,
                color = colors,
                fontsize = 20
                )
ax2.set_xticks(
    ticks = range(len(gas_station.index)),
    labels = gas_labels
    )
non_traditional.plot(ax = ax3, 
               stacked = True,
                 kind = 'bar', 
                 subplots = False, 
                 sharex = False, 
                 use_index = True, 
                 width = 0.95,
             #    position = 1,
                 fontsize = 20,
                 edgecolor = 'black',
                 linewidth = 0.75,
                 rot = 360,
                 color = colors
                 )
ax3.set_xticks(
    ticks = range(len(non_traditional.index)),
    labels = non_trad_labels
    )

# bolding only the top 10 compounds
for df, ax in zip([traditional, gas_station, non_traditional], [ax1, ax2, ax3]):
    n_rows = len(df)
    n_cols = len(df.columns)

    for bar_idx, (index, row) in enumerate(df.iterrows()):
        top_cols = pd.to_numeric(row, errors = 'coerce').nlargest(5).index.tolist()
        for col_idx, col in enumerate(df.columns):
            # Find the correct bar (patch)
            bar = ax.patches[col_idx * n_rows + bar_idx]
            if col in targeted_list:
                color = cmpd_colors_dict.get(col, 'gray')
                alpha = 1
            else:
                color = cmpd_colors_dict.get(col, 'gray')
                alpha = 0.1
            bar.set_color(color)
            bar.set_alpha(alpha)
            bar.set_edgecolor('black')

for ax in [ax1, ax2, ax3]:
    ax.get_legend().remove()
    ax.set_xlabel("")
    
ax1.text(
    x = 0,
    y = 1.03,
    s = 'A. Conventional Pollution Sources',
    fontsize = 20,
    transform = ax1.transAxes
    )
ax3.text(
    x = 0,
    y = 1.03,
    s = 'B. Non-conventional Pollution Sources',
    fontsize = 20,
    transform = ax3.transAxes
    )

ax1.text(
    x = -0.07,
    y = -0.25,
    s = 'Mixing Ratio ($ppb_v$)',
    transform = ax1.transAxes,
    fontsize = 24,
    rotation = 90
    )

plt.show()
plt.close()

# %% sweater plot by % cmpd distribution - targeted = bold

df = conc_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

df_pct = df.div(df.sum(axis = 1), axis = 0) * 100
df = df_pct.copy()

fig, ax = plt.subplots(figsize = (24, 14), 
                 dpi = 100)
df.plot(ax = ax, 
               stacked = True,
                 kind = 'bar', 
                 subplots = False, 
                 sharex = False, 
                 use_index = True, 
                 width = 0.95,
             #    position = 1,
                 fontsize = 20,
                 edgecolor = 'black',
                 linewidth = 0.75,
                 rot = 360,
                 color = 'white'
                 )

top_list = []
n_rows = len(df)
n_cols = len(df.columns)

for bar_idx, (index, row) in enumerate(df.iterrows()):
    # top_cols = pd.to_numeric(row, errors = 'coerce').nlargest(5).index.tolist()
    # top_list.append(top_cols) # getting top cmpds from each HS

    for col_idx, col in enumerate(df.columns):
        # Find the correct bar (patch)
        bar = ax.patches[col_idx * n_rows + bar_idx]
        if col in targeted_list:
            color = cmpd_colors_dict.get(col, 'white')
            alpha = 1
        else:
            color = cmpd_colors_dict.get(col, 'black')
            alpha = 0.15
        bar.set_color(color)
        bar.set_alpha(alpha)
        bar.set_edgecolor('black')
    
    cum_height = 0
   
    for col_idx, col in enumerate(df.columns):
        if col in targeted_list:
            filtered_row = row[targeted_list]

            top_cols = pd.to_numeric(filtered_row, errors='coerce') \
                            .nlargest(3) \
                            .index.tolist()
            top_list.append(top_cols)
            
            bar = ax.patches[col_idx * n_rows + bar_idx]
    
            height = bar.get_height()
            if height <= 0 or pd.isna(height):
                continue
            if col not in top_cols:
                continue
    
            x = bar_idx
            y = bar.get_y() + height / 2
    
            wrapped_label = '\n'.join(textwrap.wrap(col, 
                                                    width = 28))
            ax.text(
                x,
                y,
                f'{wrapped_label}: {height:.1f}%',
                ha='center',
                va='center',
                fontsize=8,
                zorder=1000,
                clip_on=False
            )
            
# combining top cmpds into one list
top_cmpds = []
for l in top_list:
    top_cmpds.extend(l)
# removing duplicates
top_cmpds = list(set(top_cmpds))

ax.set_ylim(0, 100)
ax.get_legend().remove()
ax.set_xlabel("")

ax.set_xticks(
    ticks = range(len(df)),
    labels = df_pct.index,
    rotation = 30,
    fontsize = 20
    )
ax.set_ylabel('Compound Distribution (%)',
              fontsize = 20)

# %% bar plot for totals

df = conc_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

gridspec = {'wspace' : 0.1, 
            'hspace' : 0.25,
            'height_ratios' : [0.5, 2]}
fig, (ax2, ax1) = plt.subplots(figsize = (24, 3), 
                       ncols = 1,
                       nrows = 2,
                       dpi = 100,
                       gridspec_kw = gridspec)
# bottom plot
df.sum(axis = 1).plot(
    ax = ax1, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax1.set_xlabel('')
ax1.xaxis.set_major_locator(ticker.NullLocator())
ax1.set_yticks(
    ticks = np.linspace(0, 20, 3),
    labels = np.linspace(0, 20, 3),
    fontsize = 15
    )

# top 
ax2.xaxis.set_visible(False)
ax2.spines.bottom.set_visible(False)
ax2.set_ylim(230, 250)
ax1.set_ylim(0, 20)
ax1.spines.top.set_visible(False)
    
# setting those horizonantal lines
# source code for the split axis: https://matplotlib.org/stable/gallery/subplots_axes_and_figures/broken_axis.html
d = 0.5  # proportion of vertical to horizontal extent of the slanted line
kwargs = {'marker' : [(-1, -d), (1, d)], 'markersize' : 12,
              'linestyle' : "none", 'color' : 'k', 'mec' : 'k', 'mew' : 1, 'clip_on' : False}
ax1.plot([0, 1], [0, 0], transform = ax1.transAxes, **kwargs)
ax2.plot([0, 1], [1, 1], transform = ax2.transAxes, **kwargs)


df.sum(axis = 1).plot(
    ax = ax2, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax2.set_yticks(
    ticks = np.linspace(230, 250, 1),
    labels = np.linspace(250, 250, 1),
    fontsize = 15
    )


plt.show()

# %% cmpd dist (%) w/ cityscape totals, only hs samples

df = conc_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

df_pct = df.div(df.sum(axis = 1), axis = 0) * 100

gridspec = {'wspace' : 0.1, 
            'hspace' : 0.1,
            'height_ratios' : [0.5, 2, 15]}
fig, (ax2, ax1, ax) = plt.subplots(figsize = (30, 14), 
                                   ncols = 1,
                                   nrows = 3,
                                   dpi = 100,
                                   gridspec_kw = gridspec
                                   )
# bottom plot, % distribution
df_pct.plot(ax = ax, 
               stacked = True,
                 kind = 'bar', 
                 subplots = False, 
                 sharex = False, 
                 use_index = True, 
                 width = 0.95,
             #    position = 1,
                 fontsize = 20,
                 edgecolor = 'black',
                 linewidth = 0.75,
                 rot = 360,
                 color = colors
                 )
top_list = []
n_rows = len(df_pct)
n_cols = len(df_pct.columns)
for bar_idx, (index, row) in enumerate(df_pct.iterrows()):
# only coloring the targeted compounds 
    for col_idx, col in enumerate(df_pct.columns):
        # Find the correct bar (patch)
        bar = ax.patches[col_idx * n_rows + bar_idx]
        if col in targeted_list:
            color = cmpd_colors_dict.get(col, 'white')
            alpha = 1
        else:
            color = cmpd_colors_dict.get(col, 'black')
            alpha = 0.15
        bar.set_color(color)
        bar.set_alpha(alpha)
        bar.set_edgecolor('white')
# only labeling the top 3 targeted compounds
    cum_height = 0
    for col_idx, col in enumerate(df_pct.columns):
        if col in targeted_list:
            filtered_row = row[targeted_list]
            top_cols = pd.to_numeric(filtered_row, errors='coerce') \
                            .nlargest(3) \
                            .index.tolist()
            top_list.append(top_cols)
            bar = ax.patches[col_idx * n_rows + bar_idx]
            height = bar.get_height()
            if height <= 0 or pd.isna(height):
                continue
            if col not in top_cols:
                continue
            x = bar_idx
            y = bar.get_y() + height / 2
            wrapped_label = '\n'.join(textwrap.wrap(col, 
                                                    width = 20))
            ax.text(
                x,
                y,
                f'{wrapped_label}: {height:.1f}%',
                ha='center',
                va='center',
                fontsize=12,
                zorder=1000,
                clip_on=False
            )
ax.set_ylim(0, 100)
ax.get_legend().remove()
ax.set_xlabel("")
labels = ['botancial garden', 'cooking', 'landfill', 'WWTP', 'train station', 
          'gas station', 'highway overpass', 'asphalt']
ax.set_xticks(
    ticks = range(len(df_pct)),
    labels = labels,
 #   rotation = 30,
    fontsize = 20
    )
ax.set_yticks(
    ticks = np.linspace(0, 100, 6),
    labels = np.linspace(0, 100, 6),
    fontsize = 16
    )
ax.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
ax.set_ylabel('Compund Distribution (%)',
              fontsize = 20)

# top, main totals plot
df.sum(axis = 1).plot(
    ax = ax1, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax1.set_xlabel('')
ax1.xaxis.set_major_locator(ticker.NullLocator())
ax1.set_ylim(0, 20)
ax1.set_yticks(
    ticks = np.linspace(0, 20, 3),
    labels = np.linspace(0, 20, 3),
    fontsize = 16
    )
ax1.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
ax1.set_ylabel(
    '∑ppb',
    fontsize = 20,
    labelpad = 20
    )

# top, split axis plot
ax2.xaxis.set_visible(False)
ax2.spines.bottom.set_visible(False)
ax1.spines.top.set_visible(False)
ax2.tick_params(labelbottom = False, labeltop = True)  # don't put tick labels at the top
    
# setting those horizonantal lines
# source code for the split axis: https://matplotlib.org/stable/gallery/subplots_axes_and_figures/broken_axis.html
d = 0.5  # proportion of vertical to horizontal extent of the slanted line
kwargs = {'marker' : [(-1, -d), (1, d)], 'markersize' : 12,
              'linestyle' : "none", 'color' : 'k', 'mec' : 'k', 'mew' : 1, 'clip_on' : False}
ax2.plot([0, 1], [0, 0], transform = ax2.transAxes, **kwargs)
ax1.plot([0, 1], [1, 1], transform = ax1.transAxes, **kwargs)

df.sum(axis = 1).plot(
    ax = ax2, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax2.set_ylim(230, 250)
ax2.set_yticks(
    ticks = np.linspace(230, 250, 2),
    labels = np.linspace(230, 250, 2),
    fontsize = 16
    )
ax2.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))

plt.show()
plt.close()

# %% cmpd dist (%) w/ cityscape totals against ground_data (am and pm)

# i KEEP OVERWRITING MYSELF
grouped_ground_data = grouped_ground_data.copy()
conc_concat = conc_concat.copy()
# need to combine dataframes along the index
grouped_ground_data.index.name = 'sample_location'
# concat: https://stackoverflow.com/questions/28097222/pandas-merge-two-dataframes-with-different-columns
for df in [conc_concat, grouped_ground_data]:
    df.reset_index(inplace = True)
    df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex = False)
full_concat = pd.concat([conc_concat, grouped_ground_data], ignore_index = True)
for df in [conc_concat, grouped_ground_data]: # re-setting so I don't forget
    df.set_index('sample_location', inplace = True)
    
df = full_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

df_pct = df.div(df.sum(axis = 1), axis = 0) * 100

gridspec = {'wspace' : 0.1, 
            'hspace' : 0.1,
            'height_ratios' : [0.5, 2, 15]}
fig, (ax2, ax1, ax) = plt.subplots(figsize = (30, 14), 
                                   ncols = 1,
                                   nrows = 3,
                                   dpi = 100,
                                   gridspec_kw = gridspec
                                   )
# bottom plot, % distribution
df_pct.plot(ax = ax, 
               stacked = True,
                 kind = 'bar', 
                 subplots = False, 
                 sharex = False, 
                 use_index = True, 
                 width = 0.95,
             #    position = 1,
                 fontsize = 20,
                 edgecolor = 'black',
                 linewidth = 0.75,
                 rot = 360,
                 color = colors
                 )
top_list = []
n_rows = len(df_pct)
n_cols = len(df_pct.columns)
for bar_idx, (index, row) in enumerate(df_pct.iterrows()):
# only coloring the targeted compounds 
    for col_idx, col in enumerate(df_pct.columns):
        # Find the correct bar (patch)
        bar = ax.patches[col_idx * n_rows + bar_idx]
        if col in targeted_list:
            color = cmpd_colors_dict.get(col, 'white')
            alpha = 1
        else:
            color = cmpd_colors_dict.get(col, 'black')
            alpha = 0.15
        bar.set_color(color)
        bar.set_alpha(alpha)
        bar.set_edgecolor('white')
# only labeling the top 3 targeted compounds
    cum_height = 0
    for col_idx, col in enumerate(df_pct.columns):
        if col in targeted_list:
            filtered_row = row[targeted_list]
            top_cols = pd.to_numeric(filtered_row, errors='coerce') \
                            .nlargest(3) \
                            .index.tolist()
            top_list.append(top_cols)
            bar = ax.patches[col_idx * n_rows + bar_idx]
            height = bar.get_height()
            if height <= 0 or pd.isna(height):
                continue
            if col not in top_cols:
                continue
            x = bar_idx
            y = bar.get_y() + height / 2
            wrapped_label = '\n'.join(textwrap.wrap(col, 
                                                    width = 17))
            ax.text(
                x,
                y,
                f'{wrapped_label}: {height:.1f}%',
                ha='center',
                va='center',
                fontsize=12,
                zorder=1000,
                clip_on=False
            )
ax.set_ylim(0, 100)
ax.get_legend().remove()
ax.set_xlabel("")
labels = ['botancial garden', 'cooking', 'landfill', 'WWTP', 'train station', 
          'gas station', 'highway overpass', 'asphalt', 'FROG (am)', 'FROG (pm)']
ax.set_xticks(
    ticks = range(len(df_pct)),
    labels = labels,
 #   rotation = 30,
    fontsize = 20
    )
ax.set_yticks(
    ticks = np.linspace(0, 100, 6),
    labels = np.linspace(0, 100, 6),
    fontsize = 16
    )
ax.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
ax.set_ylabel('Compund Distribution (%)',
              fontsize = 20)
# seperating the HS from the ground data
ax.axvline(x = 7.5,
           ymin = 0,
           ymax = 100,
           color = 'black',
           linewidth = 4
           )

# top, main totals plot
df.sum(axis = 1).plot(
    ax = ax1, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax1.set_xlabel('')
ax1.xaxis.set_major_locator(ticker.NullLocator())
ax1.set_ylim(0, 10)
ax1.set_yticks(
    ticks = np.linspace(0, 10, 3),
    labels = np.linspace(0, 10, 3),
    fontsize = 16
    )
ax1.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
ax1.set_ylabel(
    '∑ppb',
    fontsize = 20,
    labelpad = 20
    )
# seperating the HS from the ground data
ax1.axvline(x = 7.5,
           ymin = 0,
           ymax = 10,
           color = 'black',
           linewidth = 4
           )

# top, split axis plot
ax2.xaxis.set_visible(False)
ax2.spines.bottom.set_visible(False)
ax1.spines.top.set_visible(False)
ax2.tick_params(labelbottom = False, labeltop = True)  # don't put tick labels at the top
    
# setting those horizonantal lines
# source code for the split axis: https://matplotlib.org/stable/gallery/subplots_axes_and_figures/broken_axis.html
d = 0.5  # proportion of vertical to horizontal extent of the slanted line
kwargs = {'marker' : [(-1, -d), (1, d)], 'markersize' : 12,
              'linestyle' : "none", 'color' : 'k', 'mec' : 'k', 'mew' : 1, 'clip_on' : False}
ax2.plot([0, 1], [0, 0], transform = ax2.transAxes, **kwargs)
ax1.plot([0, 1], [1, 1], transform = ax1.transAxes, **kwargs)

df.sum(axis = 1).plot(
    ax = ax2, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax2.set_ylim(230, 250)
ax2.set_yticks(
    ticks = np.linspace(230, 250, 2),
    labels = np.linspace(230, 250, 2),
    fontsize = 16
    )
ax2.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
# seperating the HS from the ground data
ax2.axvline(x = 7.5,
           ymin = 0,
           ymax = 250,
           color = 'black',
           linewidth = 4
           )

plt.show()
plt.close()

# %% cmpd dist (%) w/ cityscape totals against median ground_data 

# i KEEP OVERWRITING MYSELF
ground_data1 = ground_data.copy()
conc_concat = conc_concat.copy()

ground_data1.drop(columns = ['start_time', 'end_time', 'sample_id', 'hour'], inplace = True)
# average per compound
ground_data1 = pd.DataFrame(data = ground_data1.median(axis = 0))
ground_data1.rename(columns = {0 : 'ground_site_avg'}, inplace = True)
ground_data1 = ground_data1.transpose()
ground_data1.index.name = 'sample_location'

# concat: https://stackoverflow.com/questions/28097222/pandas-merge-two-dataframes-with-different-columns
for df in [conc_concat, ground_data1]:
    df.reset_index(inplace = True)
    df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex = False)
full_concat = pd.concat([conc_concat, ground_data1], ignore_index = True)
for df in [conc_concat, ground_data1]: # re-setting so I don't forget
    df.set_index('sample_location', inplace = True)
    
df = full_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

df_pct = df.div(df.sum(axis = 1), axis = 0) * 100

gridspec = {'wspace' : 0.1, 
            'hspace' : 0.1,
            'height_ratios' : [0.5, 2, 15]}
fig, (ax2, ax1, ax) = plt.subplots(figsize = (30, 14), 
                                   ncols = 1,
                                   nrows = 3,
                                   dpi = 100,
                                   gridspec_kw = gridspec
                                   )
# bottom plot, % distribution
df_pct.plot(ax = ax, 
               stacked = True,
                 kind = 'bar', 
                 subplots = False, 
                 sharex = False, 
                 use_index = True, 
                 width = 0.95,
             #    position = 1,
                 fontsize = 20,
                 edgecolor = 'black',
                 linewidth = 0.75,
                 rot = 360,
                 color = colors
                 )
top_list = []
n_rows = len(df_pct)
n_cols = len(df_pct.columns)
for bar_idx, (index, row) in enumerate(df_pct.iterrows()):
# only coloring the targeted compounds 
    for col_idx, col in enumerate(df_pct.columns):
        # Find the correct bar (patch)
        bar = ax.patches[col_idx * n_rows + bar_idx]
        if col in targeted_list:
            color = cmpd_colors_dict.get(col, 'white')
            alpha = 1
        else:
            color = cmpd_colors_dict.get(col, 'black')
            alpha = 0.15
        bar.set_color(color)
        bar.set_alpha(alpha)
        bar.set_edgecolor('white')
# only labeling the top 3 targeted compounds
    cum_height = 0
    for col_idx, col in enumerate(df_pct.columns):
        if col in targeted_list:
            filtered_row = row[targeted_list]
            top_cols = pd.to_numeric(filtered_row, errors='coerce') \
                            .nlargest(3) \
                            .index.tolist()
            top_list.append(top_cols)
            bar = ax.patches[col_idx * n_rows + bar_idx]
            height = bar.get_height()
            if height <= 0 or pd.isna(height):
                continue
            if col not in top_cols:
                continue
            x = bar_idx
            y = bar.get_y() + height / 2
            wrapped_label = '\n'.join(textwrap.wrap(col, 
                                                    width = 17))
            ax.text(
                x,
                y,
                f'{wrapped_label}: {height:.1f}%',
                ha='center',
                va='center',
                fontsize=12,
                zorder=1000,
                clip_on=False
            )
ax.set_ylim(0, 100)
ax.get_legend().remove()
ax.set_xlabel("")
labels = ['botancial garden', 'cooking', 'landfill', 'WWTP', 'train station', 
          'gas station', 'highway overpass', 'asphalt', 'FROG (Median)']
ax.set_xticks(
    ticks = range(len(df_pct)),
    labels = labels,
 #   rotation = 30,
    fontsize = 20
    )
ax.set_yticks(
    ticks = np.linspace(0, 100, 6),
    labels = np.linspace(0, 100, 6),
    fontsize = 16
    )
ax.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
ax.set_ylabel('Compund Distribution (%)',
              fontsize = 20)
# seperating the HS from the ground data
ax.axvline(x = 7.5,
           ymin = 0,
           ymax = 100,
           color = 'black',
           linewidth = 4
           )

# top, main totals plot
df.sum(axis = 1).plot(
    ax = ax1, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax1.set_xlabel('')
ax1.xaxis.set_major_locator(ticker.NullLocator())
ax1.set_ylim(0, 10)
ax1.set_yticks(
    ticks = np.linspace(0, 10, 3),
    labels = np.linspace(0, 10, 3),
    fontsize = 16
    )
ax1.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
ax1.set_ylabel(
    '∑ppb',
    fontsize = 20,
    labelpad = 20
    )
# seperating the HS from the ground data
ax1.axvline(x = 7.5,
           ymin = 0,
           ymax = 10,
           color = 'black',
           linewidth = 4
           )

# top, split axis plot
ax2.xaxis.set_visible(False)
ax2.spines.bottom.set_visible(False)
ax1.spines.top.set_visible(False)
ax2.tick_params(labelbottom = False, labeltop = True)  # don't put tick labels at the top
    
# setting those horizonantal lines
# source code for the split axis: https://matplotlib.org/stable/gallery/subplots_axes_and_figures/broken_axis.html
d = 0.5  # proportion of vertical to horizontal extent of the slanted line
kwargs = {'marker' : [(-1, -d), (1, d)], 'markersize' : 12,
              'linestyle' : "none", 'color' : 'k', 'mec' : 'k', 'mew' : 1, 'clip_on' : False}
ax2.plot([0, 1], [0, 0], transform = ax2.transAxes, **kwargs)
ax1.plot([0, 1], [1, 1], transform = ax1.transAxes, **kwargs)

df.sum(axis = 1).plot(
    ax = ax2, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'white'
    )
ax2.set_ylim(230, 250)
ax2.set_yticks(
    ticks = np.linspace(230, 250, 2),
    labels = np.linspace(230, 250, 2),
    fontsize = 16
    )
ax2.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
# seperating the HS from the ground data
ax2.axvline(x = 7.5,
           ymin = 0,
           ymax = 250,
           color = 'black',
           linewidth = 4
           )

plt.show()
plt.close()

# %% spliting the % cmpd dist by conventional and nonconventional

ground_data1 = ground_data.copy()
conc_concat = conc_concat.copy()

ground_data1.drop(columns = ['start_time', 'end_time', 'sample_id', 'hour'], inplace = True)
# average per compound
ground_data1 = pd.DataFrame(data = ground_data1.median(axis = 0))
ground_data1.rename(columns = {0 : 'ground_site_avg'}, inplace = True)
ground_data1 = ground_data1.transpose()
ground_data1.index.name = 'sample_location'

# concat: https://stackoverflow.com/questions/28097222/pandas-merge-two-dataframes-with-different-columns
for df in [conc_concat, ground_data1]:
    df.reset_index(inplace = True)
    df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex = False)
full_concat = pd.concat([conc_concat, ground_data1], ignore_index = True)
for df in [conc_concat, ground_data1]: # re-setting so I don't forget
    df.set_index('sample_location', inplace = True)
    
df = full_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

df_pct = df.div(df.sum(axis = 1), axis = 0) * 100
df_pct.drop(columns = ['sample_location'], inplace = True) # full of NaNs
labels = ['botanical garden', 'cooking', 'landfill', 'WWTP', 'train station', 
          'gas station', 'highway overpass', 'asphalt', 'FROG (Median)']
df_pct.insert(0, 'sample_location', labels)
df_pct.set_index('sample_location', inplace = True)

df_pct = df_pct.transpose()

traditional = df_pct[['train station', 'asphalt', 'highway overpass', 'gas station', 'FROG (Median)']].copy()
traditional = traditional.transpose()
non_traditional = df_pct[['botanical garden', 'cooking', 'landfill', 'WWTP', 'FROG (Median)']].copy()
non_traditional = non_traditional.transpose()

gridspec = {'wspace' : 0.1, 
            'hspace' : 0.1,
            'height_ratios': [0.25, 0.75, 8, 0.3, 1, 8]
            }
fig, (ax1, ax2, ax3, ax6, ax4, ax5) = plt.subplots(figsize = (18, 24), 
                                   ncols = 1,
                                   nrows = 6,
                                   dpi = 100,
                                   gridspec_kw = gridspec
                                   )
spacer = ax6
spacer.axis('off')

# ax3 = traditional pollution sources, % distribution
# ax6 = non-trad pollution sources, % distribution
for ax, df in zip([ax3, ax5], [traditional, non_traditional]):
    df.plot(ax = ax, 
                   stacked = True,
                     kind = 'bar', 
                     subplots = False, 
                     sharex = False, 
                     use_index = True, 
                     width = 0.95,
                 #    position = 1,
                     fontsize = 20,
                     edgecolor = 'black',
                     linewidth = 0.75,
                     rot = 360,
                     )
    top_list = []
    n_rows = len(df)
    n_cols = len(df.columns)
    for bar_idx, (index, row) in enumerate(df.iterrows()):
    # only coloring the targeted compounds 
        for col_idx, col in enumerate(df.columns):
            # Find the correct bar (patch)
            bar = ax.patches[col_idx * n_rows + bar_idx]
            if col in targeted_list:
                color = cmpd_colors_dict.get(col, 'white')
                alpha = 1
            else:
                color = cmpd_colors_dict.get(col, 'beige')
                alpha = 0.25
            bar.set_color(color)
            bar.set_alpha(alpha)
            bar.set_edgecolor('white')
    # only labeling the top 3 targeted compounds
        cum_height = 0
        for col_idx, col in enumerate(df.columns):
            if col in targeted_list:
                filtered_row = row[targeted_list]
                top_cols = pd.to_numeric(filtered_row, errors='coerce') \
                                .nlargest(3) \
                                .index.tolist()
                top_list.append(top_cols)
                bar = ax.patches[col_idx * n_rows + bar_idx]
                height = bar.get_height()
                if height <= 0 or pd.isna(height):
                    continue
                if col not in top_cols:
                    continue
                x = bar_idx
                y = bar.get_y() + height / 2
                wrapped_label = '\n'.join(textwrap.wrap(col, 
                                                        width = 22))
                if height <= 1.6: # turning off the really small labels
                    label = ''
                else:
                    label = f'{wrapped_label}: {height:.0f}%'                                
                ax.text(
                    x,
                    y,
                    label,
                    ha='center',
                    va='center',
                    fontsize=12,
                    zorder=1000,
                    clip_on=False
                )
    ax.set_ylim(0, 100)
    ax.get_legend().remove()
    ax.set_xlabel("")
    ax.set_xticks(
        ticks = range(len(df)),
        labels = df.index,
     #   rotation = 30,
        fontsize = 20
        )
    ax.set_yticks(
        ticks = np.linspace(0, 100, 6),
        labels = np.linspace(0, 100, 6),
        fontsize = 16
        )
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
    ax.set_ylabel('Compound Distribution (%)',
                  fontsize = 20)

# now we handle the totals
df_sum = full_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df_sum.replace('ND', np.nan, inplace = True)
df_sum.drop(columns = ['sample_location'], inplace = True)
for col in df_sum.columns:
    df_sum[col] = pd.to_numeric(df_sum[col], errors = 'coerce')
    
labels = ['botanical garden', 'cooking', 'landfill', 'WWTP', 'train station', 
          'gas station', 'highway overpass', 'asphalt', 'FROG (Median)']
df_sum.insert(0, 'sample_location', labels)
df_sum.set_index('sample_location', inplace = True)
df_sum = df_sum.transpose()

traditional = df_sum[['train station', 'asphalt', 'highway overpass', 'gas station', 'FROG (Median)']].copy()
traditional = traditional.transpose()
non_traditional = df_sum[['botanical garden', 'cooking', 'landfill', 'WWTP', 'FROG (Median)']].copy()
non_traditional = non_traditional.transpose()

# top, main totals plot 
for ax, df in zip([ax2, ax4], [traditional, non_traditional]):
    df.sum(axis = 1).plot(
        ax = ax, 
      stacked = True,
        kind = 'bar', 
        subplots = False, 
        sharex = False, 
        use_index = True, 
        width = 0.95,
    #    position = 1,
        fontsize = 20,
        edgecolor = 'black',
        linewidth = 1,
        rot = 360,
        color = 'black'
        )
    ax.set_xlabel('')
    ax.xaxis.set_major_locator(ticker.NullLocator())
    ax.set_ylim(0, 10)
    ax.set_yticks(
        ticks = np.linspace(0, 10, 3),
        labels = np.linspace(0, 10, 3),
        fontsize = 16
        )
    ax.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
    ax.set_ylabel(
        '∑ppb',
        fontsize = 20,
        labelpad = 20
        )


# # setting those horizonantal lines
# source code for the split axis: https://matplotlib.org/stable/gallery/subplots_axes_and_figures/broken_axis.html
d = 0.5  # proportion of vertical to horizontal extent of the slanted line
kwargs = {'marker' : [(-1, -d), (1, d)], 'markersize' : 12,
              'linestyle' : "none", 'color' : 'k', 'mec' : 'k', 'mew' : 1, 'clip_on' : False}
# # top, split axis plot
for ax in [ax1]:
    ax.xaxis.set_visible(False)
    ax.spines.bottom.set_visible(False)
    ax.tick_params(labelbottom = False, labeltop = True)  # don't put tick labels at the top
    ax.plot([0, 1], [0, 0], transform = ax.transAxes, **kwargs)
    ax.set_xlabel('')
    
for ax in [ax2]:
    ax.spines.top.set_visible(False)
    ax.plot([0, 1], [1, 1], transform = ax.transAxes, **kwargs)
    ax.set_xlabel('')
    
traditional.sum(axis = 1).plot(
    ax = ax1, 
  stacked = True,
    kind = 'bar', 
    subplots = False, 
    sharex = False, 
    use_index = True, 
    width = 0.95,
#    position = 1,
    fontsize = 20,
    edgecolor = 'black',
    linewidth = 1,
    rot = 360,
    color = 'black'
    )
ax1.set_ylim(230, 250)
ax1.set_yticks(
    ticks = np.linspace(230, 250, 2),
    labels = np.linspace(230, 250, 2),
    fontsize = 16
    )
ax1.yaxis.set_major_formatter(FormatStrFormatter('%.0f'))
ax1.set_xlabel('')

# re-adusting ax2
ax2.set_ylim(0, 5)
ax2.set_yticks(
    ticks = np.linspace(0, 5, 3),
    labels = np.linspace(0, 5, 3),
    fontsize = 16
    )

# seperating the HS from the ground data - bottom subplot
line = plt.Line2D(xdata = (0.7265, 0.7265),
                  ydata = (0.11, 0.47), 
                  color = 'black', 
                  linewidth = 5)
fig.add_artist(line)

# seperating the HS from the ground data - top subplot
line2 = plt.Line2D(xdata = (0.7265, 0.7265),
                  ydata = (0.508, 0.877), 
                  color = 'black', 
                  linewidth = 5)
fig.add_artist(line2)

for i, ax in enumerate([ax1, ax4]):
    ax.text(x = -0.055, y = 1.33, 
            s = chr(97 + i), # 65 = A, 97 = a
            transform = ax.transAxes,
            fontsize = 20, fontweight = 'bold', 
            va = 'top', ha = 'right')


plt.show()
      
# %% rutherford analysis against the morning data

# i KEEP OVERWRITING MYSELF
grouped_ground_data = grouped_ground_data.copy()
conc_concat = conc_concat.copy()
# need to combine dataframes along the index
grouped_ground_data.index.name = 'sample_location'
# concat: https://stackoverflow.com/questions/28097222/pandas-merge-two-dataframes-with-different-columns
for df in [conc_concat, grouped_ground_data]:
    df.reset_index(inplace = True)
    df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex = False)
full_concat = pd.concat([conc_concat, grouped_ground_data], ignore_index = True)
for df in [full_concat, conc_concat, grouped_ground_data]: # re-setting so I don't forget
    df.set_index('sample_location', inplace = True)

full_concat = full_concat.transpose()
    
ignore = [
  #  FROG (06:00 - 12:00)', 
          'FROG (12:00 - 18:00)'
          ]    
test = full_concat.copy()
for col in test.columns:
    if col not in ignore:
        test[col] = (test[col] - test['FROG (06:00 - 12:00)']) / test['FROG (06:00 - 12:00)'] * 100

test.drop(columns = ['FROG (12:00 - 18:00)', 'FROG (06:00 - 12:00)'],
          inplace = True)
df_copy = test.copy()
# only looking at targeted compounds
df = df_copy.loc[df_copy.index.isin(targeted_list)]
# can't handle Nans
df = df.fillna(0) 
df_clip = df.clip(lower=-100, upper=500)
annot_df = df.copy()
annot_df = annot_df.applymap(lambda x: "" if x == 0 else f"{x:.0f}%")

fig, ax = plt.subplots(
    figsize = (10, 10), 
    dpi = 200
    )
# normalizing colorbar to center around zero:
#norm = TwoSlopeNorm(vmin = df.values.min(), vcenter = 0, vmax = df.values.max()) 
norm = TwoSlopeNorm(vmin = -100, vcenter = 0, vmax = 500) 
# vmax = np.nanmax(np.abs(df.values))
# norm = mcolors.SymLogNorm(linthresh=50, 
#                         #  linscale = 100,
#                           vmin=-vmax, vmax=vmax)
ax = sns.heatmap(df_clip,
                     cmap = 'RdBu_r',
                   #  cmap = 'RdYlBu',
                   #  cmap = 'twilight_shifted',
                     linewidths = 2,
                     linecolor = 'black',
                     norm = norm,
                     square = False,
                     annot = annot_df,
                     fmt = ''
                     )
# colorbar:
cbar = ax.collections[0].colorbar
#tick_values = np.linspace(df.values.min(), df.values.max(), 10) 
tick_values = np.linspace(-100, 500, 10) 
cbar.set_ticks(tick_values)
cbar.formatter = mticker.StrMethodFormatter("{x:.0f}")
cbar.update_ticks()

# cbar.locator = mticker.SymmetricalLogLocator(base=10, linthresh=50)
# cbar.formatter = mticker.LogFormatter(base=10)
# cbar.update_ticks()

cbar.ax.tick_params(labelsize = 10)
cbar.set_label('% change', fontsize = 12)

ax.set_xticks(np.arange(len(df.columns)) + 0.5,  # 0.5 puts them in the center of the square
              labels = df.columns, 
              rotation = 45, fontsize = 14)
ax.set_yticks(np.arange(len(df.index)) + 0.5, 
              labels = df.index, 
              rotation = 0, fontsize = 14)
ax.set_title('% Change Against FROG AM Data (only targeted compounds')

plt.show()
        
# %% rutherford analysis against the pm data

# i KEEP OVERWRITING MYSELF
grouped_ground_data = grouped_ground_data.copy()
conc_concat = conc_concat.copy()
# need to combine dataframes along the index
grouped_ground_data.index.name = 'sample_location'
# concat: https://stackoverflow.com/questions/28097222/pandas-merge-two-dataframes-with-different-columns
for df in [conc_concat, grouped_ground_data]:
    df.reset_index(inplace = True)
    df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex = False)
full_concat = pd.concat([conc_concat, grouped_ground_data], ignore_index = True)
for df in [full_concat, conc_concat, grouped_ground_data]: # re-setting so I don't forget
    df.set_index('sample_location', inplace = True)

full_concat = full_concat.transpose()
    
ignore = [
    'FROG (06:00 - 12:00)', 
   #       'FROG (12:00 - 18:00)'
          ]    
test = full_concat.copy()
for col in test.columns:
    if col not in ignore:
        test[col] = (test[col] - test['FROG (12:00 - 18:00)']) / test['FROG (12:00 - 18:00)'] * 100

test.drop(columns = ['FROG (12:00 - 18:00)', 'FROG (06:00 - 12:00)'],
          inplace = True)
df_copy = test.copy()
df = df_copy.loc[df_copy.index.isin(targeted_list)]
# can't handle Nans
df = df.fillna(0) 
df_clip = df.clip(lower=-100, upper=500)
annot_df = df.copy()
annot_df = annot_df.applymap(lambda x: "" if x == 0 else f"{x:.0f}")

fig, ax = plt.subplots(
    figsize = (10, 10), 
    dpi = 200
    )
# normalizing colorbar to center around zero:
#norm = TwoSlopeNorm(vmin = df.values.min(), vcenter = 0, vmax = df.values.max()) 
norm = TwoSlopeNorm(vmin = -100, vcenter = 0, vmax = 500) 
# vmax = np.nanmax(np.abs(df.values))
# norm = mcolors.SymLogNorm(linthresh=50, 
#                         #  linscale = 100,
#                           vmin=-vmax, vmax=vmax)
ax = sns.heatmap(df_clip,
                     annot = annot_df, 
                   #  cmap = 'coolwarm',
                     cmap = 'RdBu_r',
                   #  cmap = 'twilight_shifted',
                     linewidths = 2,
                     linecolor = 'black',
                     norm = norm,
                     square = False,
                     fmt = ''
                     )
# colorbar:
cbar = ax.collections[0].colorbar
#tick_values = np.linspace(df.values.min(), df.values.max(), 10) 
tick_values = np.linspace(-100, 500, 10) 
cbar.set_ticks(tick_values)
cbar.formatter = mticker.StrMethodFormatter("{x:.0f}")
cbar.update_ticks()

# cbar.locator = mticker.SymmetricalLogLocator(base=10, linthresh=50)
# cbar.formatter = mticker.LogFormatter(base=10)
# cbar.update_ticks()

cbar.ax.tick_params(labelsize = 10)
cbar.set_label('% change', fontsize = 12)

ax.set_xticks(np.arange(len(df.columns)) + 0.5,  # 0.5 puts them in the center of the square
              labels = df.columns, 
              rotation = 45, fontsize = 14)
ax.set_yticks(np.arange(len(df.index)) + 0.5, 
              labels = df.index, 
              rotation = 0, fontsize = 14)
ax.set_title('% Change Against FROG PM Data (only targeted compounds)')

plt.show()

# %% rutherford analysis against full median ground data 

# stop overwriting yourself!
ground_data1 = ground_data.copy()
conc_concat1 = conc_concat.copy()

ground_data1.drop(columns = ['start_time', 'end_time', 'sample_id', 'hour'], inplace = True)
# average per compound
ground_data1 = pd.DataFrame(data = ground_data1.median(axis = 0))
ground_data1.rename(columns = {0 : 'ground_site_avg'}, inplace = True)
ground_data1 = ground_data1.transpose()
ground_data1.index.name = 'sample_location'
# concatting with hs samples
# concat: https://stackoverflow.com/questions/28097222/pandas-merge-two-dataframes-with-different-columns
for df in [conc_concat1, ground_data1]:
    df.reset_index(inplace = True)
    df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex = False)
full_concat = pd.concat([conc_concat1, ground_data1], ignore_index = True)

for df in [full_concat, conc_concat1, ground_data1]: # re-setting so I don't forget
    df.set_index('sample_location', inplace = True)
# setting locations as columns and compounds as index
full_concat = full_concat.transpose()

ignore = ['']

test = full_concat.copy()
test = test[['train', 'asphalt', 'LIEoverpass', 'gasstation', 'botanicalgarden',
             'cooking', 'regaldump', 'WWTP', 'ground_site_avg']]
for col in test.columns:
    if col not in ignore:
        test[col] = (test[col] - test['ground_site_avg']) / test['ground_site_avg'] * 100

test.drop(columns = ['ground_site_avg'],
          inplace = True)
df_copy = test.copy()
df = df_copy.loc[df_copy.index.isin(targeted_list)]
# can't handle Nans
df = df.fillna(0) 
df_clip = df.clip(lower=-100, upper=500)
annot_df = df.copy()
annot_df = annot_df.map(lambda x: "" if x == 0 else f"{x:.0f}")

fig, ax = plt.subplots(
    figsize = (10, 10), 
    dpi = 200
    )
# normalizing colorbar to center around zero:
#norm = TwoSlopeNorm(vmin = df.values.min(), vcenter = 0, vmax = df.values.max()) 
norm = TwoSlopeNorm(vmin = -60, vcenter = 0, vmax = 500) 
# vmax = np.nanmax(np.abs(df.values))
# norm = mcolors.SymLogNorm(linthresh=50, 
#                         #  linscale = 100,
#                           vmin=-vmax, vmax=vmax)
ax = sns.heatmap(df_clip,
                     annot = annot_df, 
                   #  cmap = 'coolwarm',
                     cmap = 'RdBu_r',
                   #  cmap = 'twilight_shifted',
                     linewidths = 2,
                     linecolor = 'black',
                     norm = norm,
                     square = False,
                     fmt = ''
                     )
# colorbar:
cbar = ax.collections[0].colorbar
#tick_values = np.linspace(df.values.min(), df.values.max(), 10) 
tick_values = [-60, -30, 0, 50, 100, 200, 300, 400, 500]
cbar.set_ticks(tick_values)
tick_labels = tick_values.copy()
tick_labels[-1] = '500+'
cbar.set_ticklabels(tick_labels)


# cbar.locator = mticker.SymmetricalLogLocator(base=10, linthresh=50)
# cbar.formatter = mticker.LogFormatter(base=10)
# cbar.update_ticks()

cbar.ax.tick_params(labelsize = 10)
cbar.set_label('% change', fontsize = 12)

labels = ['train station', 'asphalt', 'highway overpass', 'gas station', 'botanical garden', 
          'cooking', 'landfill', 'WWTP']
ax.set_xticks(np.arange(len(df.columns)) + 0.5,  # 0.5 puts them in the center of the square
              labels = labels, 
              rotation = 60,
              fontsize = 14)
ax.set_yticks(np.arange(len(df.index)) + 0.5, 
              labels = df.index, 
              rotation = 0, fontsize = 14)
ax.set_xlabel('')
#ax.set_title('% Change Against Median FROG Data (only targeted compounds)')

# seperating the HS from the ground data - bottom subplot
line = plt.Line2D(xdata = (0.435, 0.435),
                  ydata = (0.1, 0.9), 
                  color = 'black', 
                  linewidth = 4)
fig.add_artist(line)

plt.show()

# %% pm averages vs [voc]

df_copy = ground_data.copy()
df_copy.drop(columns = ['start_time', 'end_time', 'sample_id', 'hour'], inplace = True)
ground_avg = df_copy.mean()

meta_data_averages = meta_data.copy() # no overwriting !
# getting rid of unnecessary hotspots
drop_keys = ('07142023-pine_oak_arboretum_', '072523_cookingemissions_fb', 
                   '0813_farmersmarket', '0813_lumber', '0813_restaurant', '0813_wwtp')
for i in drop_keys:
    meta_data_averages.pop(i)
    
# okay averaging meta data
for key1, hs_dicts in meta_data_averages.items():
    for key2, df in hs_dicts.items():
        # convert numeric columns (skip first column)
        df.iloc[:, 1:] = df.iloc[:, 1:].apply(pd.to_numeric, errors = 'coerce')
        means = df.mean(numeric_only = True)  # Series
        meta_data_averages[key1][key2] = means.to_frame().T  # 1-row DataFrame
# averaging the voc data too 
averages = conc_concat.copy()
averages = averages.transpose()
averages.rename(columns = {
    'botanicalgarden' : 'botanical garden',
    'regaldump' : 'landfill', 
    'train' : 'train station',
    'gasstation' : 'gas station',
    'LIEoverpass' : 'highway overpass'
    }, inplace = True)
averages = averages.transpose()
stdev = averages.copy()

averages = pd.DataFrame(data = averages.mean(axis = 1)) # average per sampling location
stdev = pd.DataFrame(data = stdev.std(axis = 1))
for df in [averages, stdev]:
    df.rename(columns = {0 : 'voc_ppb'}, inplace = True)


# pulling out the pm data
pm25 = {}
pm1 = {}
for key1, hs_dicts in meta_data_averages.items():
    df = hs_dicts.get('pm2.5')
    if df is not None:
        pm25[key1] = df.iloc[0, 0]
    df = hs_dicts.get('pm1')
    if df is not None:
        pm1[key1] = df.iloc[0, 0]
# need to put them in the same order as the voc samples
key_order = ('07142023-maple-arboretum', '072523_cooking', '072623_regaldump',
             '072623_ny_sanitation', '080123_train', '0802gasstation2', '0802_LIEoverpass', '0809_asphalt')
ordered_pm25 = collections.OrderedDict()
ordered_pm1 = collections.OrderedDict()
for k in key_order:
    ordered_pm25[k] = pm25[k]
    ordered_pm1[k] = pm1[k]
list_pm25 = list(ordered_pm25.values())
list_pm1 = list(ordered_pm1.values())

# putting everything together to plot
for df in [averages, stdev]:
    df.insert(1, 'pm25', list_pm25)
    df.insert(2, 'pm1', list_pm1)
    df.reset_index(inplace = True)
   
averages.loc[len(averages)] = ["FROG", 0.06786022792933985, 0, 9.4]
stdev.loc[len(averages)] = ["FROG", 0, 0, 5.6]

for df in [averages, stdev]:
    df.set_index('sample_location', inplace = True)

# averages.insert(1, 'pm25', list_pm25)
# averages.insert(2, 'pm1', list_pm1)
# averages.reset_index(inplace = True)
# averages.loc[len(averages)] = ["FROG", 0.06786022792933985, 0, 9.4]
# averages.set_index('sample_location', inplace = True)

ground_only = averages.copy()
drop_sites = ['botanical garden', 'cooking', 'landfill', 'WWTP', 'train station', 
                          'gas station', 'highway overpass', 'asphalt']
ground_only.drop(columns = ['pm25'], inplace = True)
ground_only.drop(drop_sites, axis = 0, inplace = True)


gridspec = {'wspace' : 0.1, 
            'hspace' : 0.1,
            'height_ratios' : [0.4, 1]}
fig, (ax2, ax1) = plt.subplots(
    ncols = 1,
    nrows = 2,
    figsize = (4, 3), 
    dpi = 200,
    gridspec_kw = gridspec
    )

levels, categories = pd.factorize(averages.index)
colors = [plt.cm.tab10(i) for i in levels] # using the "tab10" colormap
handles = [mpatches.Patch(color=plt.cm.tab10(i), label=c) for i, c in enumerate(categories)]

ax1.scatter(averages['pm1'],
           averages['voc_ppb'], 
           c = colors,
           linestyle = '',
           marker = 'o',
        #   cmap = 'viridis'
           ) 
# for x, y, xerr, color in zip(
#     averages['pm1'],
#     averages['voc_ppb'],
#     stdev['pm1'],
#     colors
# ):
#     ax1.errorbar(
#         x, y,
#         xerr=xerr,
#         color=color,
#         linestyle='',
#         marker='o'
#     )

ax1.errorbar(ground_only['pm1'],
           ground_only['voc_ppb'], 
           xerr = 5.6,
           c = colors[8],
           linestyle = '',
           marker = 'o',
           capsize = 3
           )

ax1.set_ylim(0, 0.2)
ax1.set_xlabel('Averaged $PM_1$ [μg $m^3$]')
ax1.set_ylabel('Averaged VOC [$ppb_v$]')
#color_bar = plt.colorbar()
# top, split axis plot
ax2.xaxis.set_visible(False)
ax2.spines.bottom.set_visible(False)
ax1.spines.top.set_visible(False)
ax2.tick_params(labelbottom = False, labeltop = True)  # don't put tick labels at the top
    
# setting those horizonantal lines
# source code for the split axis: https://matplotlib.org/stable/gallery/subplots_axes_and_figures/broken_axis.html
d = 0.5  # proportion of vertical to horizontal extent of the slanted line
kwargs = {'marker' : [(-1, -d), (1, d)], 'markersize' : 12,
              'linestyle' : "none", 'color' : 'k', 'mec' : 'k', 'mew' : 1, 'clip_on' : False}
ax2.plot([0, 1], [0, 0], transform = ax2.transAxes, **kwargs)
ax1.plot([0, 1], [1, 1], transform = ax1.transAxes, **kwargs)

ax2.scatter(averages['pm1'],
           averages['voc_ppb'], 
           c = colors,
           linestyle = '',
           marker = 'o',
        #   cmap = 'viridis'
           ) 


ax2.set_ylim(10.5, 11.5)
ax2.legend(handles = handles,
          loc = 'upper right',
          ncols = 2,
          fontsize = 'x-small',
          frameon = 'False'
           )

plt.show()

# %% correlations

df = conc_concat.copy()
df_no_gas = conc_concat.copy()
# dropping gas-station since its such an outlier
df_no_gas.drop('gasstation', inplace = True)
df_no_gas.reset_index(inplace = True, drop = True)
df.reset_index(inplace = True, drop = True)

gridspec = {'wspace' : 0.3, 
            'hspace' : 0.3}
fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(
    ncols = 2,
    nrows = 2,
    figsize = (10.5, 6), 
    dpi = 300,
    gridspec_kw = gridspec
    )

lw = 2
linestyle = 'solid'
label_fontsize = 14
tick_fontsize = 12
fontweight = 'normal'
markersize = 12
legend_fontsize = 12
loc = 'upper left'
x_unit = '$ppb_v$'
y_unit = '$ppb_v$'
linecolor = 'black'

# w/ gas station
simple_corr_plot(ax1, 'toluene', 'ethylbenzene', df, 0.4, False, False, False, True, '#5A0B4D', linecolor,
                 lw, linestyle, label_fontsize, tick_fontsize, fontweight, markersize, legend_fontsize, 
                 loc, x_unit, y_unit)
simple_corr_plot(ax2, 'toluene', 'o-xylene', df, 0.4, False, False, False, True, '#003B36', linecolor,
                 lw, linestyle, label_fontsize, tick_fontsize, fontweight, markersize, legend_fontsize, 
                 loc, x_unit, y_unit)
# w/out gas station
simple_corr_plot(ax3, 'toluene', 'ethylbenzene', df_no_gas, 0.2, False, False, False, True, '#C18CB8', linecolor,
                 lw, linestyle, label_fontsize, tick_fontsize, fontweight, markersize, legend_fontsize, 
                 loc, x_unit, y_unit)
simple_corr_plot(ax4, 'toluene', 'o-xylene', df_no_gas, 0.2, False, False, False, True, '#6F8381', linecolor,
                 lw, linestyle, label_fontsize, tick_fontsize, fontweight, markersize, legend_fontsize, 
                 loc, x_unit, y_unit)
for i, ax in enumerate([ax1, ax2, ax3, ax4]):
    ax.text(x = -0.055, 
            y = 1.15, 
            s = chr(97 + i), # 65 = A, 97= a 
            transform = ax.transAxes,
            fontsize = 14, 
            fontweight = 'bold', 
            va = 'top', ha = 'right')

plt.show()

# %% sweater plot by % cmpd distribution - all compounds for SI

df = conc_concat.copy()
# Replacing "ND" w/ nan and setting all cols but datetime to numeric
df.replace('ND', np.nan, inplace = True)
for col in  df.columns:
    df[col] = pd.to_numeric(df[col], errors = 'coerce')

df_pct = df.div(df.sum(axis = 1), axis = 0) * 100
df = df_pct.copy()

fig, ax = plt.subplots(figsize = (24, 14), 
                 dpi = 100)
df.plot(ax = ax, 
               stacked = True,
                 kind = 'bar', 
                 subplots = False, 
                 sharex = False, 
                 use_index = True, 
                 width = 0.95,
             #    position = 1,
                 fontsize = 20,
                 edgecolor = 'black',
                 linewidth = 0.75,
                 rot = 360,
                 color = 'white'
                 )

top_list = []
n_rows = len(df)
n_cols = len(df.columns)

for bar_idx, (index, row) in enumerate(df.iterrows()):
    # top_cols = pd.to_numeric(row, errors = 'coerce').nlargest(5).index.tolist()
    # top_list.append(top_cols) # getting top cmpds from each HS

    for col_idx, col in enumerate(df.columns):
        # Find the correct bar (patch)
        bar = ax.patches[col_idx * n_rows + bar_idx]
        color = cmpd_colors_dict.get(col, 'white')
        alpha = 1
        # if col in targeted_list:
        #     color = cmpd_colors_dict.get(col, 'white')
        #     alpha = 1
        # else:
        #     color = cmpd_colors_dict.get(col, 'black')
        #     alpha = 0.15
        bar.set_color(color)
        bar.set_alpha(alpha)
        bar.set_edgecolor('black')
    
    cum_height = 0
   
    for col_idx, col in enumerate(df.columns):
    #   if col in targeted_list:
        filtered_row = row[targeted_list]

        top_cols = pd.to_numeric(row, errors = 'coerce').nlargest(6).index.tolist()
        top_list.append(top_cols)
        
        bar = ax.patches[col_idx * n_rows + bar_idx]

        height = bar.get_height()
        if height <= 0 or pd.isna(height):
            continue
        if col not in top_cols:
            continue

        x = bar_idx
        y = bar.get_y() + height / 2

        wrapped_label = '\n'.join(textwrap.wrap(col, 
                                                width = 16))
        ax.text(
            x,
            y,
            f'{wrapped_label}: {height:.1f}%',
            ha='center',
            va='center',
            fontsize=12,
            zorder=1000,
            clip_on=False
        )
            
# combining top cmpds into one list
top_cmpds = []
for l in top_list:
    top_cmpds.extend(l)
# removing duplicates
top_cmpds = list(set(top_cmpds))

ax.set_ylim(0, 100)
ax.get_legend().remove()
ax.set_xlabel("")

labels = ['botanical garden', 'cooking', 'landfill', 'WWTP', 'train station', 
          'gas station', 'highway overpass', 'asphalt']

ax.set_xticks(
    ticks = range(len(df)),
    labels = labels,
    rotation = 30,
    fontsize = 20
    )
ax.set_ylabel('Compund Distribution (%)',
              fontsize = 20)

# %% temporal vs spatial variability
'''
From Delphine comment on v4 paper draft:
"I think the big question a reader/reviewer would have is: how do you know the differences aren’t because of some
one-off event or temporal variability? You can answer this with comparing the FROG data – just follow the Rutherford 
calculation by running a script that calculates Ct instead of Csample (where each individual time point at FROG is a Ct). 
Then the histogram of those points will describe the true variability for each compound. 
You can fit the resulting histogram to a Gaussian distribution (or calculate the mean/standard deviation of Cvary for the 
time-resolved data). If the Cvary for each hotspot is outside of the standard deviation of the Cvary distribution from 
the ground site, then you know the site-to-site variability is substantial. 
This will then let you say that the site-to-site variability is bigger (or smaller, or within uncertainty) of 
temporal variability."
'''

# temporal variability
# stop overwriting yourself!
ground_data1 = ground_data.copy()
ground_data_median = ground_data.copy()

for df in [ground_data1, ground_data_median]:
    df.drop(columns = ['start_time', 'end_time', 'sample_id', 'hour'], inplace = True)

# need compound medians
medians = ground_data_median.median()
rutherford_temporal_ground = (ground_data1 - medians) / medians * 100

df_copy_temp = rutherford_temporal_ground.copy()
df_copy_temp = df_copy_temp.transpose() # need compound names as index
# only looking at targeted compounds
df_temp = df_copy_temp.loc[df_copy_temp.index.isin(targeted_list)]
# resetting and adding back in sample_date column
df_temp = df_temp.transpose()
start_time = ground_data['start_time']
df_temp.insert(0, 'start_time', start_time)
df_temp.set_index('start_time', inplace = True)
# can't handle Nans
#df_temp = df_temp.fillna(0) 
df_temp_stats = df_temp.describe()

# # plots
# for col in df_temp.columns:
#     fig, ax = plt.subplots()
#     ax.hist(df_temp[col], density = False, histtype = 'step')
#     ax.set_title(f'{col}: temporal variability')


# spatial variability
ground_data1 = ground_data.copy()
conc_concat1 = conc_concat.copy()

ground_data1.drop(columns = ['start_time', 'end_time', 'sample_id', 'hour'], inplace = True)
# average per compound
ground_data1 = pd.DataFrame(data = ground_data1.median(axis = 0))
ground_data1.rename(columns = {0 : 'ground_site_avg'}, inplace = True)
ground_data1 = ground_data1.transpose()
ground_data1.index.name = 'sample_location'
# concatting with hs samples
# concat: https://stackoverflow.com/questions/28097222/pandas-merge-two-dataframes-with-different-columns
for df in [conc_concat1, ground_data1]:
    df.reset_index(inplace = True)
    df.columns = pd.io.common.dedup_names(df.columns, is_potential_multiindex = False)
full_concat = pd.concat([conc_concat1, ground_data1], ignore_index = True)

for df in [full_concat, conc_concat1, ground_data1]: # re-setting so I don't forget
    df.set_index('sample_location', inplace = True)
# setting locations as columns and compounds as index
full_concat = full_concat.transpose()

ignore = ['']

test = full_concat.copy()
test = test[['train', 'asphalt', 'LIEoverpass', 'gasstation', 'botanicalgarden',
             'cooking', 'regaldump', 'WWTP', 'ground_site_avg']]
for col in test.columns:
    if col not in ignore:
        test[col] = (test[col] - test['ground_site_avg']) / test['ground_site_avg'] * 100

test.drop(columns = ['ground_site_avg'],
          inplace = True)
df_copy_spatial = test.copy()
df_spatial = df_copy_spatial.loc[df_copy_spatial.index.isin(targeted_list)]
# need compounds as columns
df_spatial = df_spatial.transpose()
df_spatial = df_spatial.fillna(0) 

# %%

df = conc_concat.copy()
df = df.transpose()




