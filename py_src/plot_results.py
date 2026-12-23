#!/usr/bin/python3
# -*- coding: utf-8 -*-

'''
plot_results.py

This script is intended to plot
the data captured by the test
scripts
'''


#############################################################
# IMPORT MODULES
#############################################################
import os
import csv
import sys
import time
import pandas as pd
import matplotlib.pyplot as plt


#############################################################
# USER INPUT
#############################################################
title_prefix = 'Rad Test '
plot_prefix = 'rad_test_'
save_plot = True


#############################################################
# SUPPORT FUNCTIONS
#############################################################
def find_and_load_data(keyword):

    # list data
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    dir_list = os.listdir(data_dir)
    dir_list.sort()
    if len(dir_list) > 1:
        try: dir_list.remove('demo')
        except: pass
    test_data_dir = dir_list[-1]

    selected_dir = os.path.join(data_dir,test_data_dir)
    data_file_list = os.listdir(selected_dir)

    print("\nUsing folder: " + str(selected_dir))
    print("    Loading csv files with keyword: " + keyword)

    the_files = []
    for filename in data_file_list:
        if keyword in filename and ".csv" in filename: the_files+=[filename]

    the_data = []
    for filename in the_files:
        print("        Loading: "+filename)
        try:
            df = pd.read_csv(os.path.join(selected_dir,filename))
            the_data+= [df]
        except (pd.errors.EmptyDataError, pd.errors.ParserError) as err:
            print(f"Skipping {filename}: {err}")

    result = pd.concat(the_data)
    result.sort_values(by=['time'], inplace=True)

    return result, selected_dir


#############################################################
# MAIN CODE
#############################################################

# Load and concatenate data
ram_data, selected_dir = find_and_load_data("ram")
ram_data_status = True

net_data, selected_dir = find_and_load_data("net")
net_data_status = True

cpu_data, selected_dir = find_and_load_data("cpu")
cpu_data_status = True

disk_data, selected_dir = find_and_load_data("disk")
disk_data_status = True


# Plot data
print("\n\nPlotting...")
n=0

if ram_data_status:
    # Plot RAM upsets and use
    n+=1
    plt.figure(n)
    ax1=plt.subplot(211)
    plt.title(title_prefix+'RAM Upsets and % Use')
    plt.plot(ram_data['time'], ram_data['ram_pct_used'], '-o', markersize=3)
    plt.ylabel('% Used')

    plt.subplot(212, sharex=ax1)
    plt.plot(ram_data['time'], ram_data['upsets'], '-o', markersize=3)
    plt.ylabel('Upsets')
    plt.xlabel('System time (s)')
    if save_plot == True:
        plt.savefig(os.path.join(selected_dir, plot_prefix+'ram_combined.png'))

if cpu_data_status:
    # Plot CPU use and temp
    n+=1
    plt.figure(n)
    ax1=plt.subplot(311)
    plt.plot(cpu_data['time'], cpu_data['cpu_pct_used'], '-o', markersize=3)
    plt.ylabel('% Used')
    plt.title(title_prefix+'CPU Temp and % Use')

    plt.subplot(312, sharex=ax1)
    plt.plot(cpu_data['time'], cpu_data['cpu_freq'], '-o', markersize=3)
    plt.ylabel('Freq (MHz)')

    plt.subplot(313, sharex=ax1)
    plt.plot(cpu_data['time'], cpu_data['cpu_temp'], '-o', markersize=3)
    plt.ylabel('Temp (C)')
    plt.xlabel('System time (s)')
    if save_plot == True:
        plt.savefig(os.path.join(selected_dir, plot_prefix+'cpu_combined.png'))

if disk_data_status:
    # Plot num disks
    n+=1
    plt.figure(n)
    ax1=plt.subplot(111)
    plt.plot(disk_data['time'], disk_data['num_detected_disks'], '-o', markersize=3)
    plt.ylabel('#')
    plt.title(title_prefix+'Number of Disks Detected')
    plt.xlabel('System time (s)')
    if save_plot == True:
        plt.savefig(os.path.join(selected_dir, plot_prefix+'disk_combined.png'))


if net_data_status:
    # Plot num adapters
    n+=1
    plt.figure(n)
    ax1=plt.subplot(111)
    plt.plot(net_data['time'], net_data['num_detected_adapters'], '-o', markersize=3)
    plt.ylabel('#')
    plt.title(title_prefix+'Number of Network Adapters Detected')
    plt.xlabel('System time (s)')
    if save_plot == True:
        plt.savefig(os.path.join(selected_dir, plot_prefix+'net_combined.png'))



plt.show()  # show plots

