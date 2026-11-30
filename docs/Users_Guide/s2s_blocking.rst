*****************
S2S Blocking Plot
*****************

Description
===========


The **CBL_plot.py** is plotting only a portion of the original **CBL.py**
script created by Doug Miller at the University of Illinois.

For more background on this plot, please refer to the `METplus use case
documentation <https://metplus.readthedocs.io/en/latest/generated/model_applications/s2s_mid_lat/UserScript_fcstGFS_obsERA_Blocking.html>`_.


Required Packages
=================

The Python packages required by METplotpy, and their minimum versions,
are listed in the **requirements.txt** file at the top level of the
repository. Refer to the :numref:`python_req` section for these
packages and for installation instructions.

This plot also requires the following additional packages:

* metcalcpy (see :numref:`METcalcpy_conda`)
* psutil


How to Use
==========

Import CBL_plot into the script:

.. code-block:: ini
   
   import CBL_plot as cblp

Generate the following as numpy arrays in the code
(except month_str and output_plotname):

* **lons**:  A numpy array of the longitude values under consideration.

* **lats**:  A numpy array of the latitude values under consideration.

* **mmstd**:  A numpy array of the mean weight heights.

* **mean_cbl**:  A numpy array of the mean CBL values that correspond
  to the lons.

* **month_str**:  Indicates the months comprising this plot.
  (ex. DJF for December, January, February.)

* **output_plotname**:  The full path and filename of the output plot file.
  Two versions are written, **.pdf** and **.png** files.


Invoke the plotting function

.. code-block:: ini

  cblp.create_cbl_plot (lons, lats, mean_cbl, mmstd, month_str, output_plotname)


A **.pdf** and **.png** version of the CBL contour world map plot are
generated as output, based on what was specified (path and name) in the
**output_plotname**.

