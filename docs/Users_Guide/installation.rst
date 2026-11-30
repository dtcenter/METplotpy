************
Installation
************

Installation guide for METplotpy
================================

METplotpy is written entirely in Python and uses YAML configuration files
and relies on the METcalcpy package.

.. _python_req:

Python Requirements
-------------------

METplotpy requires **Python 3.12** or later.

The third-party Python packages that METplotpy requires are listed in the
**requirements.txt** file at the top level of the repository. The version
numbers indicate the *minimum* version of each package. The list below is
included directly from that file, so it is always up to date:

.. literalinclude:: ../../requirements.txt

The **nco_requirements.txt** file, also at the top level of the repository,
lists the packages for NCO (NOAA Central Operations) installations.

Some plots require additional packages that are not in **requirements.txt**.
These are listed in the **Required Packages** section of each plot's
documentation.

Install the required packages with either conda or pip, from the top level
of the METplotpy repository:

**conda** (use the conda-forge channel):

.. code-block:: ini

  conda install -c conda-forge --file requirements.txt

**pip**:

.. code-block:: ini

  pip install -r requirements.txt

Some packages have different names under pip and conda.
If an additional package cannot be found under the name given in the
documentation, search for it on `conda-forge <https://conda-forge.org/packages/>`_
or `PyPI <https://pypi.org/>`_.


Retrieve METplotpy Code
-----------------------

The METplotpy source code can be retrieved using the web browser. Begin by entering
https://github.com/dtcenter/METplotpy in
the web browser's navigation bar.  On the right-hand side of the web page for the METplotpy repository, click on
the `Releases` link.  This leads to a page where all available releases are available.  The latest release will be
located at the top of the page.  Scroll to the release of interest and below its title is an `Assets` link in small
text.  Click on the inverted triangle to the left of the `Assets` text to access the menu. To download the source code,
click on either the zip or tar.gz version of the source code and save it to a directory where the METplotpy source code
will reside (e.g., /home/someuser/).

Install METplotpy in a conda environment
----------------------------------------

**[Optional]**

METplotpy can be installed into a conda environment. First navigate to the
base directory, then run the following commands.

.. code-block:: ini

  $ conda create -n "metplotpy" python=3.12 pip
  $ conda activate metplotpy
  (metplotpy)$ conda install -c conda-forge --file requirements.txt
  (metplotpy)$ pip install -e .

The third command installs the packages listed in **requirements.txt**
(see :numref:`python_req`). The last command installs METplotpy itself into
the conda environment. It does **not** install the packages in
**requirements.txt**, so install those first. To use pip instead of conda for
the required packages, replace the third command with:

.. code-block:: ini

  (metplotpy)$ pip install -r requirements.txt

.. _METcalcpy_conda:

Install METcalcpy in the Conda Environment
------------------------------------------

This is the recommended method for installation.

Clone the `METcalcpy repository from GitHub
<https://github.com/dtcenter/METcalcpy>`_.

From within the *active* conda environment, change directories
to the METcalcpy directory. This is the directory where the 
METcalcpy repository was cloned. In this directory, 
find the **setup.py** script.

From the command line run:

.. code-block:: ini

  pip install -e .

Do NOT forget the ending period **'.'**  This indicates the **setup.py**
is being used in the current working directory.
 
The *-e* option allows this installation to be editable, which is useful if
the *METcalcpy/metcalcpy* source code needs updating. Using the *-e* option
will avoid the need to reinstall if any changes are made to the METcalcpy
code.

Setting up the PYTHONPATH
-------------------------

This is a workaround for users who cannot or do not have permission to
create conda environments.

*$METCALCPY_SOURCE* is the path of the downloaded/cloned METcalcpy code. *$METPLOTPY_SOURCE* is the path of the
downloaded/cloned METplotpy code.

**Command for csh:** 

.. code-block:: ini

  setenv PYTHONPATH $METCALCPY_SOURCE/METcalcpy:$METCALCPY_SOURCE/METcalcpy/util:$METPLOTPY_SOURCE/METplotpy${PYTHONPATH}

**Command for bash:**

.. code-block:: ini

  export PYTHONPATH=\
  $METCALCPY_SOURCE/METcalcpy:$METCALCPY_SOURCE/METcalcpy/util:$METPLOTPY_SOURCE/METplotpy${PYTHONPATH}

Overview of Plots
-----------------

The plots in the METplotpy repository reside under one of two directories:
*METplotpy/metplotpy/contributed* or
*METplotpy/metplotpy/plots*.

The plots under the *METplotpy/metplotpy/contributed* directory correspond
to plots that were either created prior to the creation of the METplotpy
repository, and/or developed outside of the DTC.

The plots that reside in the *METplotpy/metplotpy/plots* directory were
developed by the DTC and were primarily created to replace the R script
implementation of plotting done in METviewer.  These plots are written
using Matplotlib.  The plots in the contributed directory may require
additional third-party Python packages beyond those listed in the
:numref:`python_req` section.  These are listed in the
**Required Packages** section of each plot's documentation.
