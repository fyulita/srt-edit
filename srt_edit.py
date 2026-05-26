#!/usr/bin/env python3

"""
  srt-edit - (c) Federico Yulita 2021
  Licensed under GPLv3.0
"""

import argparse
import os
import re
import shutil
import tempfile


TIMING_RE = re.compile(
    r"^(?P<prefix>\s*)"
    r"(?P<start>\d+:\d{2}:\d{2},\d{3})"
    r"(?P<arrow>\s*-->\s*)"
    r"(?P<end>\d+:\d{2}:\d{2},\d{3})"
    r"(?P<suffix>[^\r\n]*)"
    r"(?P<newline>\r?\n?)$"
)
TAG_RE = re.compile(
    r"</?(?:b|i|u)>"
    r"|<font[^>]*>"
    r"|</font>"
    r"|\{/?(?:b|i|u)\}"
    r"|\{font[^}]*\}"
    r"|\{/font\}"
    r"|\{\\[^}]+\}",
    re.IGNORECASE,
)


def main():
    parser = argparse.ArgumentParser(
        prog="srt-edit",
        description="A simple tool to edit .srt subtitles from the command line",
    )
    parser.add_argument("-c", "--clear-format", action="store_true", help="clear formatting")
    parser.add_argument("file", type=str, help="input .srt file")
    parser.add_argument("-s", "--shift", type=int, help="shift subtitles by SHIFT (in ms)")

    args = parser.parse_args()

    if args.shift is None and not args.clear_format:
        parser.error("no instruction given")

    if not args.file.lower().endswith(".srt"):
        parser.error(f"invalid .srt file: '{args.file}'")

    if not os.path.isfile(args.file):
        parser.error(f"file not found: '{args.file}'")

    lines = read_srt(args.file)
    output_lines, removed_cues = transform(lines, args.shift, args.clear_format)

    if removed_cues:
        confirm_removal_or_abort(removed_cues)

    backup_file(args.file)
    write_srt(args.file, output_lines)

    if removed_cues:
        print(f"srt-edit: warning: removed {removed_cues} subtitle(s) that would become negative.")


def read_srt(file_path):
    with open(file_path, "r", encoding="utf-8-sig", errors="replace", newline="") as reader:
        return reader.readlines()


def transform(lines, delay, clear_format):
    output_lines = []
    removed_cues = 0

    for block_lines, separator_lines in split_blocks(lines):
        processed_block, drop_block = process_block(block_lines, delay, clear_format)

        if drop_block:
            removed_cues += 1
            continue

        output_lines.extend(processed_block)
        output_lines.extend(separator_lines)

    return output_lines, removed_cues


def split_blocks(lines):
    line_counter = 0

    while line_counter < len(lines):
        block_start = line_counter
        while line_counter < len(lines) and lines[line_counter].strip():
            line_counter += 1
        block_lines = lines[block_start:line_counter]

        separator_start = line_counter
        while line_counter < len(lines) and not lines[line_counter].strip():
            line_counter += 1
        separator_lines = lines[separator_start:line_counter]

        yield block_lines, separator_lines


def process_block(block_lines, delay, clear_format):
    if not block_lines:
        return [], False

    timing_index = find_timing_line(block_lines)
    processed_block = []

    for index, line in enumerate(block_lines):
        if index == timing_index and delay is not None:
            shifted_line, is_negative = shift_timing_line(line, delay)
            if is_negative:
                return [], True
            processed_block.append(shifted_line)
            continue

        if clear_format and index != timing_index:
            processed_block.append(clear_formatting(line))
            continue

        processed_block.append(line)

    return processed_block, False


def find_timing_line(block_lines):
    for index, line in enumerate(block_lines):
        if TIMING_RE.match(line):
            return index
    return None


def shift_timing_line(line, delay):
    match = TIMING_RE.match(line)
    if not match:
        return line, False

    start_ms = timecode_to_ms(match.group("start")) + delay
    end_ms = timecode_to_ms(match.group("end")) + delay

    if start_ms < 0 or end_ms < 0:
        return line, True

    shifted_line = (
        f"{match.group('prefix')}{ms_to_timecode(start_ms)}"
        f"{match.group('arrow')}{ms_to_timecode(end_ms)}"
        f"{match.group('suffix')}{match.group('newline')}"
    )
    return shifted_line, False


def timecode_to_ms(timecode):
    hour, minute, second_milli = timecode.split(":", maxsplit=2)
    second, milli = second_milli.split(",", maxsplit=1)
    return (
        int(hour) * 3_600_000
        + int(minute) * 60_000
        + int(second) * 1_000
        + int(milli)
    )


def ms_to_timecode(total_ms):
    hour, remainder = divmod(total_ms, 3_600_000)
    minute, remainder = divmod(remainder, 60_000)
    second, milli = divmod(remainder, 1_000)
    return f"{hour:02}:{minute:02}:{second:02},{milli:03}"


def clear_formatting(line):
    return TAG_RE.sub("", line)


def confirm_removal_or_abort(removed_cues):
    print(
        "srt-edit: warning: "
        f"{removed_cues} subtitle(s) would end up before 00:00:00,000."
    )

    try:
        answer = input("Continue and remove those subtitle(s)? [y/N]: ").strip().lower()
    except EOFError:
        answer = ""

    if answer not in {"y", "yes"}:
        raise SystemExit("srt-edit: operation cancelled.")


def backup_file(file_path):
    backup_path = file_path[:-4] + ".original.srt"
    shutil.copyfile(file_path, backup_path)


def write_srt(file_path, lines):
    directory = os.path.dirname(os.path.abspath(file_path)) or "."
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        newline="",
        dir=directory,
        delete=False,
    ) as writer:
        writer.writelines(lines)
        temp_name = writer.name

    os.replace(temp_name, file_path)


if __name__ == "__main__":
    main()
