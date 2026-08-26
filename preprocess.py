#!/usr/bin/env python3

import operator
from intervaltree.intervaltree import IntervalTree
import itertools
import argparse
import datetime
from pathlib import Path
import json
import collections
import re
import pprint
import typing

def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument('infile', metavar='in', type=argparse.FileType('r'), nargs='?', default='-', help='input file. "-" for stdin (default).')
    parser.add_argument('--out', '-o', metavar='OUT', dest='outfile', type=argparse.FileType('w', encoding='utf-8'), default='-', help='output file. "-" for stdout (default).')
    parser.add_argument('--typescript', '-ts', action='store_true')
    return parser.parse_args()

def main(infile: typing.TextIO, outfile: typing.TextIO, typescript: bool):
    data = json.load(infile)

    relevant_classes = (
        c
        for c in data
        if c['mode_of_instruction'] == 'In Person'
    )

    def parse_time_interval(s: str) -> tuple[datetime.datetime, datetime.datetime]:
        a,b = tuple(
            datetime.datetime.strptime(t, '%I:%M%p')
            for t in s.split('-')
        )
        return a,b

    def encode_time(dt: datetime.datetime, /) -> int:
        return dt.hour * 60 + dt.minute


    # room -> (day -> times occupied)
    new_data = collections.defaultdict(lambda: collections.defaultdict(IntervalTree))

    for c in relevant_classes:
        raw_multi_times = c['times'].split('\n\n')
        if len(raw_multi_times) == 1:
            multitimes = [ (c['days'], c['times']) ]
        else:
            multitimes = [ tuple(rmt.split('\n')) for rmt in raw_multi_times ]
        multirooms = c['location'].split('\n')
        if len(multirooms) == len(multitimes):
            multi = zip(multirooms, multitimes)
        elif len(multirooms) == 1:
            multi = zip(itertools.repeat(multirooms[0]), multitimes)
        else:
            raise Exception(repr(c))
        for room, (days, timerange) in multi:
            if timerange == 'TBA': continue
            if days == 'TBA': continue
            for daychar in days:
                start,end = parse_time_interval(timerange)
                # new_data[room][daychar].append([encode_time(start), encode_time(end)])
                it = new_data[room][daychar]
                it[start:end] = ...
                it.merge_overlaps()

    # interval trees to encoded (start, end) time tuples
    occupations = {
        room: {
            day: [
                (encode_time(tr.begin), encode_time(tr.end))
                for tr in timeranges
            ]
            for day,timeranges in d.items()
        }
        for room,d in new_data.items()
    }

    for room in occupations.keys():
        dupetimes = collections.defaultdict(list)
        for day,times in occupations[room].items():
            times_ = sorted(times, key=operator.itemgetter(0))
            dupetimes[tuple(times_)].append(day)
        occupations[room] = {
                (''.join(daychars)):times
            for times,daychars in dupetimes.items()
        }

    if typescript:
        outfile.write("export const schedule_data: { [class_id: string]: { [days: string]: [number, number][] } } = ")
        json.dump(occupations, outfile, indent=None, separators=(',',':'))
        outfile.write(";")
    else:
        json.dump(occupations, outfile, indent=None, separators=(',',':'))

if __name__ == '__main__':
    main(**vars(cli()))
