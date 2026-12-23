#!/usr/bin/python3
# -*- coding: utf-8 -*-

'''
test_disks.py

This script is intended to poll disks
and record related data

This script was refactored and enhanced
with AI assistance (GPT-5.1 Gov)
'''


#############################################################
# IMPORT MODULES
#############################################################
import os
import sys
import csv
import time
import json
import psutil
from datetime import datetime


#############################################################
# SUPPORT FUNCTIONS
#############################################################
def save_disk_data(data_dirname,times,num_detected_disks,disk_space_totals,disk_space_used,disk_space_free,disk_space_used_pct,disk_infos):
    """
    Save buffered data to CSV.

    One row per sampling time.
    Columns:
      time, num_detected_disks,
      disk_space_total_0, disk_space_used_0, disk_space_free_0, disk_space_used_pct_0,
      disk_space_total_1, disk_space_used_1, ...
      disk_info
    """

    # Determine max number of disks seen in this batch
    max_disks = 0
    for sample in disk_space_totals:
        if len(sample) > max_disks:
            max_disks = len(sample)

    # Build header
    header = ["time", "num_detected_disks"]
    for i in range(max_disks):
        header.append(f"disk_space_total_{i}")
        header.append(f"disk_space_used_{i}")
        header.append(f"disk_space_free_{i}")
        header.append(f"disk_space_used_pct_{i}")
    header.append("disk_info")

    # Build rows
    rows = []
    n_samples = len(times)
    for idx in range(n_samples):
        row = []
        row.append(times[idx])
        row.append(num_detected_disks[idx])

        totals_sample = disk_space_totals[idx]
        used_sample = disk_space_used[idx]
        free_sample = disk_space_free[idx]
        pct_sample = disk_space_used_pct[idx]

        # Pad to max_disks with 0
        for i in range(max_disks):
            if i < len(totals_sample):
                row.append(totals_sample[i])
                row.append(used_sample[i])
                row.append(free_sample[i])
                row.append(pct_sample[i])
            else:
                row.append(0)
                row.append(0)
                row.append(0)
                row.append(0)

        # JSON-encode disk_infos for this sample
        row.append(json.dumps(disk_infos[idx]))
        rows.append(row)

    # Generate filename
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = os.path.join(data_dirname, f"{timestamp}_disk_log.csv")

    # Write CSV
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def disk_test(data_dirname):

    # load inputs
    config_file = os.path.join(os.path.dirname(__file__), "data.json")
    with open(config_file) as f:
        data = json.load(f)
    data_save_interval = data['data_save_interval']
    test_cycle_time = data['test_cycle_time']

    # Buffers (one entry per sampling time)
    times = []
    num_detected_disks = []
    disk_space_totals = []   # list of lists: [ [total_0, total_1, ...], [...], ... ]
    disk_space_used = []
    disk_space_free = []
    disk_space_used_pct = []
    disk_infos = []          # list of per-sample disk metadata

    print(str(time.time()) + ": starting disk monitor!")

    disks = psutil.disk_partitions()
    old_num_detected_disks = len(disks)

    start_time = time.time()

    # permanent loop for logging
    while True:
        time.sleep(test_cycle_time)
        now = time.time()

        disks = psutil.disk_partitions()
        current_num_disks = len(disks)

        times.append(now)
        num_detected_disks.append(current_num_disks)

        # Per-sample lists for this timestamp
        totals_sample = []
        used_sample = []
        free_sample = []
        pct_sample = []
        info_sample = []

        # go across each partition and skip those that we can't access
        for part in disks:
            try:
                usage = psutil.disk_usage(part.mountpoint)
            except PermissionError:
                continue

            totals_sample.append(usage.total)
            used_sample.append(usage.used)
            free_sample.append(usage.free)
            pct_sample.append(usage.percent)

            info_sample.append({"device": part.device, "mountpoint": part.mountpoint, "fstype": part.fstype, "opts": part.opts})

        # Append per-sample vectors
        disk_space_totals.append(totals_sample)
        disk_space_used.append(used_sample)
        disk_space_free.append(free_sample)
        disk_space_used_pct.append(pct_sample)
        disk_infos.append(info_sample)

        if current_num_disks != old_num_detected_disks:
                print("\n\n     NUMBER OF DISKS HAS CHANGED!\n\n")
                print("old:", old_num_detected_disks)
                print("new:", current_num_disks)
                old_num_detected_disks = current_num_disks

        if now - start_time > data_save_interval:
                save_disk_data(data_dirname,times,num_detected_disks,disk_space_totals,disk_space_used,disk_space_free,disk_space_used_pct,disk_infos)

                # Reset buffers and timer
                times = []
                num_detected_disks = []
                disk_space_totals = []
                disk_space_used = []
                disk_space_free = []
                disk_space_used_pct = []
                disk_infos = []
                start_time = now


#############################################################
# MAIN CODE
#############################################################
if __name__ == '__main__':

    try:
        data_dirname = sys.argv[1]
    except:
        data_dirname = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'demo')

    if os.path.exists(data_dirname):
        pass
    else:
        os.makedirs(data_dirname)
    #print(data_dirname)
    disk_test(data_dirname)