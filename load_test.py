import concurrent.futures
import threading
import time
import logging
import argparse
from client.bot import GameBot
from monitor.monitor import MetricsCollector
from monitor.dashboard import Dashboard
from report.reporter import generate_report

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LoadTester:
    def __init__(self, target_host, target_port, num_clients, duration, ramp_up_time):
        self.target_host = target_host
        self.target_port = target_port
        self.num_clients = num_clients
        self.duration = duration
        self.ramp_up_time = ramp_up_time
        self.monitor = MetricsCollector()
        self.active_bots = 0

    def run_bot(self, bot_id):
        bot = GameBot(bot_id, self.target_host, self.target_port)
        # Monkey patch bot to record metrics to our collector
        original_send = bot.send_message
        
        def measured_send(msg_type, payload=None):
            self.monitor.record_request()
            return original_send(msg_type, payload)
            
        bot.send_message = measured_send
        
        # Also capture latency from bot metrics if needed, but bot records its own latency
        # For simplicity, we can just let the bot run and collect its metrics at the end
        # OR we can have the bot push to the monitor. 
        # Let's modify bot to push to monitor in real-time for the dashboard?
        # Actually, let's just use the monitor's record_latency in the monkey patch
        
        def measured_send_with_latency(msg_type, payload=None):
            if not bot.connected:
                return None
            
            message = {'type': msg_type, 'id': bot.bot_id, 'timestamp': time.time()}
            if payload:
                message.update(payload)
                
            try:
                start_time = time.time()
                bot.sock.sendall(json.dumps(message).encode('utf-8'))
                response_data = bot.sock.recv(1024)
                end_time = time.time()
                
                latency = (end_time - start_time) * 1000 # ms
                self.monitor.record_latency(latency)
                self.monitor.record_request()
                
                return json.loads(response_data.decode('utf-8'))
            except Exception as e:
                # logger.error(f"Bot {bot.bot_id} send error: {e}")
                bot.connected = False
                return None

        bot.send_message = measured_send_with_latency
        
        bot.run_behavior(self.duration)
        return bot.metrics

    def start(self):
        logger.info(f"Starting load test with {self.num_clients} clients over {self.ramp_up_time}s ramp-up.")
        self.monitor.start_monitoring()
        
        # Start Dashboard in a separate thread/process? 
        # Matplotlib usually needs main thread. 
        # So we might need to run load test in a thread and dashboard in main.
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.num_clients) as executor:
            futures = []
            start_time = time.time()
            
            for i in range(self.num_clients):
                # Ramp up delay
                delay = (i / self.num_clients) * self.ramp_up_time
                time.sleep(delay) # This blocks the main loop, but that's fine for ramp up
                
                future = executor.submit(self.run_bot, i)
                futures.append(future)
                
                with self.monitor.lock:
                    self.monitor.metrics['active_connections'].append(i + 1)
            
            # Wait for all bots to finish
            for future in concurrent.futures.as_completed(futures):
                pass
                
        self.monitor.stop_monitoring()
        logger.info("Load test completed.")
        
        # Generate Report
        generate_report(self.monitor.get_metrics())

if __name__ == "__main__":
    import json # re-import needed for monkey patch if not in scope, but it is in bot.py
    
    parser = argparse.ArgumentParser(description='Game Server Load Tester')
    parser.add_argument('--host', default='127.0.0.1', help='Target server host')
    parser.add_argument('--port', type=int, default=9999, help='Target server port')
    parser.add_argument('--clients', type=int, default=50, help='Number of concurrent clients')
    parser.add_argument('--duration', type=int, default=30, help='Duration of test in seconds')
    parser.add_argument('--ramp-up', type=int, default=10, help='Ramp up time in seconds')
    parser.add_argument('--gui', action='store_true', help='Show real-time dashboard')
    
    args = parser.parse_args()
    
    tester = LoadTester(args.host, args.port, args.clients, args.duration, args.ramp_up)
    
    if args.gui:
        # If GUI is requested, we need to run the test in a separate thread
        # and keep the main thread for the dashboard
        test_thread = threading.Thread(target=tester.start)
        test_thread.start()
        
        dashboard = Dashboard(tester.monitor)
        dashboard.show()
        
        test_thread.join()
    else:
        tester.start()
