import socket
import threading
import re
from colorama import Fore, init
import pyfiglet
import time

init(autoreset=True)

# ============================
#        BANNER
# ============================
banner = pyfiglet.figlet_format("Net Scanner", font="slant")
print(Fore.CYAN + banner)
print(Fore.GREEN + "=" * 60)
print(Fore.YELLOW + "     Professional Network Scanner + Banner Grabbing")
print(Fore.GREEN + "=" * 60)

# ============================
#   Validate IP / Domain
# ============================
def validate_target(t):
    ip_pattern = r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
    if re.match(ip_pattern, t):
        return all(0 <= int(x) <= 255 for x in t.split("."))
    try:
        socket.gethostbyname(t)
        return True
    except:
        return False

# ============================
#   Port → Service Names
# ============================
port_services = {
    20: "FTP-Data", 21: "FTP", 22: "SSH", 23: "Telnet",
    25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3",
    123: "NTP", 135: "RPC", 139: "SMB", 143: "IMAP",
    161: "SNMP", 389: "LDAP", 443: "HTTPS",
    445: "SMB", 587: "SMTP-TLS", 3306: "MySQL",
    3389: "RDP", 8080: "HTTP-Alt"
}

# ============================
#    Banner Grabbing
# ============================
def get_banner(ip, port):
    try:
        s = socket.socket()
        s.settimeout(1)
        s.connect((ip, port))
        banner = s.recv(1024).decode(errors="ignore").strip()
        s.close()
        return banner if banner else None
    except:
        return None

# ============================
#        SCAN FUNCTION
# ============================
def scan_port(ip, port, results):
    try:
        s = socket.socket()
        s.settimeout(0.4)
        result = s.connect_ex((ip, port))
        s.close()

        if result == 0:
            service = port_services.get(port, "Unknown")
            print(Fore.GREEN + f"[OPEN] Port {port:<5} | Service: {service}")

            banner = get_banner(ip, port)
            if banner:
                print(Fore.CYAN + f"       Banner → {banner}")

            results.append((port, service, banner))
    except:
        pass

# ============================
#        SCAN MODES
# ============================
modes = {
    "1": ("Fast Scan", [20,21,22,23,25,53,80,110,123,135,139,143,443,445,3306,3389]),
    "2": ("Ports 1–1024", list(range(1,1025))),
    "3": ("Full Scan 1–65535", list(range(1,65536)))
}

print(Fore.CYAN + "\nSelect Scan Mode:")
print(Fore.YELLOW + "1) Fast Scan")
print("2) Scan Ports 1-1024")
print("3) Full Scan (1-65535)\n")

choice = input(Fore.CYAN + "Enter choice: ")

if choice not in modes:
    print(Fore.RED + "Invalid choice!")
    exit()

target = input(Fore.CYAN + "\nEnter Target IP or Domain: ")

if not validate_target(target):
    print(Fore.RED + "\n[ERROR] Invalid IP or Hostname!")
    exit()

mode_name, port_list = modes[choice]

print(Fore.MAGENTA + f"\n[*] Mode: {mode_name}")
print(Fore.MAGENTA + f"[*] Target: {target}")
print(Fore.GREEN + "-"*60)
time.sleep(0.5)

# ============================
#        START SCAN
# ============================
threads = []
results = []

for port in port_list:
    t = threading.Thread(target=scan_port, args=(target, port, results))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

# ============================
#      FINAL RESULTS
# ============================
print(Fore.BLUE + "\n" + "="*60)
print(Fore.CYAN + "               SCAN COMPLETED")
print(Fore.BLUE + "="*60)

if results:
    for p, s, b in results:
        print(Fore.YELLOW + f"Port {p:<5} | {s}")
        if b:
            print(Fore.CYAN + f"    Banner: {b}")
else:
    print(Fore.RED + "No open ports found.")
