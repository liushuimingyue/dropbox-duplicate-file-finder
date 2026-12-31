from collections import defaultdict
from datetime import datetime

from report_format import folder_groups, report_writer, write_file_rows


def process_duplicate_files(input_file, output_file):
    # Dictionary to store file paths for each hash
    hash_dict = defaultdict(list)

    # Read input file and populate the hash_dict
    with open(input_file, encoding="utf-8", newline="") as f:
        for line in f:
            line = line.rstrip('\r\n')
            if not line:
                continue
            # Split by two spaces
            hash_value, file_path = line.split('  ', 1)
            hash_dict[hash_value].append(file_path)

    with report_writer(output_file) as writer:
        for folder, files in folder_groups(hash_dict):
            writer.writerow([folder])
            write_file_rows(writer, files)


if __name__ == "__main__":
    input_file = "rclone-duplicates.txt"
    output_file = f"{datetime.now().strftime('%Y%m%d')}-dropbox-duplicates-rclone-formatted.txt"
    process_duplicate_files(input_file, output_file)
