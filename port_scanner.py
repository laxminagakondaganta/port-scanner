#!/usr/bin/env python3
"""
Port Scanner - A multi-threaded port scanner tool
Scans TCP ports on a target host to identify open ports
"""

import socket
import sys
import argparse
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Tuple

class PortScanner:
    def __init__(self, target: str, timeout: float = 1.0, max_threads: int = 100):
        """
        Initialize the port scanner
        
        Args:
            target: Target hostname or IP address
            timeout: Connection timeout in seconds
            max_threads: Maximum number of concurrent threads
        """
        self.target = target
        self.timeout = timeout
        self.max_threads = max_threads
        self.open_ports = []
        self.lock = threading.Lock()
        
    def resolve_target(self) -> str:
        """Resolve hostname to IP address"""
        try:
            ip = socket.gethostbyname(self.target)
            return ip
        except socket.gaierror:
            print(f"Error: Could not resolve hostname '{self.target}'")
            sys.exit(1)
    
    def scan_port(self, port: int) -> Tuple[int, bool]:
        """
        Scan a single port
        
        Args:
            port: Port number to scan
            
        Returns:
            Tuple of (port, is_open)
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        
        try:
            result = sock.connect_ex((self.target, port))
            if result == 0:
                return (port, True)
            return (port, False)
        except socket.error:
            return (port, False)
        finally:
            sock.close()
    
    def scan_ports(self, ports: List[int], verbose: bool = False) -> List[int]:
        """
        Scan multiple ports using threading
        
        Args:
            ports: List of port numbers to scan
            verbose: Print progress for each port
            
        Returns:
            List of open port numbers
        """
        self.open_ports = []
        total_ports = len(ports)
        
        print(f"Scanning {total_ports} ports on {self.target}...")
        print(f"Timeout: {self.timeout}s | Threads: {self.max_threads}\n")
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=self.max_threads) as executor:
            futures = {executor.submit(self.scan_port, port): port for port in ports}
            
            for future in futures:
                port, is_open = future.result()
                if is_open:
                    with self.lock:
                        self.open_ports.append(port)
                    if verbose:
                        print(f"Port {port}: OPEN")
                elif verbose:
                    print(f"Port {port}: CLOSED")
        
        elapsed_time = time.time() - start_time
        self.open_ports.sort()
        
        print(f"\nScan completed in {elapsed_time:.2f} seconds")
        return self.open_ports
    
    def get_service_name(self, port: int) -> str:
        """Get service name for a port"""
        try:
            service = socket.getservbyport(port, 'tcp')
            return service
        except OSError:
            return "unknown"
    
    def print_results(self):
        """Print scan results in a formatted way"""
        if not self.open_ports:
            print(f"\nNo open ports found on {self.target}")
            return
        
        print(f"\n{'='*60}")
        print(f"Open ports on {self.target}:")
        print(f"{'='*60}")
        print(f"{'Port':<10} {'Service':<20} {'Status'}")
        print(f"{'-'*60}")
        
        for port in self.open_ports:
            service = self.get_service_name(port)
            print(f"{port:<10} {service:<20} OPEN")
        
        print(f"{'='*60}")
        print(f"Total open ports: {len(self.open_ports)}")


def parse_port_range(port_str: str) -> List[int]:
    """
    Parse port range string (e.g., "80-100", "22,80,443", "1-1000")
    
    Args:
        port_str: Port range string
        
    Returns:
        List of port numbers
    """
    ports = []
    
    for part in port_str.split(','):
        part = part.strip()
        if '-' in part:
            start, end = part.split('-')
            try:
                start_port = int(start.strip())
                end_port = int(end.strip())
                if start_port > end_port:
                    start_port, end_port = end_port, start_port
                ports.extend(range(start_port, end_port + 1))
            except ValueError:
                print(f"Error: Invalid port range '{part}'")
                sys.exit(1)
        else:
            try:
                ports.append(int(part))
            except ValueError:
                print(f"Error: Invalid port '{part}'")
                sys.exit(1)
    
    return sorted(set(ports))  # Remove duplicates and sort


def get_common_ports() -> List[int]:
    """Return list of common ports to scan"""
    return [
        21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995,
        1723, 3306, 3389, 5900, 8080, 8443
    ]


def main():
    parser = argparse.ArgumentParser(
        description='Port Scanner - Scan TCP ports on a target host',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python port_scanner.py 192.168.1.1
  python port_scanner.py example.com -p 80,443,8080
  python port_scanner.py 192.168.1.1 -p 1-1000
  python port_scanner.py example.com -p 1-65535 -t 0.5 -T 200 -v
        """
    )
    
    parser.add_argument('target', help='Target hostname or IP address')
    parser.add_argument('-p', '--ports', 
                       help='Ports to scan (e.g., 80,443 or 1-1000 or 22,80-100)',
                       default='common')
    parser.add_argument('-t', '--timeout', 
                       type=float, 
                       default=1.0,
                       help='Connection timeout in seconds (default: 1.0)')
    parser.add_argument('-T', '--threads', 
                       type=int, 
                       default=100,
                       help='Maximum number of threads (default: 100)')
    parser.add_argument('-v', '--verbose', 
                       action='store_true',
                       help='Show detailed output for each port')
    
    args = parser.parse_args()
    
    # Determine ports to scan
    if args.ports.lower() == 'common':
        ports = get_common_ports()
    elif args.ports.lower() == 'all':
        ports = list(range(1, 65536))
    else:
        ports = parse_port_range(args.ports)
    
    # Create scanner and run
    scanner = PortScanner(args.target, args.timeout, args.threads)
    
    # Resolve target
    ip = scanner.resolve_target()
    if ip != args.target:
        print(f"Resolved {args.target} to {ip}")
    
    scanner.target = ip
    scanner.scan_ports(ports, args.verbose)
    scanner.print_results()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)

