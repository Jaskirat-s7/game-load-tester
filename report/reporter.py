import os
import time
import statistics

def generate_report(metrics, output_dir='.'):
    report_path = os.path.join(output_dir, 'load_test_report.md')
    
    if not metrics['timestamp']:
        with open(report_path, 'w') as f:
            f.write("# Load Test Report\n\nNo data collected.")
        return

    duration = metrics['timestamp'][-1] - metrics['timestamp'][0]
    avg_latency = statistics.mean(metrics['avg_latency'])
    max_latency = max(metrics['avg_latency'])
    avg_throughput = statistics.mean(metrics['throughput'])
    max_cpu = max(metrics['cpu_usage'])
    max_mem = max(metrics['memory_usage'])
    
    report_content = f"""# Game Server Load Test Report

**Date:** {time.ctime()}
**Duration:** {duration:.2f} seconds

## Summary
- **Average Latency:** {avg_latency:.2f} ms
- **Max Latency:** {max_latency:.2f} ms
- **Average Throughput:** {avg_throughput:.2f} req/s
- **Peak CPU Usage:** {max_cpu:.1f}%
- **Peak Memory Usage:** {max_mem:.1f}%

## Performance Analysis
"""
    
    if avg_latency > 100:
        report_content += "- [WARNING] Average latency exceeded 100ms. Server might be struggling.\n"
    else:
        report_content += "- [PASS] Average latency is within acceptable limits (<100ms).\n"
        
    if max_cpu > 80:
        report_content += "- [WARNING] CPU usage peaked above 80%. Consider optimizing CPU-bound tasks.\n"
    
    report_content += "\n## Detailed Metrics\n"
    report_content += "| Time (s) | Latency (ms) | Throughput (req/s) | CPU (%) | Memory (%) |\n"
    report_content += "|---|---|---|---|---|\n"
    
    start_time = metrics['timestamp'][0]
    for i in range(0, len(metrics['timestamp']), 5): # Sample every 5th data point to keep table short
        t = metrics['timestamp'][i] - start_time
        l = metrics['avg_latency'][i]
        tp = metrics['throughput'][i]
        c = metrics['cpu_usage'][i]
        m = metrics['memory_usage'][i]
        report_content += f"| {t:.1f} | {l:.1f} | {tp:.1f} | {c:.1f} | {m:.1f} |\n"

    with open(report_path, 'w') as f:
        f.write(report_content)
        
    print(f"Report generated at: {os.path.abspath(report_path)}")
