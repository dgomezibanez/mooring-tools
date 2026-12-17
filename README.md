# Mooring Tools

A collection of python functions for plotting OOI NSIF data.

## Installation

Project uses UV to manage python package enironment.

To use the library in a ipython notebook:

1. Initialize uv environment in the folder with the notebook. "uv init"
2. add the repo as uv dependency:
```
uv add git+https://github.com/dgomezibanez/mooring-tools.gitq
```
this will trigger some magic in the pyproject.toml
3. import the library inside your script



## Usage

```
import pandas as pd
import xarray as xr
import numpy as np
import os
import matplotlib.pyplot as plt
from mooring_tools.andys import resample_bursts, fill_harmonic_gaps, merge_ctd_dosta, flag_and_flatten, save_merged_dataset
from mooring_tools.ooi_plotting import plot_bursts, plot_raw_ts
```

