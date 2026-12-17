''' Plotting functions for ooi data and reduced OOI data.'''


import matplotlib.pyplot as plt


def plot_raw_ts(c,d,t1=None, t2=None):
    fig, (ax, axb) = plt.subplots(2, 1, figsize=(14, 12), sharex=True)

    ax.plot(c['time'].sel(time=slice(t1, t2)), c['sea_water_temperature'].sel(time=slice(t1, t2)), color='tab:red', linestyle='', marker= '.', label='Temperature (°C)')
    ax.set_ylabel('Temperature (°C)', color='tab:red')
    ax.set_title('Irminger Sea Temperature and Salinity at 12m Depth')

    ax2 = ax.twinx()
    ax2.plot(c['time'].sel(time=slice(t1, t2)), c['sea_water_practical_salinity'].sel(time=slice(t1, t2)), color='tab:blue', linestyle='', marker='.', label='Salinity (PSU)')
    ax2.set_ylabel('Salinity (PSU)', color='tab:blue')

    ax.grid()
    ax2.grid()

    axb.plot(d['time'].sel(time=slice(t1, t2)), d['oxygen_concentration_corrected'].sel(time=slice(t1, t2)), color='tab:green', linestyle='', marker='.', label='Oxygen (µmol/kg)')
    axb.set_ylabel('Oxygen (µmol/kg)', color='tab:green')
    axb.grid()

    fig.autofmt_xdate()

    return fig


def plot_bursts(raw, stats, var, label, color, t1=None, t2=None):
    # for +/- 2 MAD around each median.
    fig, ax = plt.subplots(1, 1, figsize=(14, 6))

    temp_median = stats[var]['median'].loc[slice(t1, t2)]
    temp_mad = stats[var]['mad'].loc[slice(t1, t2)]

    ax.plot(raw['time'].sel(time=slice(t1, t2)), raw['sea_water_temperature'].sel(time=slice(t1, t2)), color='tab:red', linestyle='', marker= '.', label='Temperature (°C)')

    ax.set_ylabel(label, color=color)
    ax.set_title('Irminger Sea Temperature and Salinity at 12m Depth')


    ax.plot(temp_median.index, temp_median, color=color, label='Temperature (°C)')
    ax.fill_between(temp_median.index, temp_median - 2*temp_mad, temp_median + 2*temp_mad,
                    color=color, alpha=0.5, linewidth=0, label='±1 MAD')
    ax.set_ylabel('Temperature (°C)', color=color)
    ax.set_title('Irminger Sea Temperature and Salinity (median ± MAD) at 12m Depth')

    ax2 = ax.twinx()
    sal_median = stats['sea_water_practical_salinity']['median'].loc[slice(t1, t2)]
    sal_mad = stats['sea_water_practical_salinity']['mad'].loc[slice(t1, t2)]
    ax2.plot(raw['time'].sel(time=slice(t1, t2)), raw['sea_water_practical_salinity'].sel(time=slice(t1, t2)), color='tab:blue', linestyle='', marker='.', label='Salinity (PSU)')
    ax2.plot(sal_median.index, sal_median, color='tab:blue', label='Salinity (PSU)')
    ax2.fill_between(sal_median.index, sal_median - 2*sal_mad, sal_median + 2*sal_mad,
                    color='tab:blue', alpha=0.5, linewidth=0, label='±1 MAD')
    ax2.set_ylabel('Salinity (PSU)', color='tab:blue')

    ax.grid()
    fig.autofmt_xdate()

    return fig