import os
import sys
import threading
from pathlib import Path
from unittest.mock import patch

import pytest

import fsutil


def test_clean_dir_only_dirs(temp_path):
    fsutil.create_dir(temp_path("x/y/z/a"))
    fsutil.create_dir(temp_path("x/y/z/b"))
    fsutil.create_dir(temp_path("x/y/z/c"))
    fsutil.create_dir(temp_path("x/y/z/d"))
    fsutil.create_dir(temp_path("x/y/z/e"))
    fsutil.create_file(temp_path("x/y/z/b/f.txt"), content="hello world")
    fsutil.create_file(temp_path("x/y/z/d/f.txt"), content="hello world")
    fsutil.clean_dir(temp_path("x/y"), dirs=False, files=True)
    assert fsutil.exists(temp_path("x/y/z/a"))
    assert fsutil.exists(temp_path("x/y/z/b"))
    assert fsutil.exists(temp_path("x/y/z/c"))
    assert fsutil.exists(temp_path("x/y/z/d"))
    assert fsutil.exists(temp_path("x/y/z/e"))
    fsutil.clean_dir(temp_path("x/y"), dirs=True, files=True)
    assert not fsutil.exists(temp_path("x/y/z/a"))
    assert fsutil.exists(temp_path("x/y/z/b"))
    assert not fsutil.exists(temp_path("x/y/z/c"))
    assert fsutil.exists(temp_path("x/y/z/d"))
    assert not fsutil.exists(temp_path("x/y/z/e"))


def test_clean_dir_only_files(temp_path):
    fsutil.create_file(temp_path("a/b/c/f1.txt"), content="hello world")
    fsutil.create_file(temp_path("a/b/c/f2.txt"))
    fsutil.create_file(temp_path("a/b/c/f3.txt"), content="hello world")
    fsutil.create_file(temp_path("a/b/c/f4.txt"))
    fsutil.create_file(temp_path("a/b/c/f5.txt"), content="hello world")
    fsutil.clean_dir(temp_path("a"), dirs=False, files=False)
    assert fsutil.exists(temp_path("a/b/c/f1.txt"))
    assert fsutil.exists(temp_path("a/b/c/f2.txt"))
    assert fsutil.exists(temp_path("a/b/c/f3.txt"))
    assert fsutil.exists(temp_path("a/b/c/f4.txt"))
    assert fsutil.exists(temp_path("a/b/c/f5.txt"))
    fsutil.clean_dir(temp_path("a"), dirs=False, files=True)
    assert fsutil.exists(temp_path("a/b/c/f1.txt"))
    assert not fsutil.exists(temp_path("a/b/c/f2.txt"))
    assert fsutil.exists(temp_path("a/b/c/f3.txt"))
    assert not fsutil.exists(temp_path("a/b/c/f4.txt"))
    assert fsutil.exists(temp_path("a/b/c/f5.txt"))


def test_clean_dir_dirs_and_files(temp_path):
    fsutil.create_file(temp_path("a/b/c/f1.txt"))
    fsutil.create_file(temp_path("a/b/c/f2.txt"))
    fsutil.create_file(temp_path("a/b/c/f3.txt"))
    fsutil.create_file(temp_path("a/b/c/d/f4.txt"))
    fsutil.create_file(temp_path("a/b/c/d/f5.txt"))
    fsutil.clean_dir(temp_path("a"), dirs=True, files=True)
    assert not fsutil.exists(temp_path("a/b/c/d/f5.txt"))
    assert not fsutil.exists(temp_path("a/b/c/d/f4.txt"))
    assert not fsutil.exists(temp_path("a/b/c/f3.txt"))
    assert not fsutil.exists(temp_path("a/b/c/f2.txt"))
    assert not fsutil.exists(temp_path("a/b/c/f1.txt"))
    assert not fsutil.exists(temp_path("a/b/c"))
    assert not fsutil.exists(temp_path("a/b"))
    assert fsutil.exists(temp_path("a"))


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
def test_clean_dir_with_dangling_symlink(temp_path):
    fsutil.create_file(temp_path("a/b/c/f1.txt"))
    os.symlink(temp_path("a/b/missing.txt"), temp_path("a/b/c/dangling.txt"))
    fsutil.clean_dir(temp_path("a"), dirs=True, files=True)
    assert not fsutil.exists(temp_path("a/b/c/f1.txt"))
    assert os.path.islink(temp_path("a/b/c/dangling.txt"))


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
def test_clean_dir_only_dirs_with_dangling_symlink(temp_path):
    fsutil.create_dir(temp_path("a/b/c"))
    fsutil.create_dir(temp_path("a/b/d"))
    os.symlink(temp_path("a/b/missing.txt"), temp_path("a/b/c/dangling.txt"))
    fsutil.clean_dir(temp_path("a"), dirs=True, files=False)
    assert os.path.islink(temp_path("a/b/c/dangling.txt"))
    assert not fsutil.exists(temp_path("a/b/d"))


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
def test_clean_dir_with_symlink_to_empty_dir(temp_path):
    fsutil.create_dir(temp_path("a/b"))
    fsutil.create_dir(temp_path("x"))
    os.symlink(temp_path("a/b"), temp_path("a/b-link"))
    os.symlink(temp_path("x"), temp_path("a/x-link"))
    fsutil.clean_dir(temp_path("a"), dirs=True, files=True)
    assert not fsutil.exists(temp_path("a/b"))
    assert os.path.islink(temp_path("a/b-link"))
    assert os.path.islink(temp_path("a/x-link"))
    assert fsutil.is_dir(temp_path("x"))


def test_copy_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="hello world")
    dest = temp_path("x/y/z.txt")
    fsutil.copy_file(path, dest)
    assert fsutil.is_file(path)
    assert fsutil.is_file(dest)
    assert fsutil.get_file_hash(path) == fsutil.get_file_hash(dest)


def test_copy_dir(temp_path):
    fsutil.create_file(temp_path("a/b/f-1.txt"))
    fsutil.create_file(temp_path("a/b/f-2.txt"))
    fsutil.create_file(temp_path("a/b/f-3.txt"))
    fsutil.copy_dir(temp_path("a/b"), temp_path("x/y/z"))
    filepaths = fsutil.list_files(temp_path("a/b"))
    filenames = [fsutil.get_filename(filepath) for filepath in filepaths]
    assert len(filepaths) == 3
    assert filenames == ["f-1.txt", "f-2.txt", "f-3.txt"]
    filepaths = fsutil.list_files(temp_path("x/y/z/b/"))
    filenames = [fsutil.get_filename(filepath) for filepath in filepaths]
    assert len(filepaths) == 3
    assert filenames == ["f-1.txt", "f-2.txt", "f-3.txt"]


def test_copy_dir_with_overwrite(temp_path):
    fsutil.create_file(temp_path("a/b/f-1.txt"))
    fsutil.create_file(temp_path("a/b/f-2.txt"))
    fsutil.create_file(temp_path("a/b/f-3.txt"))
    fsutil.create_file(temp_path("x/y/z/f-0.txt"))
    fsutil.copy_dir(temp_path("a/b"), temp_path("x/y/z"), overwrite=False)
    with pytest.raises(OSError):
        fsutil.copy_dir(temp_path("a/b"), temp_path("x/y/z"), overwrite=False)
    fsutil.copy_dir(temp_path("a/b"), temp_path("x/y/z"), overwrite=True)


def test_copy_dir_content(temp_path):
    fsutil.create_file(temp_path("a/b/f-1.txt"))
    fsutil.create_file(temp_path("a/b/f-2.txt"))
    fsutil.create_file(temp_path("a/b/f-3.txt"))
    fsutil.copy_dir_content(temp_path("a/b"), temp_path("z"))
    filepaths = fsutil.list_files(temp_path("z"))
    filenames = [fsutil.get_filename(filepath) for filepath in filepaths]
    assert len(filepaths) == 3
    assert filenames == ["f-1.txt", "f-2.txt", "f-3.txt"]


def test_create_file(temp_path):
    path = temp_path("a/b/c.txt")
    assert not fsutil.exists(path)
    fsutil.create_file(path, content="hello world")
    assert fsutil.exists(path)
    assert fsutil.is_file(path)
    assert fsutil.read_file(path) == "hello world"


def test_create_file_with_overwrite(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="hello world")
    with pytest.raises(OSError):
        fsutil.create_file(path, content="hello world")
    fsutil.create_file(path, content="hello moon", overwrite=True)
    assert fsutil.read_file(path) == "hello moon"


def test_delete_dir(temp_path):
    fsutil.create_file(temp_path("a/b/c/d.txt"))
    fsutil.create_file(temp_path("a/b/c/e.txt"))
    fsutil.create_file(temp_path("a/b/c/f.txt"))
    deleted = fsutil.delete_dir(temp_path("a/c/"))
    assert not deleted
    deleted = fsutil.delete_dir(temp_path("a/b/"))
    assert deleted
    assert fsutil.exists(temp_path("a"))
    assert not fsutil.exists(temp_path("a/b"))


def test_delete_dir_content(temp_path):
    fsutil.create_file(temp_path("a/b/c/d.txt"))
    fsutil.create_file(temp_path("a/b/e.txt"))
    fsutil.create_file(temp_path("a/b/f.txt"))
    path = temp_path("a/b/")
    fsutil.delete_dir_content(path)
    assert fsutil.is_empty_dir(path)


def test_delete_dirs(temp_path):
    fsutil.create_file(temp_path("a/b/c/document.txt"))
    fsutil.create_file(temp_path("a/b/d/document.txt"))
    fsutil.create_file(temp_path("a/b/e/document.txt"))
    fsutil.create_file(temp_path("a/b/f/document.txt"))
    path1 = temp_path("a/b/c/")
    path2 = temp_path("a/b/d/")
    path3 = temp_path("a/b/e/")
    path4 = temp_path("a/b/f/")
    assert fsutil.exists(path1)
    assert fsutil.exists(path2)
    assert fsutil.exists(path3)
    assert fsutil.exists(path4)
    fsutil.delete_dirs(path1, path2, path3, path4)
    assert not fsutil.exists(path1)
    assert not fsutil.exists(path2)
    assert not fsutil.exists(path3)
    assert not fsutil.exists(path4)


def test_delete_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    assert fsutil.exists(path)
    deleted = fsutil.delete_file(temp_path("a/b/d.txt"))
    assert not deleted
    deleted = fsutil.delete_file(path)
    assert deleted
    assert not fsutil.exists(path)


def test_delete_files(temp_path):
    path1 = temp_path("a/b/c/document.txt")
    path2 = temp_path("a/b/d/document.txt")
    path3 = temp_path("a/b/e/document.txt")
    path4 = temp_path("a/b/f/document.txt")
    fsutil.create_file(path1)
    fsutil.create_file(path2)
    fsutil.create_file(path3)
    fsutil.create_file(path4)
    assert fsutil.exists(path1)
    assert fsutil.exists(path2)
    assert fsutil.exists(path3)
    assert fsutil.exists(path4)
    fsutil.delete_files(path1, path2, path3, path4)
    assert not fsutil.exists(path1)
    assert not fsutil.exists(path2)
    assert not fsutil.exists(path3)
    assert not fsutil.exists(path4)


def test_download_file(temp_path):
    url = "https://raw.githubusercontent.com/fabiocaccamo/python-fsutil/main/README.md"
    path = fsutil.download_file(url, dirpath=temp_path())
    assert fsutil.exists(path)
    lines = fsutil.read_file_lines(path, skip_empty=False)
    lines_count = len(lines)
    assert 500 < lines_count < 1000
    fsutil.remove_file(path)
    assert not fsutil.exists(path)


def test_download_file_multiple_to_temp_dir(temp_path):
    for _ in range(3):
        url = "https://raw.githubusercontent.com/fabiocaccamo/python-fsutil/main/README.md"
        path = fsutil.download_file(url)
        assert fsutil.exists(path)
        lines = fsutil.read_file_lines(path, skip_empty=False)
        lines_count = len(lines)
        assert 500 < lines_count < 1000
        fsutil.remove_file(path)
        assert not fsutil.exists(path)


def test_download_file_without_requests_installed(temp_path):
    url = "https://raw.githubusercontent.com/fabiocaccamo/python-fsutil/main/README.md"
    with patch("fsutil.operations.require_requests", side_effect=ModuleNotFoundError()):
        with pytest.raises(ModuleNotFoundError):
            fsutil.download_file(url, dirpath=temp_path())


def download_file_with_content_disposition(content_disposition, dirpath):
    class MockResponse:
        headers = {"content-disposition": content_disposition}

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            return None

        def raise_for_status(self):
            return None

        def iter_content(self, chunk_size=1):
            yield b"hello world"

    class MockRequests:
        def get(self, *args, **kwargs):
            return MockResponse()

    with patch("fsutil.operations.require_requests", return_value=MockRequests()):
        return fsutil.download_file("https://example.com/file.txt", dirpath=dirpath)


def test_download_file_content_disposition_filename_is_sanitized(temp_path):
    path = download_file_with_content_disposition(
        'attachment; filename="..\\..\\evil.txt"', temp_path()
    )
    assert fsutil.exists(path)
    assert fsutil.get_filename(path) == "evil.txt"
    assert path == temp_path("evil.txt")


@pytest.mark.parametrize(
    "content_disposition_format",
    [
        'attachment; filename="fallback.txt"; filename*={}',
        'attachment; filename*={}; filename="fallback.txt"',
    ],
)
@pytest.mark.parametrize(
    ("filename_extended", "expected_filename"),
    [
        # filename* takes precedence over filename
        ("UTF-8''%E2%82%AC%20rates.txt", "€ rates.txt"),
        ("iso-8859-1'en'%A3%20rates.txt", "£ rates.txt"),
        # filename* is sanitized
        ("UTF-8''..%2F..%2Fevil.txt", "evil.txt"),
        ("UTF-8''..%5C..%5Cevil.txt", "evil.txt"),
        # unknown charset, undecodable, malformed or unusable filename* is ignored
        ("unknown-charset''%E2%82%AC.txt", "fallback.txt"),
        ("UTF-8''%FF.txt", "fallback.txt"),
        ("garbage", "fallback.txt"),
        ("UTF-8''%00.txt", "fallback.txt"),
        ("UTF-8''..", "fallback.txt"),
    ],
)
def test_download_file_content_disposition_filename_extended(
    temp_path, content_disposition_format, filename_extended, expected_filename
):
    content_disposition = content_disposition_format.format(filename_extended)
    path = download_file_with_content_disposition(content_disposition, temp_path())
    assert fsutil.exists(path)
    assert path == temp_path(expected_filename)


def test_download_file_content_disposition_filename_extended_only(temp_path):
    path = download_file_with_content_disposition(
        "attachment; filename*=UTF-8''hello%20world.txt", temp_path()
    )
    assert fsutil.exists(path)
    assert path == temp_path("hello world.txt")


@pytest.mark.parametrize(
    "content_disposition",
    [
        'attachment; filename=".."',
        "attachment; filename*=UTF-8''..",
        "attachment; filename*=UTF-8''%00.txt",
    ],
)
def test_download_file_content_disposition_filename_unusable(
    temp_path, content_disposition
):
    path = download_file_with_content_disposition(content_disposition, temp_path())
    assert fsutil.exists(path)
    assert path == temp_path("file.txt")


def test_list_dirs(temp_path):
    for i in range(0, 5):
        fsutil.create_dir(temp_path(f"a/b/c/d-{i}"))
        fsutil.create_file(temp_path(f"a/b/c/f-{i}"), content=f"{i}")
    dirpaths = fsutil.list_dirs(temp_path("a/b/c"))
    dirnames = [fsutil.split_path(dirpath)[-1] for dirpath in dirpaths]
    assert len(dirpaths) == 5
    assert dirnames == ["d-0", "d-1", "d-2", "d-3", "d-4"]


def test_list_files(temp_path):
    for i in range(0, 5):
        fsutil.create_dir(temp_path(f"a/b/c/d-{i}"))
        fsutil.create_file(temp_path(f"a/b/c/f-{i}.txt"), content=f"{i}")
    filepaths = fsutil.list_files(temp_path("a/b/c"))
    filenames = [fsutil.get_filename(filepath) for filepath in filepaths]
    assert len(filepaths) == 5
    assert filenames == ["f-0.txt", "f-1.txt", "f-2.txt", "f-3.txt", "f-4.txt"]


def test_make_dirs(temp_path):
    path = temp_path("a/b/c/")
    fsutil.make_dirs(path)
    assert fsutil.is_dir(path)


def test_make_dirs_race_condition(temp_path):
    path = temp_path("a/b/c/")
    for _ in range(0, 20):
        t = threading.Thread(target=fsutil.make_dirs, args=[path], kwargs={})
        t.start()
    t.join()
    assert fsutil.is_dir(path)


def test_make_dirs_with_existing_dir(temp_path):
    path = temp_path("a/b/c/")
    fsutil.create_dir(path)
    fsutil.make_dirs(path)
    assert fsutil.is_dir(path)


def test_make_dirs_with_existing_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    with pytest.raises(OSError):
        fsutil.make_dirs(path)


def test_make_dirs_for_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.make_dirs_for_file(path)
    assert fsutil.is_dir(temp_path("a/b/"))
    assert not fsutil.is_dir(path)
    assert not fsutil.is_file(path)


def test_make_dirs_for_file_with_existing_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    fsutil.make_dirs_for_file(path)
    assert fsutil.is_dir(temp_path("a/b/"))
    assert not fsutil.is_dir(path)
    assert fsutil.is_file(path)


def test_make_dirs_for_file_with_existing_dir(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_dir(path)
    with pytest.raises(OSError):
        fsutil.make_dirs_for_file(path)


def test_make_dirs_for_file_with_filename_only(temp_path):
    path = "document.txt"
    fsutil.make_dirs_for_file(path)
    assert not fsutil.is_file(path)


def test_move_dir(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="Hello World")
    fsutil.move_dir(temp_path("a/b"), temp_path("x/y"))
    assert not fsutil.exists(path)
    assert fsutil.is_file(temp_path("x/y/b/c.txt"))


def test_move_dir_with_overwrite(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="Hello World")
    fsutil.create_file(temp_path("x/y/b/d.txt"), content="Hello Moon")
    fsutil.move_dir(temp_path("a/b"), temp_path("x/y"), overwrite=True)
    assert not fsutil.exists(path)
    assert fsutil.is_file(temp_path("x/y/b/c.txt"))
    assert not fsutil.exists(temp_path("x/y/b/d.txt"))
    assert fsutil.list_dirs(temp_path("x/y")) == [temp_path("x/y/b")]


def test_move_dir_with_overwrite_and_parent_dir_in_path(temp_path):
    fsutil.create_file(temp_path("a/b/c/d.txt"), content="Hello World")
    fsutil.create_file(temp_path("x/y/b/e.txt"), content="Hello Moon")
    fsutil.move_dir(Path(temp_path("a/b/c"), ".."), temp_path("x/y"), overwrite=True)
    assert not fsutil.exists(temp_path("a/b"))
    assert fsutil.is_file(temp_path("x/y/b/c/d.txt"))
    assert not fsutil.exists(temp_path("x/y/b/e.txt"))


def test_move_dir_with_overwrite_and_existing_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="Hello World")
    fsutil.create_file(temp_path("x/y/b"), content="Hello Moon")
    with pytest.raises(OSError):
        fsutil.move_dir(temp_path("a/b"), temp_path("x/y"), overwrite=True)
    assert fsutil.is_file(path)
    assert fsutil.is_file(temp_path("x/y/b"))


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
def test_move_dir_with_overwrite_and_existing_symlink(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="Hello World")
    fsutil.create_dir(temp_path("x/y"))
    os.symlink(temp_path("a"), temp_path("x/y/b"))
    with pytest.raises(OSError):
        fsutil.move_dir(temp_path("a/b"), temp_path("x/y"), overwrite=True)
    assert fsutil.is_file(path)
    assert fsutil.list_dirs(temp_path("x/y")) == [temp_path("x/y/b")]


def test_move_dir_with_overwrite_into_itself(temp_path):
    path = temp_path("a/b/a/c.txt")
    fsutil.create_file(path, content="Hello World")
    with pytest.raises(OSError):
        fsutil.move_dir(temp_path("a"), temp_path("a/b"), overwrite=True)
    assert fsutil.is_file(path)


def test_move_dir_with_overwrite_into_its_own_parent(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="Hello World")
    fsutil.move_dir(temp_path("a/b"), temp_path("a"), overwrite=True)
    assert fsutil.is_file(path)


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
def test_move_dir_with_overwrite_into_its_own_parent_with_symlinks(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="Hello World")
    os.symlink(temp_path("a"), temp_path("a-link"))
    os.symlink(temp_path("a/b"), temp_path("b"))
    fsutil.move_dir(temp_path("a/b"), temp_path("a-link"), overwrite=True)
    fsutil.move_dir(temp_path("b"), temp_path("a"), overwrite=True)
    assert fsutil.is_file(path)
    assert fsutil.list_dirs(temp_path("a")) == [temp_path("a/b")]


def test_move_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path, content="Hello World")
    dest = temp_path("a")
    fsutil.move_file(path, dest)
    assert not fsutil.exists(path)
    assert fsutil.is_file(temp_path("a/c.txt"))


def test_rename_dir(temp_path):
    path = temp_path("a/b/c")
    fsutil.make_dirs(path)
    fsutil.rename_dir(path, "d")
    assert not fsutil.exists(path)
    path = temp_path("a/b/d")
    assert fsutil.exists(path)


def test_rename_dir_with_existing_name(temp_path):
    path = temp_path("a/b/c")
    fsutil.make_dirs(path)
    fsutil.make_dirs(temp_path("a/b/d"))
    with pytest.raises(OSError):
        fsutil.rename_dir(path, "d")


def test_rename_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    fsutil.rename_file(path, "d.txt.backup")
    assert not fsutil.exists(path)
    path = temp_path("a/b/d.txt.backup")
    assert fsutil.exists(path)


def test_rename_file_with_existing_name(temp_path):
    path = temp_path("a/b/c")
    fsutil.create_file(path)
    path = temp_path("a/b/d")
    fsutil.create_file(path)
    with pytest.raises(OSError):
        fsutil.rename_file(path, "c")


def test_rename_file_basename(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    fsutil.rename_file_basename(path, "d")
    assert not fsutil.exists(path)
    path = temp_path("a/b/d.txt")
    assert fsutil.exists(path)


def test_rename_file_extension_with_hash_in_filename(temp_path):
    path = temp_path("a/b/c#1.txt")
    fsutil.create_file(path)
    fsutil.rename_file_extension(path, "json")
    assert not fsutil.exists(path)
    path = temp_path("a/b/c#1.json")
    assert fsutil.exists(path)


def test_rename_file_extension(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    fsutil.rename_file_extension(path, "json")
    assert not fsutil.exists(path)
    path = temp_path("a/b/c.json")
    assert fsutil.exists(path)


def test_rename_file_extension_with_multi_dot_extension(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    fsutil.rename_file_extension(path, "tar.gz")
    assert not fsutil.exists(path)
    path = temp_path("a/b/c.tar.gz")
    assert fsutil.exists(path)


def test_remove_dir(temp_path):
    fsutil.create_file(temp_path("a/b/c/d.txt"))
    fsutil.create_file(temp_path("a/b/c/e.txt"))
    fsutil.create_file(temp_path("a/b/c/f.txt"))
    removed = fsutil.remove_dir(temp_path("a/c/"))
    assert not removed
    removed = fsutil.remove_dir(temp_path("a/b/"))
    assert removed
    assert fsutil.exists(temp_path("a"))
    assert not fsutil.exists(temp_path("a/b"))


def test_remove_dir_content(temp_path):
    fsutil.create_file(temp_path("a/b/c/d.txt"))
    fsutil.create_file(temp_path("a/b/e.txt"))
    fsutil.create_file(temp_path("a/b/f.txt"))
    path = temp_path("a/b/")
    fsutil.remove_dir_content(path)
    assert fsutil.is_empty_dir(path)


def test_remove_dirs(temp_path):
    fsutil.create_file(temp_path("a/b/c/document.txt"))
    fsutil.create_file(temp_path("a/b/d/document.txt"))
    fsutil.create_file(temp_path("a/b/e/document.txt"))
    fsutil.create_file(temp_path("a/b/f/document.txt"))
    path1 = temp_path("a/b/c/")
    path2 = temp_path("a/b/d/")
    path3 = temp_path("a/b/e/")
    path4 = temp_path("a/b/f/")
    assert fsutil.exists(path1)
    assert fsutil.exists(path2)
    assert fsutil.exists(path3)
    assert fsutil.exists(path4)
    fsutil.remove_dirs(path1, path2, path3, path4)
    assert not fsutil.exists(path1)
    assert not fsutil.exists(path2)
    assert not fsutil.exists(path3)
    assert not fsutil.exists(path4)


def test_remove_file(temp_path):
    path = temp_path("a/b/c.txt")
    fsutil.create_file(path)
    assert fsutil.exists(path)
    removed = fsutil.remove_file(temp_path("a/b/d.txt"))
    assert not removed
    removed = fsutil.remove_file(path)
    assert removed
    assert not fsutil.exists(path)


def test_remove_files(temp_path):
    path1 = temp_path("a/b/c/document.txt")
    path2 = temp_path("a/b/d/document.txt")
    path3 = temp_path("a/b/e/document.txt")
    path4 = temp_path("a/b/f/document.txt")
    fsutil.create_file(path1)
    fsutil.create_file(path2)
    fsutil.create_file(path3)
    fsutil.create_file(path4)
    assert fsutil.exists(path1)
    assert fsutil.exists(path2)
    assert fsutil.exists(path3)
    assert fsutil.exists(path4)
    fsutil.remove_files(path1, path2, path3, path4)
    assert not fsutil.exists(path1)
    assert not fsutil.exists(path2)
    assert not fsutil.exists(path3)
    assert not fsutil.exists(path4)


def test_replace_file(temp_path):
    dest = temp_path("a/b/c.txt")
    src = temp_path("d/e/f.txt")
    fsutil.create_file(dest, "old")
    fsutil.create_file(src, "new")
    fsutil.replace_file(dest, src)
    content = fsutil.read_file(dest)
    assert content == "new"
    assert fsutil.exists(src)


def test_replace_file_with_autodelete(temp_path):
    dest_file = temp_path("a/b/c.txt")
    src_file = temp_path("d/e/f.txt")
    fsutil.create_file(dest_file, "old")
    fsutil.create_file(src_file, "new")
    fsutil.replace_file(dest_file, src_file, autodelete=True)
    content = fsutil.read_file(dest_file)
    assert content == "new"
    assert not fsutil.exists(src_file)


def test_replace_dir(temp_path):
    dest_dir = temp_path("a/b/")
    dest_file = temp_path("a/b/c.txt")
    src_dir = temp_path("d/e/")
    src_file = temp_path("d/e/f.txt")
    fsutil.create_file(dest_file, "old")
    fsutil.create_file(src_file, "new")
    fsutil.replace_dir(dest_dir, src_dir)
    content = fsutil.read_file(temp_path("a/b/f.txt"))
    assert content == "new"
    assert fsutil.exists(src_dir)


def test_replace_dir_with_autodelete(temp_path):
    dest_dir = temp_path("a/b/")
    dest_file = temp_path("a/b/c.txt")
    src_dir = temp_path("d/e/")
    src_file = temp_path("d/e/f.txt")
    fsutil.create_file(dest_file, "old")
    fsutil.create_file(src_file, "new")
    fsutil.replace_dir(dest_dir, src_dir, autodelete=True)
    content = fsutil.read_file(temp_path("a/b/f.txt"))
    assert content == "new"
    assert not fsutil.exists(src_dir)


def test_search_files(temp_path):
    fsutil.create_file(temp_path("a/b/c/IMG_1000.jpg"))
    fsutil.create_file(temp_path("a/b/c/IMG_1001.jpg"))
    fsutil.create_file(temp_path("a/b/c/IMG_1002.png"))
    fsutil.create_file(temp_path("a/b/c/IMG_1003.jpg"))
    fsutil.create_file(temp_path("a/b/c/IMG_1004.jpg"))
    fsutil.create_file(temp_path("a/x/c/IMG_1005.png"))
    fsutil.create_file(temp_path("x/b/c/IMG_1006.png"))
    fsutil.create_file(temp_path("a/b/c/DOC_1007.png"))
    results = fsutil.search_files(temp_path("a/"), "**/c/IMG_*.png")
    expected_results = [
        temp_path("a/b/c/IMG_1002.png"),
        temp_path("a/x/c/IMG_1005.png"),
    ]
    assert results == expected_results


def test_search_files_with_relative_path(temp_path, monkeypatch):
    """
    Regression test: search_files with a relative path must not return an empty
    list due to the double-prefix bug in _filter_paths.
    """
    fsutil.create_file(temp_path("a/b/c/IMG_1002.png"))
    fsutil.create_file(temp_path("a/x/c/IMG_1005.png"))
    fsutil.create_file(temp_path("a/b/c/IMG_1000.jpg"))

    # change cwd to the parent of "a/" so that the relative path is valid
    monkeypatch.chdir(temp_path(""))

    results = fsutil.search_files("./a/", "**/c/IMG_*.png")

    assert len(results) == 2
    assert all(fsutil.is_file(result) for result in results)


def test_search_files_with_glob_metacharacters_in_path(temp_path):
    """
    Regression test: search paths containing glob metacharacters
    (eg. "[", "*", "?") must not be interpreted as part of the pattern.
    """
    fsutil.create_file(temp_path("a/b[1]/IMG_1000.jpg"))
    fsutil.create_file(temp_path("a/b[1]/c/IMG_1001.jpg"))
    results = fsutil.search_files(temp_path("a/b[1]/"))
    expected_results = [
        temp_path("a/b[1]/IMG_1000.jpg"),
        temp_path("a/b[1]/c/IMG_1001.jpg"),
    ]
    assert results == expected_results
    results = fsutil.search_dirs(temp_path("a/b[1]/"))
    assert results == [temp_path("a/b[1]/c")]


def test_search_dirs(temp_path):
    fsutil.create_file(temp_path("a/b/c/IMG_1000.jpg"))
    fsutil.create_file(temp_path("x/y/z/c/IMG_1001.jpg"))
    fsutil.create_file(temp_path("a/c/IMG_1002.png"))
    fsutil.create_file(temp_path("c/b/c/IMG_1003.jpg"))
    results = fsutil.search_dirs(temp_path(""), "**/c")
    expected_results = [
        temp_path("a/b/c"),
        temp_path("a/c"),
        temp_path("c"),
        temp_path("c/b/c"),
        temp_path("x/y/z/c"),
    ]
    assert results == expected_results


@pytest.mark.parametrize("autodelete", [False, True])
def test_replace_file_same_path_alias(temp_path, monkeypatch, autodelete):
    path = temp_path("file.txt")
    fsutil.create_file(path, "keep")
    original_stat = os.stat(path)
    monkeypatch.chdir(temp_path())

    fsutil.replace_file(path, Path("file.txt"), autodelete=autodelete)

    assert fsutil.read_file(path) == "keep"
    assert os.listdir(temp_path()) == ["file.txt"]
    assert os.path.samestat(original_stat, os.stat(path))


@pytest.mark.parametrize("autodelete", [False, True])
def test_replace_dir_same_path_alias(temp_path, monkeypatch, autodelete):
    path = temp_path("dir")
    fsutil.create_file(temp_path("dir/file.txt"), "keep")
    original_stat = os.stat(path)
    monkeypatch.chdir(temp_path())

    fsutil.replace_dir(path, Path("dir"), autodelete=autodelete)

    assert fsutil.read_file(temp_path("dir/file.txt")) == "keep"
    assert os.listdir(temp_path()) == ["dir"]
    assert os.path.samestat(original_stat, os.stat(path))


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
@pytest.mark.parametrize("is_directory", [False, True])
def test_replace_same_path_through_symlink(temp_path, is_directory):
    path = Path(temp_path("actual/item"))
    child = path / "file.txt" if is_directory else path
    fsutil.create_file(child, "keep")
    alias = Path(temp_path("alias"))
    alias.symlink_to(path.parent, target_is_directory=True)
    src = alias / path.name
    original_stat = os.stat(path)

    replace = fsutil.replace_dir if is_directory else fsutil.replace_file
    replace(path, src, autodelete=True)

    assert fsutil.read_file(child) == "keep"
    assert os.path.samestat(original_stat, os.stat(path))


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
def test_replace_file_distinct_hardlink_names(temp_path):
    path = Path(temp_path("target.txt"))
    src = Path(temp_path("source.txt"))
    fsutil.create_file(path, "keep")
    os.link(path, src)

    fsutil.replace_file(path, src, autodelete=True)

    assert fsutil.read_file(path) == "keep"
    assert not src.exists()


@pytest.mark.skipif(sys.platform.startswith("win"), reason="Test skipped on Windows")
def test_replace_file_distinct_symlink_names(temp_path):
    path = Path(temp_path("target.txt"))
    src = Path(temp_path("source.txt"))
    fsutil.create_file(path, "keep")
    src.symlink_to(path)

    fsutil.replace_file(path, src, autodelete=True)

    assert fsutil.read_file(path) == "keep"
    assert not src.is_symlink()


if __name__ == "__main__":
    pytest.main()
