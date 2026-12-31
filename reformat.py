import csv
from collections import defaultdict
from datetime import datetime

from report_format import folder_groups, report_writer, write_file_rows


def bytes_to_gigabytes(bytes_size):
    gigabytes = bytes_size / (1024 ** 3)
    return gigabytes


def process_duplicate_files(input_file, output_file, summary_output_file):
    # Dictionary to store file paths for each hash
    hash_path_dict = defaultdict(list)
    hash_size_dict = {}

    with open(input_file, newline="", encoding="utf-8") as source:
        rows = csv.reader(source, delimiter="\t")
        next(rows, None)
        for hash_value, size, *file_paths in rows:
            hash_path_dict[hash_value].extend(file_paths)
            hash_size_dict[hash_value] = int(size)

    with report_writer(output_file) as writer, report_writer(summary_output_file) as summary_writer:
        header = ["path to folder", "amount of duplicate files in folder",
                  "duplicate file count including all duplicate copies", "folder size of duplicate files",
                  "folder size including all duplicate copies"]
        writer.writerow(header)
        summary_writer.writerow(header)
        for folder, files in folder_groups(hash_path_dict):
            folder_hashes = {entry.hash_value for entry in files}
            file_count_with_duplicates = sum(len(hash_path_dict[value]) for value in folder_hashes)
            folder_size_unique = bytes_to_gigabytes(sum(hash_size_dict[entry.hash_value] for entry in files))
            folder_size_with_duplicates = bytes_to_gigabytes(sum(
                hash_size_dict[value] * len(hash_path_dict[value]) for value in folder_hashes
            ))
            summary_row = [folder, len(files), file_count_with_duplicates,
                           f"{folder_size_unique} GB", f"{folder_size_with_duplicates} GB"]
            writer.writerow(summary_row)
            summary_writer.writerow(summary_row)
            write_file_rows(writer, files)


if __name__ == "__main__":
    input_file = "duplicate_files.tsv"
    date_prefix = datetime.now().strftime('%Y%m%d')
    output_file = f"{date_prefix}-dropbox-duplicates-formatted.txt"
    summary_output_file = f"{date_prefix}-dropbox-duplicates-formatted-summary.txt"
    process_duplicate_files(input_file, output_file, summary_output_file)
