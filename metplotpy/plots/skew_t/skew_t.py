# ============================*
# ** Copyright UCAR (c) 2023
# ** University Corporation for Atmospheric Research (UCAR)
# ** National Center for Atmospheric Research (NCAR)
# ** Research Applications Lab (RAL)
# ** P.O.Box 3000, Boulder, Colorado, 80307-3000, USA
# ============================*

import io
import sys
import os
import re
import logging
import warnings
from datetime import datetime

import pandas
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from metpy.plots import SkewT

from metplotpy.plots import util

"""
  Generate a skew T-log P diagram from TC Diag output
  Currently supports reading in TC Diag ASCII.

"""

def extract_sounding_data(input_file):
    with open(input_file) as infile:
        data = infile.readlines()

    # Identify the lines that bracket the sounding data.
    # The data sections are identified as "STORM DATA", "SOUNDING DATA", and "CUSTOM
    # DATA".
    # Capture the rows of data that fall between the "SOUNDING DATA" header and the
    # "CUSTOM DATA" header.
    start_line = end_line = None
    for idx, cur in enumerate(data):
        text = cur.split()
        if 'SOUNDING' in text:
            # This is the data we want
            start_line = idx
        if 'CUSTOM' in text:
            end_line = idx

    if start_line is None or end_line is None or end_line <= start_line:
        raise ValueError(f"No SOUNDING DATA section followed by a CUSTOM DATA "
                         f"section in {os.path.basename(input_file)}")

    # Now extract the lines that are in the SOUNDING section.  The first line
    # contains the pressure levels in mb.
    pressure_levels_row: list = data[start_line + 2: start_line + 3]
    # Remove the nlevel and nlevel values from the list
    only_pressure_levels = pressure_levels_row[0].split()
    pressure_levels = only_pressure_levels[3:]
    sounding_data: list = data[start_line + 2: end_line - 1]

    # Read the sounding data into a pandas dataframe from memory, so no scratch
    # file is left in the output directory. Replace any 9999 values with the
    # string 'NA'.
    sounding_text = io.StringIO("".join(sounding_data))
    df_raw: pandas.DataFrame = pd.read_csv(sounding_text, sep=r'\s+', skiprows=1, engine='python')
    df_raw.replace(9999, 'NA', inplace=True)

    # Rename some columns so they are more descriptive
    df: pandas.DataFrame = df_raw.rename(columns={'TIME': 'FIELD', '(HR)': 'UNITS'})

    return df, pressure_levels


def retrieve_date_and_basin(input_file) -> tuple:
    ''' Retrieve the yyyymmdd date and basin and storm id eg AL## from the first
        two lines of the data file.

        Args:
           input_file:  The ASCII input file

        Returns:
           a tuple of strings:  the first is the yyyymdd date, followed by the basin
           and storm id.
    '''

    with open(input_file) as infile:
        data = infile.readlines()
        for idx, cur in enumerate(data):
            if idx == 0:
                ymd_string = cur
            elif idx == 1:
                basin_stormid_str = cur

    ymd = re.match(r'(.*)(\d{10})', ymd_string)
    if ymd:
        ymd_date = ymd.group(2)

    basin_storm = re.match(r'(.*)(\w{4})', basin_stormid_str)
    if basin_storm:
        basin_storm_info = basin_storm.group(2)

    return ymd_date, basin_storm_info


def retrieve_units(sounding_data: pd.DataFrame) -> dict:
    '''
       Retrieve the units from the ASCII file.

       Args:
          sounding_data:  The pandas dataframe containing the sounding data.

       Returns:
         units: a dictionary of the field as key and units as value (where the
         parenthesis
                are removed from the unit descriptor).
    '''

    fields_str = sounding_data.FIELD
    units = {}

    # Get the units for the field (use the surface level, so we can capture the
    # Pressure units).
    # Also get the Z_1000 to get the height, as there is no Z_SURF field.
    for cur_field in fields_str:
        level_str = re.match(r'(Z)_1000', cur_field)
        field_level_str = re.match(r'(\w)_SURF', cur_field)
        if level_str:
            field_level_str = level_str
        if field_level_str:
            field_name = field_level_str.group(1)

            units_str_series: pd.Series = (
                (sounding_data.loc[sounding_data.FIELD == cur_field]).UNITS)
            units_str = units_str_series.iloc[0]

            # Clean up the enclosing parenthesis
            unit: list = re.findall(r"\((.*?)\)", units_str)
            units[field_name] = unit[0]

    return units


def extract_sfc_pressures(sounding_data: pd.DataFrame,
                          hour_of_interest: str) -> dict:
    ''' From the soundings data, retrieve the surface pressure values and then append
    the remaining
        pressure values

        Args:
            sounding_data:  The dataframe containing the soundings data of interest.
            hour_of_interest:  A string representation of the hour of interest.

        Returns:
            A list of pressures as a dictionary, with each key representing the hour
            of the sounding data, and
            each corresponding value a list of all the associated pressures.
    '''

    # Store all the pressures in a dictionary, where the keys are the hours and the
    # values are a list of pressure
    # values.  For SURF, read the
    # dataframe and extract the value from the P_SURF row for each time column.
    sfc_pressures_by_hour = {}
    columns = list(sounding_data.columns)
    columns[2:]

    # Get the location of the surface pressure from the P_SURF row
    psfc_idx: pd.Index = sounding_data.index[sounding_data.FIELD == 'P_SURF']
    hours: pd.Series = sounding_data[hour_of_interest]
    pressure: pd.Series = hours.iloc[psfc_idx].values[0]
    # (pressure.values[0])
    sfc_pressures_by_hour[hour_of_interest] = pressure

    return sfc_pressures_by_hour


def retrieve_pressures(sounding_data: pd.DataFrame, hour_of_interest: str,
                       pressure_levels: list) -> list:
    '''For each hour of interest, create the list of pressures in mb, extracted from
    the ASCII data.

     Args:
           sounding_data:  The dataframe containing the sounding data.
           hour_of_interest:  The hour of sounding data.
           all_pressure_levels: A list of all the numerical values of pressure in mb
           (represented as strings)

    '''

    # First, get the surface pressure level, all the other pressure levels that are
    # above surface level are the same
    sfc_pressure = extract_sfc_pressures(sounding_data, hour_of_interest)

    # Now retrieve the list of above surface levels (mb) and append these to the
    # sfc_pressure
    all_pressure_levels = pressure_levels.copy()
    all_pressure_levels.insert(0, str(sfc_pressure[hour_of_interest]))

    return all_pressure_levels


def convert_pressures_to_ints(all_pressure_levels: list) -> list:
    ''' Convert the str representation of the pressures into ints so they can be used
    by Metpy to generate a
        skew T plot.

         Args:
           sounding_data:  The dataframe containing the sounding data.
           hour_of_interest:  The hour of sounding data.
           all_pressure_levels: A list of all the numerical values of pressure in mb
           (represented as strings)
    '''
    # pressures_as_int = [int(level) for level in all_pressure_levels if level ! NA]
    pressures_as_int = []
    for level in all_pressure_levels:
        if level != 'NA':
            pressures_as_int.append(int(level))

    return pressures_as_int


def retrieve_temperatures(sounding_data: pd.DataFrame, hour_of_interest: str,
                          all_pressure_levels: list) -> list:
    '''Retrieve all the temperatures in the soundings dataframe based on pressure level.

       Args:
           sounding_data:  The dataframe containing the sounding data.
           hour_of_interest:  The hour of sounding data.
           all_pressure_levels: A list of all the numerical values of pressure in mb
           (represented as strings)
       Returns:
           A list of temperature values, corresponding to the pressure level (in mb).
    '''

    # Replace the value for the surface pressure with SURF so we can construct the
    # name of the temperature field.
    above_sfc = all_pressure_levels[1:]
    plevs = above_sfc.copy()
    plevs.insert(0, 'SURF')

    temperatures_by_hour = []
    for cur_lev in plevs:
        # Create the string describing the pressure levels
        temp_prefix = 'T_'
        temp_field = temp_prefix + cur_lev

        # Get the location of the temperature from the temp_field row.
        temp_idx: pd.Index = sounding_data.index[sounding_data.FIELD == temp_field]
        hours: pd.Series = sounding_data[hour_of_interest]
        temp_hour: pd.Series = hours.iloc[temp_idx].values[0]
        # Temperatures need to be divide by 10 since units are 10C
        if temp_hour != 'NA':
            temperatures_by_hour.append(int(temp_hour) / 10)

    return temperatures_by_hour


def retrieve_rh(sounding_data: pd.DataFrame, hour_of_interest: str,
                all_pressure_levels: list) -> list:
    '''Retrieve all the relative humidities in the soundings dataframe based on
    pressure level.

       Args:
           sounding_data:  The dataframe containing the sounding data.
           hour_of_interest:  The hour of sounding data.
           all_pressure_levels: A list of all the numerical values of pressure in mb
           (represented as strings)
       Returns:
           A list of relative humidity values, corresponding to the pressure level (
           in mb).
    '''


    # Replace the value for the surface pressure with SURF so we can construct the
    # name of the temperature field.
    above_sfc = all_pressure_levels[1:]
    plevs = above_sfc.copy()
    plevs.insert(0, 'SURF')

    rh_by_hour = []
    for cur_lev in plevs:
        # Create the string describing the pressure levels
        rh_prefix = 'R_'
        rh_field = rh_prefix + cur_lev

        # Get the location of the rh from the rh_field row.
        rh_idx: pd.Index = sounding_data.index[sounding_data.FIELD == rh_field]
        hours: pd.Series = sounding_data[hour_of_interest]
        rh_hour: pd.Series = hours.iloc[rh_idx].values[0]
        rh_by_hour.append(rh_hour)

    return rh_by_hour


def retrieve_winds(sounding_data: pd.DataFrame, hour_of_interest: str,
                   all_pressure_levels: list, logger) -> tuple:
    '''
        Retrieve the u- and v-wind barbs

        Args:
           sounding_data:  The data from the sounding file, represented by a data frame.
           hour_of_interest:  The hour when this sounding was taken.
           all_pressure_levels:  All pressure levels corresponding to this data.
           logger: logging object

        Returns:
           a tuple of lists: u- and v-winds in kts
    '''
    # Replace the value for the surface pressure with SURF so we can construct the
    # name of the temperature field.
    above_sfc = all_pressure_levels[1:]
    plevs = above_sfc.copy()
    plevs.insert(0, 'SURF')

    u_wind_by_hour = []
    v_wind_by_hour = []
    for cur_lev in plevs:
        # Create the string describing the pressure levels
        u_prefix = 'U_'
        v_prefix = 'V_'
        u_field = u_prefix + cur_lev
        v_field = v_prefix + cur_lev

        # Get the location of the u_wind and v_wind from the u_field row and v_field
        # row, respectively.

        # u-wind
        u_idx: pd.Index = sounding_data.index[sounding_data.FIELD == u_field]
        hours: pd.Series = sounding_data[hour_of_interest]

        # If the field name has been incorrectly formatted, we will observe and
        # IndexError.
        error_msg_1 = "Could not find the field"
        error_msg_2 = "Probable cause is incorrectly formatted data. Please check the" \
                      " data file"
        try:
            u_hour: pd.Series = (hours.iloc[u_idx].values[0]) / 10
        except IndexError:
            logger.error(f"Index Error: {error_msg_1} {u_field}, {error_msg_2}")
            sys.exit()
        u_wind_by_hour.append(u_hour)

        # v-wind
        v_idx: pd.Index = sounding_data.index[sounding_data.FIELD == v_field]

        # If the field name has been incorrectly formatted, we will observe and
        # IndexError.
        try:
            v_hour: pd.Series = (hours.iloc[v_idx].values[0]) / 10
        except IndexError:
            error_msg = error_msg_1 + error_msg_2
            logger.error(f"Index Error: {error_msg}")
            sys.exit()
        v_wind_by_hour.append(v_hour)

    return u_wind_by_hour, v_wind_by_hour


def calculate_dewpoint(rh: list, temps: list, logger) -> list:
    from metpy.calc import dewpoint_from_relative_humidity
    from metpy.units import units

    '''
       Calculate the dewpoints from the relative humidities and temperatures.

       Args:
       rh : a list of relative humidities
       logger: logging object

       temps: a list of temperatures in degrees Celsius

       Returns:
        A list of dewpoints in degrees Celsius


    '''

    zipped = zip(rh, temps)
    dewpts = []
    for idx, cur_vals in enumerate(zipped):
        cur_rh = cur_vals[0]
        cur_temp = cur_vals[1]

        if cur_rh == 0:
            dewpoint = np.nan
        else:
                if cur_rh != 'NA':
                    calc_dewpoint = dewpoint_from_relative_humidity(cur_temp * units.degC,
                                                                    cur_rh * units.percent)
                    dewpoint = calc_dewpoint.magnitude

        dewpts.append(dewpoint)

    return dewpts


def retrieve_height(sounding_data: pd.DataFrame, hour_of_interest: str,
                    all_pressure_levels: list) -> list:
    '''Retrieve all the heights (in decameters) in the soundings dataframe based on
    pressure level.

       Args:
           sounding_data:  The dataframe containing the sounding data.
           hour_of_interest:  The hour of sounding data.
           all_pressure_levels: A list of all the numerical values of pressure in mb
           (represented as strings)
       Returns:
           A list of heights in meters, corresponding to the pressure level (in mb).
    '''

    # Replace the value for the surface pressure with SURF so we can construct the name
    # of the height field.
    above_sfc = all_pressure_levels[1:]
    plevs = above_sfc.copy()
    plevs.insert(0, 'SURF')
    hgt_by_hour = []

    for cur_lev in plevs:
        # Create the string describing the pressure levels
        hgt_prefix = 'Z_'
        hgt_field = hgt_prefix + cur_lev

        # Get the location of the height from the hgt_field row.
        hgt_idx: pd.Index = sounding_data.index[sounding_data.FIELD == hgt_field]
        hours: pd.Series = sounding_data[hour_of_interest]
        # Convert from decameters to meters

        #  Make special accomodation for no Z_SURF, which is just 0
        if hgt_field == 'Z_SURF':
            hgt_hour = 0
        else:
            try:
                hgt_hour: pd.Series = (hours.iloc[hgt_idx].values[0]) * 10
            except IndexError:
                logger.error(f"IndexError: Could not find field  {hgt_field}.  "
                             f"Probably due to incorrectly formatted or unexpected "
                             f"formatting of data.")
                sys.exit()
        hgt_by_hour.append(hgt_hour)

    return hgt_by_hour


def check_for_all_na(soundings_df: pandas.DataFrame, logger) -> bool:
    ''' Checks if the file consists entirely of the fill/missing data value of 9999.

        Args:
            @param soundings_df: The soundings dataframe to check.
        Returns:
            boolean: True if data consists solely of na (missing values).
    '''

    logger.info("")
    num_rows = soundings_df.shape[0]
    num_columns = soundings_df.shape[1]
    num_na = soundings_df.isnull().sum().sum()

    if num_na == num_rows * (num_columns - 2):
        return True
    else:
        return False


def check_list_for_all_nan(input_list: list) -> bool:
    '''
       Checks if a list consists entirely of nan values.

       Args:
       @param input_list: A list of values.

       Returns:
           True if all the values are nan, False otherwise.
    '''

    num_items = len(input_list)
    counter = 0
    for item in input_list:
        # Convert the float nan values to string.
        item_str = str(item)
        if item_str == 'nan':
            counter += 1
    if counter == num_items:
        return True
    else:
        return False


def get_sounding_hours(sounding_df: pd.DataFrame, config: dict) -> list:
    '''
       Return the sounding hours to plot: all the hours in the sounding data, or
       only the hours of interest in the configuration file.

       Args:
           sounding_df:  The dataframe containing the sounding data.
           config:  A dictionary representation of the settings and their values
                    in the configuration file.

       Returns:
           A list of the sounding hours to plot, as strings.
    '''
    if config['all_sounding_hours']:
        # Columns 0-1 are Field names and their units.
        return list(sounding_df.columns)[2:]

    # Convert integers into strings in the event that the user indicated
    # integers in the config file  instead of strings for the hours of interest.
    return [str(cur_time) for cur_time in config['sounding_hours_of_interest']]


def retrieve_hour_data(sounding_df: pd.DataFrame, cur_time: str, plevs: list,
                       file_only: str, logger: logging):
    '''
       Retrieve the data needed for the skew T plot of one sounding hour.

       Args:
           sounding_df:  The dataframe containing the sounding data.
           cur_time:  The sounding hour of interest.
           plevs:  The pressure levels from the input file.
           file_only:  The input file name, used in the log messages.
           logger:  A common logger

       Returns:
           A dictionary with the pressure, temperature, dew point, u-winds,
           v-winds and height lists, or None if the temperatures, relative
           humidities, u-winds or v-winds have no data for this hour.
    '''
    # Retrieve all the pressures
    all_pressure_levels = retrieve_pressures(sounding_df, cur_time, plevs)

    # Convert each pressure to an integer, removing the leading 0's
    pressure = convert_pressures_to_ints(all_pressure_levels)

    # Retrieve all the temperatures
    # The first pressure level corresponds to the 'SURF' in the original data file.
    temperature = retrieve_temperatures(sounding_df, cur_time, all_pressure_levels)
    if check_list_for_all_nan(temperature):
        logger.warning(f"No data for temperatures, cannot generate skew-T plot "
                       f"for time {cur_time} and {file_only}")
        return None

    # Retrieve all the relative humidities
    all_rh = retrieve_rh(sounding_df, cur_time, all_pressure_levels)
    if check_list_for_all_nan(all_rh):
        logger.warning(f"No data for relative humidities, cannot generate skew-T "
                       f"plot for time {cur_time} hour  and {file_only}")
        return None

    # Calculate the dew points
    dew_pt = calculate_dewpoint(all_rh, temperature, logger)

    # Wind barbs
    u_winds, v_winds = retrieve_winds(sounding_df, cur_time, all_pressure_levels, logger)

    if check_list_for_all_nan(u_winds):
        logger.warning(f"No data for the u-winds for  {cur_time} hour and "
                       f"{file_only}")
        return None

    if check_list_for_all_nan(v_winds):
        logger.warning(f"No data for the v-winds for  {cur_time} hour and "
                       f"{file_only}")
        return None

    # Retrieve the heights in meters
    height = retrieve_height(sounding_df, cur_time, all_pressure_levels)

    return {'pressure': pressure, 'temperature': temperature, 'dew_pt': dew_pt,
            'u_winds': u_winds, 'v_winds': v_winds, 'height': height}


def add_height_labels(skew: SkewT, hour_data: dict, config: dict) -> None:
    '''
       Label the heights at every decimate_barbs-th pressure level that is
       >= 100 hPa, either along the y2 axis or next to the temperature curve.

       Args:
           skew:  The SkewT plot.
           hour_data:  The data for this sounding hour, from retrieve_hour_data.
           config:  A dictionary representation of the settings and their values
                    in the configuration file.
    '''
    decimate = config['decimate_barbs']
    along_y2_axis = config['level_labels_along_y2-axis']
    for p, t, h in zip(hour_data['pressure'][::decimate],
                       hour_data['temperature'][::decimate],
                       hour_data['height'][::decimate]):
        # Masking to only plot wind barbs and pressures that are >= 100 hPa
        if p < 100:
            continue
        if along_y2_axis:
            # Axis transform to move to y2 axis
            skew.ax.text(1.08, p, round(h, 0),
                         transform=skew.ax.get_yaxis_transform(which='tick2'))
        else:
            skew.ax.text(t, p, round(h, 0))


def plot_hour(hour_data: dict, cur_time: str, title: str, config: dict,
              logger: logging) -> None:
    '''
       Draw the skew T diagram for one sounding hour on a new figure.

       Args:
           hour_data:  The data for this sounding hour, from retrieve_hour_data.
           cur_time:  The sounding hour of interest.
           title:  The plot title.
           config:  A dictionary representation of the settings and their values
                    in the configuration file.
           logger:  A common logger
    '''
    pressure = hour_data['pressure']

    # Generate plot
    fig = plt.figure(figsize=(config['figure_size_width'], config['figure_size_height']))
    skew = SkewT(fig)

    skew.plot(
        pressure, hour_data['temperature'], linewidth=config['temp_line_thickness'],
        linestyle=config['temp_line_style'], color=config['temp_line_color']
        )
    logger.info(f"Generate the dew point line for  {cur_time} hour")
    skew.plot(pressure, hour_data['dew_pt'], linewidth=config['dewpt_line_thickness'],
              linestyle=config['dewpt_line_style'], color=config['dewpt_line_color'])

    # Adiabat and mixing lines.
    if config['display_dry_adiabats']:
        logger.info("Adding dry adiabat lines.")
        skew.plot_dry_adiabats()
    if config['display_moist_adiabats']:
        logger.info("Adding moist adiabat lines.")
        skew.plot_moist_adiabats()
    if config['display_mixing_lines']:
        logger.info("Adding mixing lines.")
        skew.plot_mixing_lines()

    # Wind barbs
    # Resampling the windbarbs by getting the decimate_barbs value.
    # Sample only every nth wind barb.  If decimate = 1, no resampling
    # will be performed and the original number of available windbarbs will
    # be plotted.
    decimate = config['decimate_barbs']
    if config['display_windbarbs']:
        logger.info("Adding wind barbs.")
        skew.plot_barbs(pressure[::decimate], hour_data['u_winds'][::decimate],
                        hour_data['v_winds'][::decimate])

    # Add height labels
    add_height_labels(skew, hour_data, config)

    # Focus in on curves to eliminate "white space" in plot.
    if config['set_x_axis_limits']:
        skew.ax.set_xlim(config['x_axis_min'], config['x_axis_max'])

    plt.title(title)


def save_plot(input_file: str, cur_time: str, config: dict) -> None:
    '''
       Save the current figure in the output directory, using the input file
       name with the sounding hour appended and a '.png' extension, then close
       all figures.

       Args:
           input_file:  The input file of interest.
           cur_time:  The sounding hour of interest.
           config:  A dictionary representation of the settings and their values
                    in the configuration file.
    '''
    output_dir = config['output_directory']
    os.makedirs(output_dir, exist_ok=True)
    full_filename_only, _ = os.path.splitext(input_file)
    filename_only = os.path.basename(full_filename_only)
    renamed = filename_only + "_" + cur_time + "_hr.png"
    plot_file = os.path.join(output_dir, renamed)

    plt.savefig(plot_file)
    # Close any open figures to prevent having too many open figures.
    plt.close('all')


def create_skew_t(input_file: str, config: dict, logger: logging) -> None:
    '''

      Create a skew T diagram from the TC Diag output. Check for a file that is
      entirely comprised of empty/fill values and for any sounding hours that result in
      no data for temperature, winds, or relative humidity.

      Args:
          input_file: The input file of interest.  Generate skew T plots for
                      all the sounding hours of interest (or all hours), as
                      indicated in the configuration file.
          config:  A dictionary representation of the settings and their values
                   in the configuration file.
          logger:  A common logger

     Return:
           None, generate plots as png files in the specified output file directory.
    '''
    file_only = os.path.basename(input_file)
    logger.info(f" Creating skew T plots for input file {file_only} ")

    # Check for zero-sized file and log empty file and return to continue to the next
    # file in the input directory.
    if os.stat(input_file).st_size == 0:
        logger.warning(f"EMPTY FILE, NO CONTENT in {file_only}. NO PLOT "
                       f"GENERATED.")
        return

    # Skip a file without the expected sections, so the remaining input files are
    # still plotted.
    try:
        sounding_df, plevs = extract_sounding_data(input_file)
    except ValueError as err:
        logger.warning(f"{err}. NO PLOT GENERATED.")
        return

    # Check if sounding data consists entirely of na-values.
    all_na = check_for_all_na(sounding_df, logger)
    if all_na:
        logger.warning(f"NO DATA to plot for {file_only}. NO PLOT GENERATED.")
        return

    date_ymdh, basin_storm = retrieve_date_and_basin(input_file)

    # For each hour of available sounding data (or only the hours of interest
    # in the configuration file), generate a skew T plot.
    for cur_time in get_sounding_hours(sounding_df, config):
        logger.info(f"Creating plot for the {cur_time} hour sounding.")

        hour_data = retrieve_hour_data(sounding_df, cur_time, plevs, file_only, logger)
        if hour_data is None:
            continue

        title = "Skew T for " + date_ymdh + " " + basin_storm + " hour: " + str(cur_time)
        plot_hour(hour_data, cur_time, title, config, logger)

        # Save the plots/figures in the output directory specified in the config
        # file.
        save_plot(input_file, cur_time, config)
        logger.info(f"Finished generating plots for {cur_time} hr in {file_only}")

    return


def main(config_filename=None):
    '''
       Entry point for generating a skewT logP diagram from the command line.

       Args:

       Returns:

    '''
    config = util.get_params(config_filename)

    # Set up the logging.
    start = datetime.now()
    log_dir = config['log_directory']
    log_file = config['log_filename']
    log_level = config['log_level']
    log_full_path = os.path.join(log_dir, log_file)
    logger = util.get_common_logger( log_level, log_full_path)

    try:
        os.makedirs(log_dir, exist_ok=True)
    except FileExistsError:
        # If directory already exists, this is OK.  Continue.
        pass

    # Get the list of input files to visualize.
    input_dir = config['input_directory']
    file_ext = config['input_file_extension']
    logger.info("Skew-T log-P plotting")
    files_of_interest = []

    # Walk directories and files in sorted order so the input files are
    # processed (and logged) in the same order on every platform/filesystem.
    # Inputs with the same file name in different subdirectories write the
    # same plot file names, so the order also decides which of those is kept.
    for root, dirs, files in os.walk(input_dir):
        dirs.sort()
        for item in sorted(files):
            if item.endswith(file_ext):
                files_of_interest.append(os.path.join(root, item))
    # Create skew T diagrams for each input file.
    for file_of_interest in files_of_interest:
        logger.info(f"Creating a skew T diagram for {file_of_interest}")
        create_skew_t(file_of_interest, config, logger)

    total_time = datetime.now() - start
    logger.info(f"All skew T- log P plotting completed in {total_time} seconds ")

if __name__ == "__main__":
    main()
