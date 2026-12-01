import pytest

import os

from metplotpy.plots.skew_t import skew_t as skew_t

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


@pytest.mark.parametrize("reverse_walk", [False, True])
def test_skew_t_input_file_order(tmp_path, monkeypatch, reverse_walk):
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

    if reverse_walk:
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
