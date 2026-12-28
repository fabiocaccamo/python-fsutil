import pytest

import fsutil


@pytest.mark.parametrize(
    "size_bytes, expected_output",
    [
        (1023, "1023 bytes"),
        (1024, "1 KB"),
        (1048063, "1023 KB"),
        (1048064, "1.00 MB"),
        (1048575, "1.00 MB"),
        (1073217536, "1023.50 MB"),
        (1073741823, "1.00 GB"),
        (1099511627775, "1.00 TB"),
        (1048576, "1.00 MB"),
        (1572864, "1.50 MB"),
        (1073741824, "1.00 GB"),
        (1879048192, "1.75 GB"),
        (1099511627776, "1.00 TB"),
        (2**80, "1.00 YB"),
        (2**90, "1024.00 YB"),
        (2**100, "1048576.00 YB"),
    ],
)
def test_convert_size_bytes_to_string(size_bytes, expected_output):
    assert fsutil.convert_size_bytes_to_string(size_bytes) == expected_output


@pytest.mark.parametrize(
    "size_string, expected_output",
    [
        ("1023 bytes", "1023 bytes"),
        ("1 KB", "1 KB"),
        ("1.00 MB", "1.00 MB"),
        ("1.25 MB", "1.25 MB"),
        ("2.50 MB", "2.50 MB"),
        ("1.00 GB", "1.00 GB"),
        ("1.09 GB", "1.09 GB"),
        ("1.99 GB", "1.99 GB"),
        ("1.00 TB", "1.00 TB"),
    ],
)
def test_convert_size_bytes_to_string_and_convert_size_string_to_bytes(
    size_string, expected_output
):
    assert (
        fsutil.convert_size_bytes_to_string(
            fsutil.convert_size_string_to_bytes(size_string)
        )
        == expected_output
    )


@pytest.mark.parametrize(
    "size_string, expected_output",
    [
        ("1 KB", 1024),
        ("1.00 MB", 1048576),
        ("1.00 GB", 1073741824),
        ("1.00 TB", 1099511627776),
        ("1.00 YB", 2**80),
        ("1024.00 YB", 2**90),
        ("1048576.00 YB", 2**100),
    ],
)
def test_convert_size_string_to_bytes(size_string, expected_output):
    assert fsutil.convert_size_string_to_bytes(size_string) == expected_output


@pytest.mark.parametrize("size_string", ["1  KB", "1   KB", "1\tKB", " 1 KB\n"])
def test_convert_size_string_to_bytes_with_whitespace(size_string):
    assert fsutil.convert_size_string_to_bytes(size_string) == 1024


@pytest.mark.parametrize(
    "size_string, expected_output",
    [
        ("1KB", 1024),
        ("1.5MB", 1572864),
        ("1EB", 2**60),
        ("1e3 KB", 1024000),
        ("1 KB extra", 1024),
    ],
)
def test_convert_size_string_to_bytes_with_loose_format(size_string, expected_output):
    assert fsutil.convert_size_string_to_bytes(size_string) == expected_output


@pytest.mark.parametrize("size_string", ["", "1", "1 XB", "one KB", "1 2 KB", "1 KBps"])
def test_convert_size_string_to_bytes_with_invalid_size_string(size_string):
    with pytest.raises(ValueError):
        fsutil.convert_size_string_to_bytes(size_string)


@pytest.mark.parametrize(
    "size_bytes, expected_output",
    [
        (1023, 1023),
        (1024, 1024),
        (1048576, 1048576),
        (1310720, 1310720),
        (2621440, 2621440),
        (1073741824, 1073741824),
        (1170378588, 1170378588),
        (2136746229, 2136746229),
        (1099511627776, 1099511627776),
        (2**80, 2**80),
        (2**90, 2**90),
        (2**100, 2**100),
    ],
)
def test_convert_size_string_to_bytes_and_convert_size_bytes_to_string(
    size_bytes, expected_output
):
    assert (
        fsutil.convert_size_string_to_bytes(
            fsutil.convert_size_bytes_to_string(size_bytes)
        )
        == expected_output
    )


if __name__ == "__main__":
    pytest.main()
