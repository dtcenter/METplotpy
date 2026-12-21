*****************************
METplotpy Release Information
*****************************

When applicable, release notes are followed by the GitHub issue number which
describes the bugfix, enhancement, or new feature:
`METplotpy GitHub issues. <https://github.com/dtcenter/METplotpy/issues>`_

METplotpy Version 13.0.0-rc3 release notes (20261221)
=====================================================

.. dropdown:: New Plots

   * None

.. dropdown:: Enhancements

   * None

.. dropdown:: Bugfixes

   * **Scorecard cannot read .stat files that are not in date directories, and shows the wrong date range** (`#621 <https://github.com/dtcenter/METplotpy/issues/621>`_)

.. dropdown:: Documentation

   * None

.. dropdown:: Repository, build, and test

   * None


METplotpy Version 13.0.0-rc2 release notes (20261210)
=====================================================

.. dropdown:: New Plots

   * None

.. dropdown:: Enhancements

   * None

.. dropdown:: Bugfixes

   * Bugfix: Spread/skill Python plot is broken; the fix is in METcalcpy (`#594 <https://github.com/dtcenter/METplotpy/issues/594>`_, `dtcenter/METcalcpy#501 <https://github.com/dtcenter/METcalcpy/issues/501>`_)
   * Bugfix: Make skew-T input file order deterministic so sounding_data.dat is the same on every runner (`#603 <https://github.com/dtcenter/METplotpy/issues/603>`_)

.. dropdown:: Documentation

   * Documentation: Remove package versions in User's Guide Installation (`#412 <https://github.com/dtcenter/METplotpy/issues/412>`_)

.. dropdown:: Repository, build, and test

   * Install dependencies on pip install, remove test tools from runtime requirements, and fix requires-python (`#593 <https://github.com/dtcenter/METplotpy/issues/593>`_)
   * Update the Read the Docs build image from ubuntu-22.04 to ubuntu-24.04 (`dtcenter/METplus#3262 <https://github.com/dtcenter/METplus/issues/3262>`_)


METplotpy Version 13.0.0-rc1 release notes (20261113)
=====================================================

.. dropdown:: New Plots

   * **Create Python-based scorecard** (`#567 <https://github.com/dtcenter/METplotpy/issues/567>`_)
   * **Enhance METplotpy to plot NetCDF output from MODE to replace MET's deprecated plot_mode_field utility** (`#560 <https://github.com/dtcenter/METplotpy/issues/560>`_)

.. dropdown:: Enhancements

   * None

.. dropdown:: Bugfixes

   * None

.. dropdown:: Documentation

   * Enhance the documentation by correcting broken links and typos (`#584 <https://github.com/dtcenter/METplotpy/issues/584>`_)

.. dropdown:: Repository, build, and test

   * Clean up plots after plotly to matplotlib transition (`#577 <https://github.com/dtcenter/METplotpy/issues/577>`_)
   * Update the modulefiles (`#582 <https://github.com/dtcenter/METplotpy/issues/582>`_)
   * Remove unused dependencies and resolve pandas 3.1 and Matplotlib deprecation warnings (`#591 <https://github.com/dtcenter/METplotpy/issues/591>`_)


METplotpy Version 13.0.0-beta2 release notes (20260507)
=======================================================

.. dropdown:: New Plots

   * None

.. dropdown:: Enhancements

   * **Remove plotly dependency** (`#555 <https://github.com/dtcenter/METplotpy/issues/555>`_)
   * Remove plotly: Create copy of base/common functionality using matplotlib  (`#556 <https://github.com/dtcenter/METplotpy/issues/556>`_)
   * Remove scikit-image package from nco_requirements.txt and requirements.txt  (`#565 <https://github.com/dtcenter/METplotpy/issues/565>`_)
   * Remove plotly: Update bar, box, and histogram plot (`#558 <https://github.com/dtcenter/METplotpy/issues/558>`_)
   * Remove plotly: Update ROC diagram, Reliability diagram, and ens_ss plots  (`#569 <https://github.com/dtcenter/METplotpy/issues/569>`_)
   * Remove plotly: Update contour plot  (`#572 <https://github.com/dtcenter/METplotpy/issues/572>`_)
   * Remove plotly: Wind Rose, MPR, Hovmoeller, TCMPR, 2D Histogram  (`#574 <https://github.com/dtcenter/METplotpy/pull/574>`_)
   * Remove plotly: Update line, eclv, equivalence testing bounds, and revision series (`#557 <https://github.com/dtcenter/METplotpy/issues/557>`_)

.. dropdown:: Bugfixes

   * None

.. dropdown:: Documentation

   * None

.. dropdown:: Repository, build, and test

   * None


METplotpy Version 13.0.0-beta1 release notes (20260205)
=======================================================

.. dropdown:: New Plots

   None

.. dropdown:: Enhancements

   * None

.. dropdown:: Bugfixes

   * Use the METviewer data output directory when the points path is not defined in the yaml config file created by METviewer (`#552 <https://github.com/dtcenter/METplotpy/issues/552>`_)
   * WindRose plot shows incorrect legend when max wind speed is less than requested (`#547 <https://github.com/dtcenter/METplotpy/issues/547>`_)

.. dropdown:: Documentation

   * None

.. dropdown:: Repository, build, and test

   * None


METplotpy Upgrade Instructions
==============================

This section summarizes and highlights important changes to METplotpy since version 3.1.0, including:

.. note::
  
   Plots that originally utilized the Python Plotly plotting package are now using Matplotlib. As a result, all plots in this repository utilize Matplotlib.  This removes the dependency on Chrome by the kaleido module in Plotly. The kaleido/Chrome dependency required run-time downloading of Chrome and also broke existing functionality.   

   The version numbering for METplotpy has been updated to 13.0.0 to provide consistency and clarity with all METplus components.  View the requirements.txt/nco_requirements.txt file at the top level of the repository for version numbers for the corresponding third-party packages.
