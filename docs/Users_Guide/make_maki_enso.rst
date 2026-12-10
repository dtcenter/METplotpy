***************
MaKE MaKI Plots
***************

Description
===========

The **plot_mjo_enso_indices.py** code (found in the METplotpy repository)
supports the generation of the ENSO MaKE MaKI calculation and plotting.
These indices are calculated by **compute_mjo_enso.py** in the METcalcpy
repository. These modules are used as part of METplus use cases.


Run from the Command Line
=========================

There are `METplus use cases
<https://metplus.readthedocs.io/en/latest/generated/model_applications/index.html#subseasonal-to-seasonal>`_
which illustrate how to generate the MaKE MaKI plot:

* To generate a MaKE MaKI plot, follow the instructions in the METplus User's Guide on the `UserScript_obsCFSR_obsOnly_MJO_ENSO <https://metplus.readthedocs.io/en/latest/generated/model_applications/s2s_mjo/UserScript_obsCFSR_obsOnly_MJO_ENSO.html>`__ use case.


Instructions for obtaining sample data and all necessary configuration files
are indicated in the use cases. The use cases invoke the necessary
modules from the METplotpy and METcalcpy repositories.  


Required Packages:
==================

The Python packages required by METplotpy, and their minimum versions,
are listed in the **requirements.txt** file at the top level of the
repository. Refer to :numref:`python_req` for these
packages and for installation instructions.

The plotting code, **plot_mjo_enso_indices.py**, only uses packages listed in
**requirements.txt**, so no additional packages are listed for this plot.
METcalcpy is not needed to make the plot, but it is needed to run the
METplus use case, which calls **compute_mjo_enso.py** in METcalcpy to
calculate the MaKE and MaKI indices (see :numref:`METcalcpy_conda`).
