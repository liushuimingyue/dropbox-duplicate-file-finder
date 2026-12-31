"""Folder blocks shared by the Dropbox and rclone reports."""

import csv
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass


@dataclass
class FileEntry:
    filename: str
    hash_value: str
    other_paths: list[str]


def folder_groups(paths_by_hash):
    """Yield sorted folders and files, retaining input order for equal filenames."""
    groups = defaultdict(list)
    for hash_value, paths in paths_by_hash.items():
        ordered = sorted(paths)
        for path in paths:
            folder, _, filename = path.rpartition("/")
            other_paths = [other for other in ordered if other != path]
            groups[folder or "/"].append(FileEntry(filename, hash_value, other_paths))

    for folder in sorted(groups):
        yield folder, sorted(groups[folder], key=lambda entry: entry.filename)


@contextmanager
def report_writer(path):
    with open(path, "w", newline="", encoding="utf-8") as stream:
        yield csv.writer(stream, delimiter="§", lineterminator="\r\n")


def write_file_rows(writer, files):
    for entry in files:
        # An empty second column distinguishes a file called "---" from the terminator.
        writer.writerow([entry.filename, *(entry.other_paths or [""])])
    writer.writerow(["---"])
