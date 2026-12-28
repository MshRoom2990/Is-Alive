import ipaddress
import sys
from argparse import ArgumentParser
from pathlib import Path
from urllib.parse import urlparse
import requests


USE_COLOR = sys.platform != "win32"

GREEN = "\033[32m" if USE_COLOR else ""
RED = "\033[31m" if USE_COLOR else ""
YELLOW = "\033[33m" if USE_COLOR else ""
BLUE = "\033[34m" if USE_COLOR else ""
WHITE = "\033[37m" if USE_COLOR else ""
RESET = "\033[0m" if USE_COLOR else ""


class App:
    name = "Alive"
    version = "1.2.0"
    author = "GeoLock"
    description = "Checks whether URLs and IP addresses respond over HTTP(S)."

    @classmethod
    def display_info(cls):
        print(f"{GREEN}++ {WHITE}Application: {cls.name}{RESET}")
        print(f"{GREEN}++ {WHITE}Version: {cls.version}{RESET}")
        print(f"{GREEN}++ {WHITE}Author: {cls.author}{RESET}")
        print(f"{GREEN}++ {WHITE}Description: {cls.description}{RESET}")


class Utils:
    @staticmethod
    def printe(message):
        print(f"{RED}[E]: {WHITE}{message}{RESET}")

    @staticmethod
    def printw(message):
        print(f"{YELLOW}[W]: {WHITE}{message}{RESET}")

    @staticmethod
    def printa(message):
        print(f"{BLUE}[*]: {WHITE}{message}{RESET}")

    @staticmethod
    def prints(message):
        print(f"{GREEN}[+]: {WHITE}{message}{RESET}")


class Alive:
    def __init__(self, timeout=5):
        if timeout <= 0:
            raise ValueError("Timeout must be greater than zero.")
        self.timeout = timeout

    @staticmethod
    def normalize_url(url):
        url = url.strip()
        if not url:
            raise ValueError("URL cannot be empty.")

        parsed = urlparse(url)
        if not parsed.scheme:
            url = f"http://{url}"
            parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("Enter a valid HTTP or HTTPS URL.")

        return url

    @staticmethod
    def normalize_ip(value):
        value = value.strip()
        if not value:
            raise ValueError("IP address cannot be empty.")

        address = ipaddress.ip_address(value)
        # Brackets are required around IPv6 literals in URLs.
        host = f"[{address}]" if address.version == 6 else str(address)
        return f"{host}"

    def check_target(self, target, kind):
        try:
            if kind == "ip":
                request_url = self.normalize_ip(target)

                # Run a check on the IP address and return the result
                pass
            else:
                request_url = self.normalize_url(target)

                response = requests.get(
                        request_url,
                        timeout=self.timeout,
                        allow_redirects=True,
                        )
                
                if response.ok:
                    Utils.prints(f"{target} responded (HTTP => {response.status_code})")
                    return True

        except ValueError as exc:
            Utils.printe(f"Invalid {kind}: {exc}")
        except requests.exceptions.Timeout:
            Utils.printw(f"Timed out checking {target} after {self.timeout}s")
        except requests.exceptions.ConnectionError as exc:
            Utils.printw(f"Connection failed for {target}: {exc}")
        except requests.exceptions.RequestException as exc:
            Utils.printe(f"Could not check {target}: {exc}")

        return False

    def check_file(self, filename, kind):
        path = Path(filename)

        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            Utils.printe(f"Could not read {path}: {exc}")
            return 1

        targets = [
            line.strip()
            for line in lines
            if line.strip() and not line.lstrip().startswith("#")
        ]

        if not targets:
            Utils.printw(f"No targets found in {path}")
            return 1

        results = [self.check_target(target, kind) for target in targets]
        return 0 if all(results) else 1


def main():
    parser = ArgumentParser("python3 alive.py --url <url> | --ip <ip_addr> [options]", conflict_handler="resolve")
    parser.add_argument("--banner", action="store_true", help="Display application information")
    parser.add_argument("-to", "--timeout", type=int, default=5, metavar="", help="Request timeout in seconds (default: 5)")
    tg = parser.add_mutually_exclusive_group(required=True)
    tg.add_argument("--url", metavar="URL", type=str, help="URL to check")
    tg.add_argument("--ip", metavar="IP", type=str, help="IP address to check")
    tg.add_argument("--url-file", metavar="FILE", help="File containing one URL per line")
    tg.add_argument("--ip-file", metavar="FILE", help="File containing one IP address per line")

    args = parser.parse_args()

    if args.banner:
        App.display_info()

    try:
        checker = Alive(timeout=args.timeout)
    except ValueError as exc:
        parser.error(str(exc))

    if args.url:
        return 0 if checker.check_target(args.url, "url") else 1
    if args.ip:
        return 0 if checker.check_target(args.ip, "ip") else 1
    if args.url_file:
        return checker.check_file(args.url_file, "url")

    return checker.check_file(args.ip_file, "ip")


if __name__ == "__main__":
    raise SystemExit(main())
