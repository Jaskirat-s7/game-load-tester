import matplotlib.pyplot as plt
import matplotlib.animation as animation
import logging

logger = logging.getLogger(__name__)

class Dashboard:
    def __init__(self, monitor):
        self.monitor = monitor
        self.fig, self.axs = plt.subplots(2, 2, figsize=(12, 8))
        self.fig.suptitle('Game Server Load Test Real-time Metrics')
        
        self.ax_latency = self.axs[0, 0]
        self.ax_throughput = self.axs[0, 1]
        self.ax_cpu = self.axs[1, 0]
        self.ax_mem = self.axs[1, 1]
        
    def update(self, frame):
        metrics = self.monitor.get_metrics()
        
        timestamps = metrics['timestamp']
        if not timestamps:
            return
            
        # Relative time
        start_time = timestamps[0]
        times = [t - start_time for t in timestamps]
        
        self.ax_latency.clear()
        self.ax_latency.plot(times, metrics['avg_latency'], label='Avg Latency (ms)', color='orange')
        self.ax_latency.set_title('Latency')
        self.ax_latency.set_ylabel('ms')
        self.ax_latency.legend(loc='upper right')
        
        self.ax_throughput.clear()
        self.ax_throughput.plot(times, metrics['throughput'], label='Throughput (req/s)', color='blue')
        self.ax_throughput.set_title('Throughput')
        self.ax_throughput.set_ylabel('Req/s')
        self.ax_throughput.legend(loc='upper right')
        
        self.ax_cpu.clear()
        self.ax_cpu.plot(times, metrics['cpu_usage'], label='CPU Usage (%)', color='red')
        self.ax_cpu.set_title('System CPU')
        self.ax_cpu.set_ylabel('%')
        self.ax_cpu.set_ylim(0, 100)
        self.ax_cpu.legend(loc='upper right')
        
        self.ax_mem.clear()
        self.ax_mem.plot(times, metrics['memory_usage'], label='Memory Usage (%)', color='green')
        self.ax_mem.set_title('System Memory')
        self.ax_mem.set_ylabel('%')
        self.ax_mem.set_ylim(0, 100)
        self.ax_mem.legend(loc='upper right')

    def show(self):
        ani = animation.FuncAnimation(self.fig, self.update, interval=1000)
        plt.tight_layout()
        plt.show()
