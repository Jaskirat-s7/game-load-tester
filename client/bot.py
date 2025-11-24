import socket
import json
import time
import random
import logging
import threading

logger = logging.getLogger(__name__)

class GameBot:
    def __init__(self, bot_id, host='127.0.0.1', port=9999):
        self.bot_id = bot_id
        self.host = host
        self.port = port
        self.sock = None
        self.connected = False
        self.running = False
        self.metrics = [] # Store (timestamp, latency)

    def connect(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            self.connected = True
            # logger.info(f"Bot {self.bot_id} connected")
            return True
        except Exception as e:
            logger.error(f"Bot {self.bot_id} connection failed: {e}")
            return False

    def send_message(self, msg_type, payload=None):
        if not self.connected:
            return None
        
        message = {'type': msg_type, 'id': self.bot_id, 'timestamp': time.time()}
        if payload:
            message.update(payload)
            
        try:
            start_time = time.time()
            self.sock.sendall(json.dumps(message).encode('utf-8'))
            response_data = self.sock.recv(1024)
            end_time = time.time()
            
            latency = (end_time - start_time) * 1000 # ms
            self.metrics.append({'timestamp': end_time, 'latency': latency, 'type': msg_type})
            
            return json.loads(response_data.decode('utf-8'))
        except Exception as e:
            logger.error(f"Bot {self.bot_id} send error: {e}")
            self.connected = False
            return None

    def run_behavior(self, duration=10):
        if not self.connect():
            return

        self.running = True
        self.send_message('LOGIN')
        
        start_time = time.time()
        while self.running and (time.time() - start_time < duration):
            action = random.choice(['MOVE', 'ACTION', 'PING'])
            
            if action == 'MOVE':
                pos = {'x': random.randint(0, 100), 'y': random.randint(0, 100)}
                self.send_message('MOVE', {'pos': pos})
            elif action == 'ACTION':
                self.send_message('ACTION', {'action': 'attack'})
            elif action == 'PING':
                self.send_message('PING')
                
            time.sleep(random.uniform(0.1, 0.5)) # Simulate human reaction time / tick rate

        self.disconnect()

    def disconnect(self):
        if self.sock:
            self.sock.close()
        self.connected = False
        self.running = False
        # logger.info(f"Bot {self.bot_id} disconnected")
