# spelunk

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-2EA44F?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

**A fast, zero-dependency Python CLI tool for exploring local networks, probing open TCP ports, and mapping active hosts.**

---

## Introduction

spelunk is a zero-dependency Python utility for network reconnaissance and diagnostics. Inspired by cave exploration, it uses raw OS sockets (AF_INET / SOCK_STREAM) from Python's standard library—free of heavy third-party wrappers—to analyze TCP handshakes, uncover exposed services, and audit local subnets.

> **Authorized Use Notice:** `spelunk` is intended for network administration, home-lab diagnostics, and authorized security testing only. Always obtain explicit permission before scanning networks or hosts you do not own.

---

## Key Features

- **TCP Connect Port Probing:** Uses non-blocking OS sockets (`socket.connect_ex`) with configurable timeouts to distinguish open ports from closed or firewall-filtered ports.
- **High-Speed Multithreading:** Leverages `concurrent.futures.ThreadPoolExecutor` to scan thousands of ports in seconds without stalling on dropped packets.
- **CIDR Subnet Discovery:** Parses single IPv4 addresses or CIDR blocks (e.g., `192.168.1.0/24`) via `ipaddress` to enumerate active devices across a LAN.
- **Automatic Service Mapping:** Resolves discovered port numbers to standard IANA service names (`SSH`, `HTTP`, `HTTPS`, `DNS`) using `socket.getservbyport`.
- **Structured Report Export:** Displays clean, color-coded terminal output and exports machine-readable `.json` reports for documentation or downstream scripts.
- **Zero External Dependencies:** Runs out of the box on Linux, macOS, and Windows using only built-in Python 3 modules.

---

## Architecture Overview

`spelunk` follows a modular pipeline: CLI inputs are validated and expanded into `(host, port)` target pairs, dispatched across a bounded worker thread pool, and aggregated into formatted terminal or JSON output.

```mermaid
flowchart LR
    A[CLI Input<br/>argparse] --> B[Target & Port Resolver<br/>ipaddress]
    B --> C[Thread Pool Dispatcher<br/>ThreadPoolExecutor]
    C --> D[TCP Socket Prober<br/>socket.connect_ex]
    D -->|return == 0| E[Service Lookup<br/>getservbyport]
    D -->|return != 0| F[Discard Closed/Filtered]
    E --> G[Result Aggregator<br/>CLI Table / JSON Export]
```

### Core Components

| Module / Layer | Responsibility | Standard Library |
| :--- | :--- | :--- |
| **CLI Parser** | Parses target IPs, port ranges, thread counts, timeouts, and output flags | `argparse` |
| **Target Expander** | Converts hostnames, single IPs, or CIDR subnets into iterable host lists | `ipaddress`, `socket` |
| **Scanner Engine** | Executes concurrent TCP `SYN` connection checks with strict socket cleanup (`with`) | `socket`, `concurrent.futures` |
| **Reporter** | Formats live findings in stdout and serializes structured scan artifacts | `json`, `datetime` |

---

## Installation

### Prerequisites

- **Python 3.10** or higher
- **Git**

### Clone the Repository

```bash
git clone [https://github.com/baolam1698/spelunk.git](https://github.com/baolam1698/spelunk.git)
cd spelunk
```

*(Optional)* Create a shell alias on Linux/macOS or PowerShell function on Windows so you can invoke `spelunk` directly from any directory:

```bash
# Linux / macOS (~/.bashrc or ~/.zshrc)
alias spelunk="python3 $(pwd)/spelunk.py"
```

```powershell
# Windows PowerShell ($PROFILE)
function spelunk { python "C:\path\to\spelunk\spelunk.py" @args }
```

---

## Running the Project

### 1. Scan Common Ports on a Single Host

```bash
python spelunk.py -t 192.168.1.1
```

### 2. Scan a Custom Port Range with Concurrency

```bash
python spelunk.py -t 192.168.1.1 -p 1-1024 --threads 100 --timeout 0.5
```

### 3. Sweep a Local `/24` Subnet and Export JSON

```bash
python spelunk.py -t 192.168.1.0/24 -p 22,80,443,8080 -o reports/lan_scan.json
```

### Example Output

```text
[*] Starting spelunk scan on 192.168.1.1 (ports: 1-1024, threads: 100, timeout: 0.5s)
[+] 192.168.1.1:22    OPEN   (ssh)
[+] 192.168.1.1:53    OPEN   (domain)
[+] 192.168.1.1:80    OPEN   (http)
[+] 192.168.1.1:443   OPEN   (https)

[✓] Scan completed in 1.42s — 4 open ports found.
```

---

## Environment Configuration

`spelunk` works without a `.env` file, but you can override default scanner behavior via environment variables when running automated or recurring checks:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SPELUNK_TIMEOUT` | `0.5` | Default socket connection timeout in seconds before treating a port as filtered/closed |
| `SPELUNK_THREADS` | `50` | Default maximum number of concurrent worker threads |
| `SPELUNK_OUTPUT_DIR` | `./reports` | Default directory for exported JSON scan reports |

> **OS Socket Limit Note:** On Linux/macOS, setting `--threads` above `500` may hit your shell's open file descriptor limit (`ulimit -n`). Keep `--threads` between `50` and `200` for reliable results on consumer routers.

---

## Directory Structure

```text
spelunk/
├── spelunk.py          # Main CLI entrypoint and TCP scanner engine
├── reports/            # Generated JSON scan outputs (ignored by Git)
├── tests/              # Unit tests for port parsing and socket probing
│   └── test_scanner.py
├── .gitignore          # Excludes __pycache__/, reports/, and local artifacts
├── LICENSE             # MIT License
└── README.md           # Project documentation
```

---

## Contributing Guidelines

Contributions, bug reports, and feature ideas are welcome:

1. **Fork** the repository and create a new branch from `main`:
   ```bash
   git checkout -b feat/banner-grabbing
   ```
2. **Follow code standards:** Keep dependencies restricted to the Python standard library, include type hints, and adhere to PEP 8 formatting.
3. **Test your changes:** Verify scans against `127.0.0.1` or an isolated lab subnet before submitting.
4. **Open a Pull Request** with a clear description of the change and sample terminal output.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

