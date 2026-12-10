*********
MJO Plots
*********

Description
===========

The **compute_mjo_indices.py** code (found in the METcalcpy repository, in metcalcpy/contributed/rmm_omi)
supports the generation of RMM (Real-time Multivariate MJO),
OMI (OLR based MJO Index), and phase diagrams from MJO
(Madden-Julian Oscillation) indices.
These indices are calculated by **compute_mjo_indices.py** in the METcalcpy
repository. These modules are used as part of METplus use cases
on generating these three diagrams.


Run from the Command Line
=========================

There are `METplus use cases
<https://metplus.readthedocs.io/en/latest/generated/model_applications/index.html#subseasonal-to-seasonal>`_
which illustrate how to generate RMM and OMI plots:

* To generate an RMM diagram, follow the instructions:
  `Make a Phase Diagram plot from input RMM or OMI
  <https://metplus.readthedocs.io/en/latest/generated/model_applications/s2s_mjo/UserScript_obsERA_obsOnly_PhaseDiagram.html#sphx-glr-generated-model-applications-s2s-mjo-userscript-obsera-obsonly-phasediagram-py>`_.

* To generate an OMI diagram, follow the instructions:
  `Make OMI plot from calculated MJO Indices
  <https://metplus.readthedocs.io/en/latest/generated/model_applications/s2s_mjo/UserScript_obsERA_obsOnly_OMI.html#sphx-glr-generated-model-applications-s2s-mjo-userscript-obsera-obsonly-omi-py>`_.

Instructions for obtaining sample data and all necessary configuration files
are indicated in the use cases. The use cases invoke the necessary
modules from the METplotpy and METcalcpy repositories.  


Required Packages:
==================

The Python packages required by METplotpy, and their minimum versions,
are listed in the **requirements.txt** file at the top level of the
repository. Refer to :numref:`python_req` for these
packages and for installation instructions.

The plotting code, **plot_mjo_indices.py**, only uses packages listed in
**requirements.txt**, so no additional packages are listed for these plots.
METcalcpy is not needed to make the plots, but it is needed to run the
METplus use cases, which call **compute_mjo_indices.py** in METcalcpy to
calculate the MJO indices (see :numref:`METcalcpy_conda`).
