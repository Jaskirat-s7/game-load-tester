import socket
import threading
import json
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class GameServer:
    def __init__(self, host='0.0.0.0', port=9999):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.clients = {}  # Map client_address -> connection
        self.running = False
        self.lock = threading.Lock()

    def start(self):
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5000) # High backlog for load testing
        self.running = True
        logger.info(f"Game Server started on {self.host}:{self.port}")

        try:
            while self.running:
                client_sock, address = self.server_socket.accept()
                threading.Thread(target=self.handle_client, args=(client_sock, address), daemon=True).start()
        except Exception as e:
            logger.error(f"Server error: {e}")
        finally:
            self.stop()

    def stop(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        logger.info("Server stopped.")

    def handle_client(self, client_sock, address):
        logger.debug(f"New connection from {address}")
        with self.lock:
            self.clients[address] = client_sock
        
        try:
            while self.running:
                data = client_sock.recv(1024)
                if not data:
                    break
                
                # Simple protocol: Expect JSON
                try:
                    message = json.loads(data.decode('utf-8'))
                    response = self.process_message(message)
                    if response:
                        client_sock.sendall(json.dumps(response).encode('utf-8'))
                except json.JSONDecodeError:
                    logger.warning(f"Invalid JSON from {address}")
                    
        except ConnectionResetError:
            pass
        except Exception as e:
            logger.error(f"Error handling client {address}: {e}")
        finally:
            with self.lock:
                if address in self.clients:
                    del self.clients[address]
            client_sock.close()
            logger.debug(f"Connection closed for {address}")

    def process_message(self, message):
        # Simulate some game logic processing time
        # time.sleep(0.001) 
        
        msg_type = message.get('type')
        if msg_type == 'LOGIN':
            return {'status': 'OK', 'message': 'Welcome'}
        elif msg_type == 'MOVE':
            return {'status': 'OK', 'pos': message.get('pos')}
        elif msg_type == 'ACTION':
            return {'status': 'OK', 'result': 'Action processed'}
        elif msg_type == 'PING':
            return {'status': 'PONG', 'timestamp': time.time()}
        else:
            return {'status': 'ERROR', 'message': 'Unknown command'}

if __name__ == "__main__":
    server = GameServer()
    server.start()
