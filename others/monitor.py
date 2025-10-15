# monitor.py (最终版：计算绝对值、峰值、平均值及系统总资源占比)
import sys
from pathlib import Path
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(str(Path(__file__).parent.parent))


import psutil
import subprocess
import time
import sys
import os
from tools.const import SATELLITE_NUMBER,STATION_NUMBER,TARGET_NUMBER
# --- 新增：在脚本开始时获取系统信息 ---
# 获取总物理内存 (RAM) 大小，单位为字节
TOTAL_SYSTEM_MEMORY = psutil.virtual_memory().total
# 获取CPU逻辑核心数 (包括超线程)，这是计算CPU占用率的正确基准
LOGICAL_CPU_COUNT = psutil.cpu_count(logical=True)

class Tee:
    def __init__(self, filename):
        self.file = open(filename, 'w', encoding='utf-8')
        self.stdout = sys.stdout
    
    def write(self, message):
        self.stdout.write(message)  # 控制台输出
        self.file.write(message)    # 文件写入
    
    def flush(self):
        self.stdout.flush()
        self.file.flush()



def monitor_and_run(cmd_list,path):
    """
    运行一个命令并监控其整个进程树的资源使用情况。
    """
    try:
        main_process_handle = subprocess.Popen(cmd_list, creationflags=subprocess.CREATE_NEW_CONSOLE)
        parent = psutil.Process(main_process_handle.pid)
    except (FileNotFoundError, psutil.NoSuchProcess) as e:
        print(f"错误：无法启动或找到进程。请检查路径是否正确。\n详细信息: {e}")
        return None
    
    cpu_usage_history = []
    memory_usage_history = []
    peak_cpu_percent = 0.0
    peak_memory_rss = 0
    
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("="*50)
        f.write(f"开始监控进程树 (主进程 PID: {parent.pid})...")
        f.write(f"系统配置: {LOGICAL_CPU_COUNT} 个逻辑CPU核心, {TOTAL_SYSTEM_MEMORY / 1024 / 1024 / 1024:.2f} GB 总内存")
        f.write("="*50)

    parent.cpu_percent(interval=None)
    
    try:
        while parent.is_running() and main_process_handle.poll() is None:
            total_cpu_percent = 0.0
            total_memory_rss = 0
            
            try:
                total_cpu_percent += parent.cpu_percent(interval=None)
                total_memory_rss += parent.memory_info().rss
            except psutil.NoSuchProcess:
                pass

            children = parent.children(recursive=True)
            for child in children:
                try:
                    total_cpu_percent += child.cpu_percent(interval=0.01)
                    total_memory_rss += child.memory_info().rss
                except psutil.NoSuchProcess:
                    continue
            
            cpu_usage_history.append(total_cpu_percent)
            memory_usage_history.append(total_memory_rss)
            
            peak_cpu_percent = max(peak_cpu_percent, total_cpu_percent)
            peak_memory_rss = max(peak_memory_rss, total_memory_rss)

            # --- 新增：在实时监控中也加入系统占比显示 ---
            # 计算相对于系统总CPU的占用率 (0-100%)
            cpu_percent_of_total = total_cpu_percent / LOGICAL_CPU_COUNT
            # 计算相对于系统总内存的占用率 (0-100%)
            mem_percent_of_total = (total_memory_rss / TOTAL_SYSTEM_MEMORY) * 100
            with open(path, "a", encoding="utf-8", newline="") as f:
                f.write(f"\r[监控中] 进程CPU: {total_cpu_percent:6.2f}% (系统总计: {cpu_percent_of_total:.2f}%) | 进程内存: {total_memory_rss / 1024 / 1024:6.2f}MB (系统总计: {mem_percent_of_total:.2f}%)")
            
            time.sleep(1)

    except (psutil.NoSuchProcess, KeyboardInterrupt):
        pass
    finally:
        if main_process_handle.poll() is None:
            for child in parent.children(recursive=True):
                try: child.kill()
                except psutil.NoSuchProcess: pass
            try: parent.kill()
            except psutil.NoSuchProcess: pass
        with open(path, "a", encoding="utf-8", newline="") as f:
            f.write("\n" + "="*50)
            f.write("监控结束。")
            f.write("="*50)

    avg_cpu = sum(cpu_usage_history) / len(cpu_usage_history) if cpu_usage_history else 0
    avg_memory = sum(memory_usage_history) / len(memory_usage_history) if memory_usage_history else 0

    return {
        "avg_cpu": avg_cpu,
        "peak_cpu": peak_cpu_percent,
        "avg_memory_bytes": avg_memory,
        "peak_memory_bytes": peak_memory_rss,
    }

if __name__ == "__main__":
    # sys.stdout = Tee('monitor.txt')
    # sys.stderr = sys.stdout  # 重定向错误输出
    sys.stdout.reconfigure(encoding='utf-8')
    sys.path.append(str(Path(__file__).parent.parent))
    base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),"..", "output")
    base_path = os.path.join(base_dir,f"sat{SATELLITE_NUMBER}_gs{STATION_NUMBER}_tar{TARGET_NUMBER}.txt")
    python_executable = sys.executable 
    script_path = r"C:\Users\23597\Desktop\Others\code\new\3.0\satellite_scheduling\main\main.py"
    command_to_run = [python_executable, script_path]
    
    if not os.path.exists(script_path):
        print(f"错误：找不到指定的脚本文件，请检查路径是否正确。\n路径: {script_path}")
    else:
        final_results = monitor_and_run(command_to_run,base_path)
        
        if final_results:
            # --- 1. 计算绝对值 (单位换算) ---
            avg_mem_mb = final_results["avg_memory_bytes"] / 1024 / 1024
            peak_mem_mb = final_results["peak_memory_bytes"] / 1024 / 1024

            # --- 2. 计算相对于系统总资源的比例 ---
            # 平均CPU占用相对于系统总CPU的比例
            avg_cpu_percent_of_total = final_results['avg_cpu'] / LOGICAL_CPU_COUNT
            # 峰值CPU占用相对于系统总CPU的比例
            peak_cpu_percent_of_total = final_results['peak_cpu'] / LOGICAL_CPU_COUNT
            
            # 平均内存占用相对于系统总内存的比例
            avg_mem_percent_of_total = (final_results['avg_memory_bytes'] / TOTAL_SYSTEM_MEMORY) * 100
            # 峰值内存占用相对于系统总内存的比例
            peak_mem_percent_of_total = (final_results['peak_memory_bytes'] / TOTAL_SYSTEM_MEMORY) * 100
            
            # --- 3. 格式化输出最终报告 ---
            with open(base_path, "a", encoding="utf-8", newline="") as f:
                f.write("\n\n" + "#" * 20 + " 最终性能报告 " + "#" * 20)

                f.write("\n--- [ 进程树绝对资源占用 ] ---")
                f.write(f"  CPU 占用率 (平均值): {final_results['avg_cpu']:.2f} %  (多核累加值)")
                f.write(f"  CPU 占用率 (峰  值): {final_results['peak_cpu']:.2f} %  (多核累加值)")
                f.write("-" * 35)
                f.write(f"  内存占用 (平均值): {avg_mem_mb:.2f} MB")
                f.write(f"  内存占用 (峰  值): {peak_mem_mb:.2f} MB")

                f.write("\n--- [ 相对于电脑总资源的占用比例 ] ---")
                f.write(f"  占总CPU性能比例 (平均值): {avg_cpu_percent_of_total:.2f} %")
                f.write(f"  占总CPU性能比例 (峰  值): {peak_cpu_percent_of_total:.2f} %")
                f.write("-" * 35)
                f.write(f"  占总物理内存比例 (平均值): {avg_mem_percent_of_total:.2f} %")
                f.write(f"  占总物理内存比例 (峰  值): {peak_mem_percent_of_total:.2f} %")

                f.write("\n--- [ 电脑系统配置 (计算基准) ] ---")
                f.write(f"  逻辑CPU核心数: {LOGICAL_CPU_COUNT} 个")
                f.write(f"  总物理内存 (RAM): {TOTAL_SYSTEM_MEMORY / 1024 / 1024 / 1024:.2f} GB")
                
                f.write("\n" + "#" * 53)