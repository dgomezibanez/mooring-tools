"""Create summary medians. Also Merge CTD + DOSTA burst statistics into a dataset with metadata."""

import pandas as pd
import xarray as xr
import numpy as np


def resample_bursts(df: pd.DataFrame, resample_period: str = '900s') -> pd.DataFrame:
    '''
    Takes a Pandas DataFrame, returns a new DataFrame containing only the mean and deviation of 15-min time slices.
    
    
    Parameters
    ----------
    
    df must have DateTimeIndex
    resample_period string default 15 min bursts


    Returns
    -------

    df containing median and deviation. index at start of each burst
    '''

    resampler = df.resample(resample_period, origin='start_day', offset=pd.Timedelta('3150s'))
    median = resampler.median()

    # Now calculate the median absolute deviation
    group_median = resampler.transform('median')
    deviations = (df - group_median).abs()
    mad = deviations.resample(resample_period, origin='start_day', offset=pd.Timedelta('3150s')).median()

    out_stats = pd.concat([median, mad], axis=1, keys=['median', 'mad']).swaplevel(axis=1).sort_index(axis=1)
    # Adjust back to the start of the sample period
    out_stats.index = out_stats.index + pd.Timedelta(resample_period) / 2

    return out_stats

    
def fill_harmonic_gaps(series:pd.Series, periods:tuple[str,str]=("365.25D", "182.625D")) -> tuple[pd.Series, pd.Series]:
    """Fill gaps in a time-indexed Series with a trend + harmonic fit.

    Model: y(t) = a0 + a1*t + A1*cos(w1*t) + B1*sin(w1*t) + A2*cos(w2*t) + B2*sin(w2*t)
    This is linear in its coefficients, so it is fit with ordinary least
    squares on the non-gap points, then evaluated everywhere to fill the gaps.

    Parameters
    ----------
    series : pandas.Series
        Time-indexed values, with NaNs marking gaps to fill.
    periods : tuple[str, ...], default ("365.25D", "182.625D")
        Harmonic periods to fit. Defaults are annual and semiannual cycles.

    Returns
    -------
    filled : pandas.Series
        The input series with the gaps replaced by the fitted values.
    fitted : pandas.Series
        The fitted model evaluated at every time in the input.
    """
    t = (series.index - series.index[0]) / pd.Timedelta('1s')
    omegas = [2 * np.pi / (pd.Timedelta(p) / pd.Timedelta('1s')) for p in periods]

    X = np.column_stack([
        np.ones_like(t),
        t,
        *[f(omega * t) for omega in omegas for f in (np.cos, np.sin)],
    ])

    valid = series.notna().values
    coeffs, *_ = np.linalg.lstsq(X[valid], series.values[valid], rcond=None)

    fitted = pd.Series(X @ coeffs, index=series.index)
    filled = series.where(valid, fitted)
    return filled, fitted



# Attributes that describe each variable
VARIABLE_ATTRS = {
    "sea_water_temperature": {"units": "degrees_Celsius", "long_name": "Sea Water Temperature"},
    "sea_water_practical_salinity": {"units": "1", "long_name": "Sea Water Practical Salinity"},
    "sea_water_pressure": {"units": "dbar", "long_name": "Sea Water Pressure"},
    "sea_water_density": {},
    "oxygen_concentration_corrected": {"units": "umol kg-1", "long_name": "Corrected Dissolved Oxygen Concentration"},
}

# Attributes that describe the statistic that was computed
STAT_ATTRS = {
    "median": {"comment": "Median of each 15-minute burst of samples"},
    "mad": {"comment": "Median absolute deviation of each 15-minute burst of samples"},
}

# Attributes of the modeled flag, which is not in the units of the variable
FLAG_ATTRS = {"units": "1", "comment": "Indicates whether a value was observed (0) or modeled (1)"}



def flag_and_flatten(stats: pd.DataFrame, was_filled: pd.DataFrame, keep_vars: list[str]) -> pd.DataFrame:
    """
    
    Restrict to `keep_vars`, add a modeled_flag per variable, and flatten
    the 2-level (variable, stat) columns into single flat names.
    
    Returns: A Pandas DataFrame with the keep_vars and flagged with if they are modeled of observed.
    
    """
    stats = stats.loc[:, keep_vars].copy()
    for var in keep_vars:
        stats[(var, "modeled_flag")] = was_filled[var].astype(int)

    stats.columns = ["_".join(col).strip() for col in stats.columns.values]
    return stats


def merge_ctd_dosta(ctd_flat, dosta_flat):
    """Outer-merge flattened CTD and DOSTA tables and attach variable attributes."""
    merged = pd.merge(ctd_flat, dosta_flat, left_index=True, right_index=True, how="outer")
    merged.index.name = "time"
    ds = merged.to_xarray()

    for var in ds.data_vars:
        if var.endswith("_modeled_flag"):
            ds[var].attrs.update(FLAG_ATTRS)
            continue
        for stat, stat_attrs in STAT_ATTRS.items():
            if var.endswith(f"_{stat}"):
                base_name = var[: -(len(stat) + 1)]
                ds[var].attrs.update(VARIABLE_ATTRS.get(base_name, {}))
                ds[var].attrs.update(stat_attrs)
                break

    return ds


def save_merged_dataset(ds, path):
    """
    Write a merged dataset to netCDF, with a couple of dataset-level attrs.
    """
    ds.attrs.setdefault("source", "OOI GI01SUMO near-surface instrument frame (CTD + DOSTA)")
    ds.attrs.setdefault("processing", "15-minute burst median/MAD; gaps filled with linear trend + harmonic fit")
    ds.to_netcdf(path)