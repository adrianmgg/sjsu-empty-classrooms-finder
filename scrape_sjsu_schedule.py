#!/usr/bin/env python3

import bs4
import itertools
import re
import json
import argparse
import typing
import csv

def cli():
    parser = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter, epilog=r"""examples:
  curl -L -o - 'https://sjsu.edu/classes/schedules/spring-2026.php' | %(prog)s > schedule.json
  %(prog)s schedule.html -o schedule.json""")
    parser.add_argument('infile', metavar='in', type=argparse.FileType('r'), nargs='?', default='-', help='input file. "-" for stdin (default).')
    parser.add_argument('--out', '-o', metavar='OUT', dest='outfile', type=argparse.FileType('w', encoding='utf-8'), default='-', help='output file. "-" for stdout (default).')
    return parser.parse_args()

def main(infile: typing.TextIO, outfile: typing.TextIO):
    txt = infile.read()
    soup = bs4.BeautifulSoup(txt, 'html.parser')
    schedule_table = soup.find(id='classSchedule')
    assert schedule_table is not None

    # some preprocessing
    for br in schedule_table.find_all('br'):
        br.replace_with('\n')

    raw_headers = [th.string for th in schedule_table.thead.tr.find_all('th', recursive=False)]
    headers = [re.sub(r"\s+", r"_", str(h)).lower() for h in raw_headers]
    class_rows = (
        dict(zip(
            headers,
            (''.join(s.strip(' \t\xa0') for s in td.strings).strip() for td in tr.find_all('td', recursive=False)),
        ))
        for tr in schedule_table.tbody.find_all('tr', recursive=False)
    )

    outfile.write('[')
    for is_first, row in zip(itertools.chain((True,), itertools.repeat(False)), class_rows):
        if not is_first: outfile.write(',')
        outfile.write('\n\t')
        json.dump(row, outfile)
    outfile.write('\n]')

if __name__ == '__main__':
    main(**vars(cli()))
