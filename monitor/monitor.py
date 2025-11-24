import time
import psutil
import threading
import logging

logger = logging.getLogger(__name__)

class MetricsCollector:
    def __init__(self):
        self.metrics = {
            'timestamp': [],
            'cpu_usage': [],
            'memory_usage': [],
            'active_connections': [],
            'avg_latency': [],
            'throughput': [] # requests per second
        }
        self.lock = threading.Lock()
        self.running = False
        self.request_counts = [] # List of (timestamp, count) for throughput calculation
        self.latencies = [] # List of (timestamp, latency)

    def start_monitoring(self, interval=1):
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, args=(interval,), daemon=True)
        self.monitor_thread.start()

    def stop_monitoring(self):
        self.running = False
        if hasattr(self, 'monitor_thread'):
            self.monitor_thread.join(timeout=1)

    def record_latency(self, latency):
        with self.lock:
            self.latencies.append((time.time(), latency))

    def record_request(self):
        with self.lock:
            self.request_counts.append(time.time())

    def _monitor_loop(self, interval):
        while self.running:
            timestamp = time.time()
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            
            with self.lock:
                # Calculate avg latency for the last interval
                recent_latencies = [l for t, l in self.latencies if t > timestamp - interval]
                avg_lat = sum(recent_latencies) / len(recent_latencies) if recent_latencies else 0
                
                # Calculate throughput (requests in last interval)
                recent_requests = [t for t in self.request_counts if t > timestamp - interval]
                throughput = len(recent_requests) / interval

                # Clean up old data to prevent memory leak
                self.latencies = [x for x in self.latencies if x[0] > timestamp - 60]
                self.request_counts = [x for x in self.request_counts if x > timestamp - 60]

                self.metrics['timestamp'].append(timestamp)
                self.metrics['cpu_usage'].append(cpu)
                self.metrics['memory_usage'].append(mem)
                self.metrics['avg_latency'].append(avg_lat)
                self.metrics['throughput'].append(throughput)
                # Active connections will be updated by the load tester
            
            time.sleep(interval)

    def get_metrics(self):
        with self.lock:
            return self.metrics.copy()
