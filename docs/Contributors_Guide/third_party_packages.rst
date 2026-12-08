***************************************************************
Add Additional Third-Party Packages to the GitHub Actions tests
***************************************************************

If necessary, add any new packages, with their minimum version, to the
**requirements.txt** file (if new packages are used by plots in the METplotpy/metplotpy/plots directory, then include these in the
**nco_requirements.txt**
file) in the top level GitHub directory. Do not list package versions in the
METplotpy User's Guide. The
`Python Requirements
<https://metplus.readthedocs.io/projects/metplotpy/en/latest/Users_Guide/installation.html#python-requirements>`_
section includes **requirements.txt** directly, and the plot pages refer to
that section. If a plot needs a package that is not in **requirements.txt**,
list the package name (without a version) in that plot's
**Required Packages** section.

