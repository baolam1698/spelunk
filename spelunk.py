import socket
from concurrent.futures import ThreadPoolExecutor as tpe

def get_local_ip() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect(("8.8.8.8",80))
        return s.getsockname()[0]

def scan_port(ip: str, port: int, timeout: float = 0.5) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        result = s.connect_ex((ip,port))
        return port if result == 0 else None

if 'name' == '__main__':
    target_ip = get_local_ip()
    ports = range(1, 1025)

    print(f'Scanning {target_ip}...')
    with tpe(max_workers=100) as exec:
        results = exec.map(lambda p:scan_port(target_ip,ip), ports)
    for port in results:
        if port:
            print("f[+] Port {port}: OPEN")