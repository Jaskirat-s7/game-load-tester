# Game Server Load Testing & Performance Benchmarking Tool

A powerful, automated load testing framework designed to stress-test multiplayer game servers. This tool simulates 1,000+ concurrent clients, generates realistic gameplay patterns, and provides real-time performance monitoring.

## Features

-   **High-Scale Simulation**: Capable of simulating 1,000+ concurrent game clients using Python threading.
-   **Realistic Behavior**: Bots simulate realistic gameplay patterns including movement, combat actions, and idle times.
-   **Real-time Dashboard**: Live visualization of Server Latency, Throughput, CPU, and Memory usage using Matplotlib.
-   **Automated Reporting**: Generates detailed Markdown reports with performance analysis and pass/fail criteria.
-   **Customizable**: Easy to extend `GameBot` class to match your specific game protocol.

## Project Structure

-   `server/`: Contains the dummy game server implementation.
-   `client/`: Contains the `GameBot` class for simulating clients.
-   `monitor/`: Metrics collection and Dashboard implementation.
-   `report/`: Automated report generation logic.
-   `load_test.py`: The main entry point for running load tests.

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/Jaskirat-s7/game-load-tester.git
    cd game-load-tester
    ```

2.  Install dependencies:
    ```bash
    pip install matplotlib psutil
    ```

## Usage

### 1. Start the Game Server
You can use the included dummy server for testing, or point the load tester to your own server.
```bash
python3 server/server.py
```

### 2. Run the Load Test
Open a new terminal and run the load tester.
```bash
python3 load_test.py --clients 50 --duration 30 --ramp-up 10 --gui
```

**Arguments:**
-   `--host`: Target server host (default: 127.0.0.1)
-   `--port`: Target server port (default: 9999)
-   `--clients`: Number of concurrent clients to simulate.
-   `--duration`: Test duration in seconds.
-   `--ramp-up`: Time in seconds to ramp up to full load.
-   `--gui`: Enable the real-time dashboard.

## License

This project is open source and available under the [MIT License](LICENSE).
