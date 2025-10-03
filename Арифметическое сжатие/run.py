#!/usr/bin/env python3

from json import dumps, load
from os import environ, makedirs
from os.path import join
from sys import argv, exit
from subprocess import run
import csv


def run_single_test(data_dir, output_dir):
    # '.'---user code
    #   |---additional code
    #   └---run.py
    # data_dir == dir with input data in tests

    cmds = [
        f'cp -r compress.py ari.py tests run.py {output_dir}',
        f'cd {output_dir}; python3 tests/run.py --testdir={data_dir}',
    ]

    for cmd in cmds:
        ret_code = run(cmd, shell=True).returncode
        if ret_code != 0:
            exit(ret_code)


def check_test(data_dir):
    # {data_dir}---output/results.csv
    #          \---gt/gt.csv

    with open(join(data_dir, 'output/results.csv')) as f:
        csvreader = csv.reader(f)
        results = list(csvreader)
    
    verdict = results[1][-1]
    if verdict == 'OK':
        verdict = ' '.join([verdict, 'COMPRESSED_SIZE=' + results[1][3]])

    if environ.get('CHECKER'):
        print(verdict)
    return verdict
    


def grade(data_path):
    # {data_dir}---results.json

    results = load(open(join(data_path, 'results.json')))
    ok_count = 0
    avg_compression = 0
    for result in results:
        spl = result['status'].split()
        if spl[0] == 'OK':
            ok_count += 1
            avg_compression += int(spl[1].split('=')[1])
    total_count = len(results)
    mark = ok_count
    if ok_count != total_count:
        avg_compression = 0
    description = str(avg_compression // total_count)
    
    res = {'description': description, 'mark': mark}
    if environ.get('CHECKER'):
        print(dumps(res))
    return res


if __name__ == '__main__':
    if environ.get('CHECKER'):
        # Script is running in testing system
        if len(argv) != 4:
            print(f'Usage: {argv[0]} mode data_dir output_dir')
            exit(0)

        mode = argv[1]
        data_dir = argv[2]
        output_dir = argv[3]

        if mode == 'run_single_test':
            # Run each test
            run_single_test(data_dir, output_dir)
        elif mode == 'check_test':
            # Put a mark for each test result
            check_test(data_dir)
        elif mode == 'grade':
            # Put overall mark
            grade(data_dir)
    else:
        # Script is running locally, run on dir with tests
        cmds = [
            'python3 tests/run.py ' + ' '.join(argv[1:])
        ]

        for cmd in cmds:
            ret_code = run(cmd, shell=True).returncode
            if ret_code != 0:
                exit(ret_code)