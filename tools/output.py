import os
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
from matplotlib.patches import PathPatch
from matplotlib.text import TextPath
from matplotlib.font_manager import FontProperties
import matplotlib.ticker as mticker
import matplotlib.dates as mdates
from svgpath2mpl import parse_path
import xml.etree.ElementTree as ET
import matplotlib.transforms as transforms
import matplotlib.pyplot

from cycler import cycler
from matplotlib import patches, ticker
import matplotlib.colors as mcolor
import textwrap
import csv
# from tools.const import SATELLITE_NUMBER,TARGET_NUMBER,STATION_NUMBER
def create_numbered_folder(base_name):
    base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),"..", "output")
    base_path = os.path.join(base_dir,base_name)

    if not os.path.exists(base_path):
        os.makedirs(base_path)
        return base_name
    
    counter = 1
    while True:
        new_path = os.path.join(base_dir, f"{base_name}_({counter})")
        if not os.path.exists(new_path):
            os.makedirs(new_path)
            return f"{base_name}_({counter})"
        counter += 1

def print_csv(greedy_events,scheduled_events,optimized_events,random_events,multi):
    from main import a,b,c,d
    TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION=a,b,c,d
    if multi:
        path=create_numbered_folder(f"sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}")
    else:
        path=f"sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}"
        os.makedirs(f"output/sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}", exist_ok=True)

    name=f"sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}.csv"

    csv_name = os.path.join(os.path.dirname(os.path.abspath(__file__)),"..", "output",path,name)

    # return csv_name
    with open(csv_name, "w", encoding="utf-8", newline="") as f:
        fieldnames = ["number","method","target", "latency"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for _, events_list in greedy_events.items():
            for a in events_list:
                row = {
                    "number":SATELLITE_NUMBER,
                    "method": "B1",
                    "target": a.target,
                    "latency": a.latency
                }
                writer.writerow(row)

    print("greedy_events finished")

    with open(csv_name, "a", encoding="utf-8", newline="") as f:
        fieldnames = ["number","method","target", "latency"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        for _, events_list in scheduled_events.items():
            for a in events_list:
                row = {
                    "number":SATELLITE_NUMBER,
                    "method": "B2",
                    "target": a.target,
                    "latency": a.latency
                }
                writer.writerow(row)

    print("scheduled_events finished")

    with open(csv_name, "a", encoding="utf-8", newline="") as f:
        fieldnames = ["number","method","target", "latency"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        # writer.writeheader()
        for a in optimized_events:
            row = {
                "number":SATELLITE_NUMBER,
                "method": "Argos",
                "target": a.target,
                "latency": a.latency
            }
            writer.writerow(row)
    
    print("optimized_events finished")

    with open(csv_name, "a", encoding="utf-8", newline="") as f:
        fieldnames = ["number","method","target", "latency"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        for _, events_list in random_events.items():
            for a in events_list:
                row = {
                    "number":SATELLITE_NUMBER,
                    "method": "B3",
                    "target": a.target,
                    "latency": a.latency
                }
                writer.writerow(row)

    print("random_eventss finished")

    # with open(csv_name, "a", encoding="utf-8", newline="") as f:
    #     fieldnames = ["number","method","target", "latency"]
    #     writer = csv.DictWriter(f, fieldnames=fieldnames)
    #     # writer.writeheader()
    #     for a in optimized_events2:
    #         row = {
    #             "number":SATELLITE_NUMBER,
    #             "method": "B0",
    #             "target": a.target,
    #             "latency": a.latency
    #         }
    #         writer.writerow(row)
    return path,name




def print_figure(path,name):
    from main import a,b,c,d
    TARGET_NUMBER,SATELLITE_NUMBER,STATION_NUMBER,SINGLE_CONSTELLATION=a,b,c,d
    plt.close('all')
    linestyle_str = [
     ('solid', 'solid'),      # Same as (0, ()) or '-'
     ('dotted', 'dotted'),    # Same as (0, (1, 1)) or ':'
     ('dashed', 'dashed'),    # Same as '--'
     ('dashdot', 'dashdot')]  # Same as '-.'

    linestyle_tuple = [
        ('loosely dotted',        (0, (1, 10))),
        ('dotted',                (0, (1, 1))),
        ('densely dotted',        (0, (1, 1))),
        ('long dash with offset', (5, (10, 3))),
        ('loosely dashed',        (0, (5, 10))),
        ('dashed',                (0, (5, 5))),
        ('densely dashed',        (0, (5, 1))),

        ('loosely dashdotted',    (0, (3, 10, 1, 10))),
        ('dashdotted',            (0, (3, 5, 1, 5))),
        ('densely dashdotted',    (0, (3, 1, 1, 1))),

        ('dashdotdotted',         (0, (3, 5, 1, 5, 1, 5))),
        ('loosely dashdotdotted', (0, (3, 10, 1, 10, 1, 10))),
        ('densely dashdotdotted', (0, (3, 1, 1, 1, 1, 1)))]

    # ['#3853a4', '#146533', '#ed1f24', '#708191', '#faa51a', '#b9519f']
    # ['#F27970', '#BB9727',  '#54B345', '#32B897', '#05B9E2', '#8983BF']
    palette = ['#EE6677', '#4477AA', '#8ECFC9', '#FFBE7A', '#BEB8DC', '#E7DAD2']
    patterns = ["", "/" , "\\" , "x", ".", "o"] #  "|" , "-" , "+" , "x", "o", "O", ".", "*" ]
    linestyles = ['-', '--', ':', '-.', (0, (3, 1, 1, 1, 1, 1)), (5, (10, 3))]
    markers = ['v', '*', '.', 's', '1', 'x']

    plt.rcParams["figure.constrained_layout.use"] = True

    plt.rcParams['figure.figsize'] = [4.0, 3.0]
    plt.rcParams['figure.dpi'] = 80
    plt.rcParams['savefig.dpi'] = 100

    plt.rcParams['font.size'] = 18
    plt.rcParams["font.family"] = "Arial"
    plt.rcParams['legend.fontsize'] = 'medium'
    plt.rcParams['legend.facecolor'] = 'white'
    plt.rcParams['legend.edgecolor'] = 'white'
    plt.rcParams['legend.framealpha'] = 0.9
    plt.rcParams['figure.titlesize'] = 'medium'
    plt.rcParams['grid.linestyle'] = '--'
    plt.rcParams['xtick.direction'] = 'in'
    plt.rcParams['ytick.direction'] = 'in'

    plt.rcParams['axes.prop_cycle'] = cycler(color=palette) + cycler(linestyle=linestyles)
    transparency = 0.5

    def get_transparent_color(color):
        c = mcolor.hex2color(color)
        c = tuple(map(lambda x: x*transparency + (1.0-transparency), mcolor.hex2color(c)))
        hex_color = '#{:02X}{:02X}{:02X}'.format(int(c[0] * 255), int(c[1] * 255), int(c[2] * 255))
        return hex_color

    # `colors` for border lines and `colors_fill` for filled areas
    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    colors_fill = list(map(get_transparent_color, colors))


    csv_name = os.path.join(os.path.dirname(os.path.abspath(__file__)),"..", "output",path,name)
    df = pd.read_csv(csv_name)

    # 系统名称及对应索引
    # sys = ['Ours', 'RC', 'B1', 'B2', 'B3']
    # # sys = ['Argos', 'Real cases', 'Baseline 1', 'Baseline 2', 'Baseline 3']
    # sys_idx = ['argos', 'real', 'bl1', 'bl2', 'bl3']
    # sys = ['Ours', 'B1','B2']
    # sys_idx = ['Argos', 'B1','B2']
    

    # 每组星座数量（三个不同条件）
    signal_split = []
    for i in range(4):
        signal_split.append(SATELLITE_NUMBER)
    # signal_names = []
    # signal_names.append("sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}")
    # signal_names.append("sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}")
    # signal_split = [44]
    # signal_names = ['all constellations']

    # 可视化样式（需自行定义或替换为已有值）

    # 生成三张图，每张图对应一种星座数量
    for idx, signal_val in enumerate(signal_split):
        if(idx<=1):
            sys = ['Ours','B1','B2','B3']
            sys_idx = ['Argos','B1','B2','B3']
        else:
            sys = ['Ours','B1','B2']
            sys_idx = ['Argos','B1','B2']
        fig, ax = plt.subplots()
        fig.set_size_inches((4, 2))

        x = np.arange(len(sys_idx))
        y = []
        ye = []

        # 取每个系统在当前signal条件下的值
        for s in sys_idx:
            data = df[(df['method'] == s) & (df['number'] == signal_val)]
            y.append(data['latency'].mean())
            ye.append(data['latency'].std())

        # 绘制bar
        bars = ax.bar(x, y, width=0.8, edgecolor=[colors[i] for i in range(len(sys_idx))],
                    hatch=[patterns[i] for i in range(len(sys_idx))],
                    facecolor='white', linewidth=2)

        # 加颜色填充
        for bar, fill_color in zip(bars, colors_fill):
            bar.set_facecolor(fill_color)

        # 误差线
        if (idx%2==1):
            ax.errorbar(x, y, ye, elinewidth=2, linestyle='none', capsize=7, color='black')

        # 设置标签
        ax.set_xticks(x)
        ax.set_xticklabels(sys, rotation=0)
        if(idx<=1):
            ax.set_yticks(np.arange(0, 25000, 7000))
        else:
            ax.set_yticks(np.arange(0, 9000, 3000))
        ax.set_ylabel("Orbital moving\nlatency(seconds) ")

        # ax.set_title(f'sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}')

        ax.grid(axis='y')

        # if idx:
        #     ax.text(1, 20, 'N/A', horizontalalignment='center')

        figure_path=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..", "output",path,f"answer_sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}_{idx}.png")
        fig.savefig(figure_path)
        # fig.close()
        # 图例只加在第一张图上
        # if idx == 0:
        #     ax.legend(sys, bbox_to_anchor=(0, 1.1, 1, 0.15), loc='upper center',
        #               frameon=False, ncol=6, mode="expand", borderaxespad=0,
        #               handlelength=1.8, handletextpad=0.3)

        # 保存
    
    # plt.show()
    plt.close('all')
    return

    