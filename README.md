# Is-Alive
A tiny python script that probes an IP Address or Host URL to see if it is up utilizing a return code.

# Usage
```bash
python3 alive.py --url <url> | --ip <ip_addr> [options]
```
```bash
options:
  -h, --help       show this help message and exit
  --banner         Display application information
  -to, --timeout   Request timeout in seconds (default: 5)
  --url URL        URL to check
  --ip IP          IP address to check
  --url-file FILE  File containing one URL per line
  --ip-file FILE   File containing one IP address per line
  ```

  # Notes
  - Alive and take BOTH IP and URL parameter arguments.
