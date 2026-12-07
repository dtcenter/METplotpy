import pytest

import os

from metplotpy.plots.skew_t import skew_t as skew_t

@pytest.mark.skip(reason="Disabled until dtcenter/METplotpy#603 makes the skew-T "
                         "input file order deterministic; re-enable with that fix")
def test_skew_t(module_setup_env):
    expected_times = {
        '2023010100': range(0, 61, 6),
        '2023010106': range(0, 49, 6),
    }
    expected_files = []
    for init, leads in expected_times.items():
        for lead in leads:
            expected_files.append(f'ssh052023_avno_doper_{init}_diag_{lead}_hr.png')

    custom_config_filename = os.path.join(os.environ['TEST_DIR'], "test_skew_t.yaml")
    skew_t.main(custom_config_filename)

    # Verify that files for the ssh052023 data exists for
    # the 0, 6, 12, 18, 24, 30, 42, 48, 54, and 60 hour data.
    # Some of these data files have incomplete data so check for the expected hour plots.

    file_ext = '.png'
    files_of_interest = []
    for root, _, files in os.walk(os.environ['TEST_OUTPUT']):
        for item in files:
            if item.endswith(file_ext):
                full_file = os.path.join(root, item)
                base_file = os.path.basename(full_file)
                files_of_interest.append(base_file)

    assert len(expected_files) == len(files_of_interest)
    for expected_file in expected_files:
        assert expected_file in files_of_interest

    # the sounding data is parsed in memory, so no scratch file is left in the
    # output directory (dtcenter/METplotpy#603)
    assert not os.path.exists(os.path.join(os.environ['TEST_OUTPUT'], 'sounding_data.dat'))


def test_skew_t_input_file_order(tmp_path, monkeypatch):
    """Input files are processed in sorted order, whatever order os.walk lists
    them in (dtcenter/METplotpy#603), so the run is the same on every
    platform/filesystem.
    """
    # input tree with names created out of order, a subdirectory and a
    # file without the input extension, which must be ignored
    input_dir = tmp_path / "input"
    for name in ["b_2023010106_diag.dat", "a_2023010100_diag.dat", "notes.txt",
                 "z_dir/z2_diag.dat", "z_dir/z1_diag.dat",
                 "m_dir/m2_diag.dat", "m_dir/m1_diag.dat"]:
        path = input_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")

    config_file = tmp_path / "skew_t.yaml"
    config_file.write_text(
        f"input_directory: '{input_dir}'\n"
        "input_file_extension: '.dat'\n"
        f"log_directory: '{tmp_path / 'logs'}'\n"
        "log_filename: 'skew_t.log'\n"
        "log_level: 'INFO'\n"
    )

    # simulate a filesystem that lists directories and files in reverse order
    real_walk = os.walk

    def reversed_walk(top, *args, **kwargs):
        for root, dirs, files in real_walk(top, *args, **kwargs):
            dirs.sort(reverse=True)
            files.sort(reverse=True)
            yield root, dirs, files

    monkeypatch.setattr(skew_t.os, "walk", reversed_walk)

    # record the order of the inputs instead of creating the plots
    processed = []
    monkeypatch.setattr(skew_t, "create_skew_t",
                        lambda input_file, config, logger: processed.append(input_file))

    skew_t.main(str(config_file))

    expected = [str(input_dir / name) for name in [
        "a_2023010100_diag.dat", "b_2023010106_diag.dat",
        "m_dir/m1_diag.dat", "m_dir/m2_diag.dat",
        "z_dir/z1_diag.dat", "z_dir/z2_diag.dat"]]
    assert processed == expected


VALID_INPUT = os.path.join(os.path.dirname(__file__), "data", "2023", "sh052023",
                           "ssh052023_avno_doper_2023010100_diag.dat")


def _without_markers(change):
    """Return the lines of a valid input file with its SOUNDING DATA and/or
    CUSTOM DATA header lines removed or swapped."""
    with open(VALID_INPUT) as infile:
        lines = infile.readlines()
    sounding = next(i for i, line in enumerate(lines) if 'SOUNDING' in line.split())
    custom = next(i for i, line in enumerate(lines) if 'CUSTOM' in line.split())
    if change == "no_sounding":
        del lines[sounding]
    elif change == "no_custom":
        del lines[custom]
    elif change == "custom_first":
        lines[sounding], lines[custom] = lines[custom], lines[sounding]
    return lines


@pytest.mark.parametrize("change", ["no_sounding", "no_custom", "custom_first"])
def test_extract_sounding_data_without_markers(tmp_path, change):
    """A file without a SOUNDING DATA section followed by a CUSTOM DATA section
    raises a ValueError instead of an UnboundLocalError."""
    bad_file = tmp_path / "bad_diag.dat"
    bad_file.write_text("".join(_without_markers(change)))
    with pytest.raises(ValueError, match="bad_diag.dat"):
        skew_t.extract_sounding_data(str(bad_file))


def test_skew_t_skips_file_without_markers(tmp_path, caplog):
    """An input file without the SOUNDING DATA section is skipped with a
    warning, and the other input files are still plotted."""
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    # sorted first, so it is processed before the valid file
    (input_dir / "a_bad_diag.dat").write_text("".join(_without_markers("no_sounding")))
    with open(VALID_INPUT) as infile:
        (input_dir / os.path.basename(VALID_INPUT)).write_text(infile.read())

    # use the test configuration with the input, output and log paths changed
    output_dir = tmp_path / "output"
    config_lines = []
    with open(os.path.join(os.path.dirname(__file__), "test_skew_t.yaml")) as infile:
        for line in infile:
            if line.startswith("input_directory:"):
                line = f"input_directory: '{input_dir}'\n"
            elif line.startswith("output_directory:"):
                line = f"output_directory: '{output_dir}'\n"
            elif line.startswith("log_directory:"):
                line = f"log_directory: '{tmp_path / 'logs'}'\n"
            config_lines.append(line)
    config_file = tmp_path / "skew_t.yaml"
    config_file.write_text("".join(config_lines))

    skew_t.main(str(config_file))

    assert "a_bad_diag.dat. NO PLOT GENERATED." in caplog.text
    plots = sorted(os.listdir(output_dir))
    assert not any(plot.startswith("a_bad_diag") for plot in plots)
    expected = sorted(f"ssh052023_avno_doper_2023010100_diag_{lead}_hr.png"
                      for lead in range(0, 61, 6))
    assert plots == expected
