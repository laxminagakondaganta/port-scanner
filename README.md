# Port Scanner

A multi-threaded TCP port scanner built with Python. This tool allows you to scan ports on a target host to identify open ports and their associated services.

## Features

- **Multi-threaded scanning**: Fast concurrent port scanning using thread pools
- **Flexible port selection**: Scan common ports, specific ports, or port ranges
- **Service detection**: Automatically identifies common services running on open ports
- **Configurable timeout**: Adjustable connection timeout for different network conditions
- **Verbose mode**: Optional detailed output showing status of each port
- **Clean output**: Formatted results with port numbers and service names

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only Python standard library)

## Usage

### Basic Usage

Scan common ports on a target:
```bash
python port_scanner.py 192.168.1.1
```

### Scan Specific Ports

Scan specific ports (comma-separated):
```bash
python port_scanner.py example.com -p 80,443,8080
```

### Scan Port Range

Scan a range of ports:
```bash
python port_scanner.py 192.168.1.1 -p 1-1000
```

### Scan All Ports

Scan all 65535 ports (this will take a while):
```bash
python port_scanner.py target.com -p all
```

### Advanced Options

```bash
python port_scanner.py example.com -p 1-1000 -t 0.5 -T 200 -v
```

Options:
- `-p, --ports`: Ports to scan (default: 'common')
  - `common`: Scan common ports (21, 22, 23, 25, 53, 80, 443, etc.)
  - `all`: Scan all ports (1-65535)
  - Custom: `80,443` or `1-1000` or `22,80-100`
- `-t, --timeout`: Connection timeout in seconds (default: 1.0)
- `-T, --threads`: Maximum number of concurrent threads (default: 100)
- `-v, --verbose`: Show detailed output for each port

## Examples

```bash
# Scan common ports on localhost
python port_scanner.py localhost

# Scan ports 20-100 on a remote host
python port_scanner.py 192.168.1.100 -p 20-100

# Fast scan with lower timeout and more threads
python port_scanner.py example.com -p 1-1000 -t 0.3 -T 200

# Verbose scan showing all port statuses
python port_scanner.py target.com -p 80,443,8080 -v
```

## Output

The scanner displays:
- Target information
- Scan progress
- List of open ports with service names
- Total number of open ports
- Scan duration

Example output:
```
Scanning 22 ports on 192.168.1.1...
Timeout: 1.0s | Threads: 100

Scan completed in 0.45 seconds

============================================================
Open ports on 192.168.1.1:
============================================================
Port       Service              Status
------------------------------------------------------------
22         ssh                  OPEN
80         http                 OPEN
443        https                OPEN
============================================================
Total open ports: 3
```

## Notes

- **Legal Use Only**: Only scan systems you own or have explicit permission to scan
- **Network Impact**: Large scans with many threads may impact network performance
- **Firewall**: Results may vary depending on firewall rules and network configuration
- **Rate Limiting**: Some systems may rate-limit connection attempts

## License

This project is provided as-is for educational purposes.

