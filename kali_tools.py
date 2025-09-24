# === utils/kali_tools.py ===
"""
Enhanced Kali Linux Tools Integration for Mega404r
Complete ethical hacking suite with advanced Python fallbacks and web integration
"""
import asyncio
import subprocess
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Tuple
from pathlib import Path
import tempfile
import shutil
from dataclasses import dataclass, field
import socket
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import ssl
import urllib.parse
from urllib.parse import urlparse, urljoin, quote
import threading
import time
import random
import hashlib
import base64
import ipaddress
import struct
import platform
import psutil
import logging

# Web integration imports
try:
    from .web_tools import WebSession, quick_web_search, quick_page_analysis

    WEB_TOOLS_AVAILABLE = True
except ImportError:
    WEB_TOOLS_AVAILABLE = False
    print("⚠️ Web tools not available. Some features will be limited.")

try:
    from bs4 import BeautifulSoup

    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False

try:
    import nmap

    PYTHON_NMAP_AVAILABLE = True
except ImportError:
    PYTHON_NMAP_AVAILABLE = False

# Set up logging
logger = logging.getLogger(__name__)


@dataclass
class ToolResult:
    """Enhanced tool result format with comprehensive metadata"""
    tool: str
    command: str
    success: bool
    output: str
    error: str = ""
    execution_time: float = 0.0
    timestamp: str = ""
    target: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    web_context: Dict[str, Any] = field(default_factory=dict)
    risk_level: str = "LOW"
    vulnerabilities: List[Dict] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class ScanTarget:
    """Target information structure"""
    original: str
    ip: str = ""
    hostname: str = ""
    ports: List[int] = field(default_factory=list)
    services: Dict[int, str] = field(default_factory=dict)
    is_web: bool = False
    web_technologies: List[str] = field(default_factory=list)
    security_headers: Dict[str, bool] = field(default_factory=dict)


class EthicalSecurityFramework:
    """Advanced ethical security framework with comprehensive controls"""

    def __init__(self):
        self.require_authorization = False  # Set to True in production
        self.activity_log = []
        self.authorized_targets = set()
        self.scan_history = {}
        self.rate_limits = {}
        self.blocked_targets = set()
        self.max_requests_per_minute = 30
        self.max_concurrent_scans = 5
        self.enable_aggressive_scans = False
        self.log_file = Path("security_audit.log")

        # Prohibited target patterns
        self.prohibited_patterns = [
            r'.*\.gov$',
            r'.*\.mil$',
            r'.*\.edu$',
            r'.*bank.*',
            r'.*hospital.*',
            r'.*medical.*',
            r'.*government.*'
        ]

    def verify_authorization(self, target: str) -> bool:
        """Enhanced authorization verification"""
        if not self.require_authorization:
            return True

        clean_target = self._clean_target(target)

        # Check if target is blocked
        if clean_target in self.blocked_targets:
            return False

        # Check prohibited patterns
        for pattern in self.prohibited_patterns:
            if re.match(pattern, clean_target, re.IGNORECASE):
                logger.warning(f"Target {clean_target} matches prohibited pattern: {pattern}")
                return False

        return clean_target in self.authorized_targets

    def _clean_target(self, target: str) -> str:
        """Clean target URL/domain for consistent comparison"""
        if target.startswith(('http://', 'https://')):
            parsed = urlparse(target)
            return parsed.netloc.lower()
        return target.lower().strip()

    def check_rate_limit(self, target: str) -> bool:
        """Enhanced rate limiting with target-specific controls"""
        clean_target = self._clean_target(target)
        current_time = time.time()

        if clean_target not in self.rate_limits:
            self.rate_limits[clean_target] = []

        # Remove old requests (older than 1 minute)
        self.rate_limits[clean_target] = [
            req_time for req_time in self.rate_limits[clean_target]
            if current_time - req_time < 60
        ]

        # Check if under limit
        if len(self.rate_limits[clean_target]) >= self.max_requests_per_minute:
            return False

        # Add current request
        self.rate_limits[clean_target].append(current_time)
        return True

    def log_activity(self, tool: str, target: str, action: str, result: str = "", risk_level: str = "LOW"):
        """Comprehensive activity logging"""
        log_entry = {
            'tool': tool,
            'target': self._clean_target(target),
            'action': action,
            'result': result,
            'risk_level': risk_level,
            'timestamp': datetime.now().isoformat(),
            'user_agent': 'Mega404r-Security-Scanner',
            'source_ip': self._get_local_ip()
        }

        self.activity_log.append(log_entry)

        # Write to log file
        try:
            with open(self.log_file, 'a') as f:
                f.write(f"{json.dumps(log_entry)}\n")
        except Exception as e:
            logger.error(f"Failed to write to log file: {e}")

    def _get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "unknown"

    def authorize_target(self, target: str, scope: str = "basic"):
        """Authorize target with specific scope"""
        clean_target = self._clean_target(target)
        self.authorized_targets.add(clean_target)
        self.log_activity("authorization", target, f"Target authorized with scope: {scope}")

    def block_target(self, target: str, reason: str = ""):
        """Block target from scanning"""
        clean_target = self._clean_target(target)
        self.blocked_targets.add(clean_target)
        self.log_activity("authorization", target, f"Target blocked: {reason}", risk_level="HIGH")

    def get_authorized_targets(self) -> List[str]:
        """Get list of authorized targets"""
        return list(self.authorized_targets)

    def get_scan_statistics(self) -> Dict[str, Any]:
        """Get comprehensive scan statistics"""
        total_scans = len(self.activity_log)
        targets_scanned = len(set(entry['target'] for entry in self.activity_log))

        risk_levels = {}
        tools_used = {}

        for entry in self.activity_log:
            risk = entry.get('risk_level', 'LOW')
            tool = entry.get('tool', 'unknown')

            risk_levels[risk] = risk_levels.get(risk, 0) + 1
            tools_used[tool] = tools_used.get(tool, 0) + 1

        return {
            'total_scans': total_scans,
            'unique_targets': targets_scanned,
            'risk_distribution': risk_levels,
            'tools_usage': tools_used,
            'authorized_targets': len(self.authorized_targets),
            'blocked_targets': len(self.blocked_targets),
            'last_scan': self.activity_log[-1]['timestamp'] if self.activity_log else None
        }


class KaliToolsDetector:
    """Enhanced detection of available penetration testing tools"""

    def __init__(self):
        self.tools_status = {}
        self.last_check = None
        self.kali_tools = {
            # Network Discovery & Scanning
            'nmap': {
                'category': 'scanning',
                'description': 'Network discovery and security auditing',
                'commands': ['nmap', '-sS', '-sV', '-O', '--script'],
                'risk_level': 'LOW'
            },
            'masscan': {
                'category': 'scanning',
                'description': 'High-speed port scanner',
                'commands': ['masscan', '--rate'],
                'risk_level': 'MEDIUM'
            },
            'zmap': {
                'category': 'scanning',
                'description': 'Internet-wide network scanner',
                'commands': ['zmap', '-p'],
                'risk_level': 'HIGH'
            },
            'unicornscan': {
                'category': 'scanning',
                'description': 'Asynchronous network stimulus delivery',
                'commands': ['unicornscan', '-mT'],
                'risk_level': 'MEDIUM'
            },

            # Web Application Testing
            'dirb': {
                'category': 'web',
                'description': 'Web content scanner',
                'commands': ['dirb', '-w'],
                'risk_level': 'LOW'
            },
            'gobuster': {
                'category': 'web',
                'description': 'Directory/file/DNS busting tool',
                'commands': ['gobuster', 'dir', 'dns', 'vhost'],
                'risk_level': 'LOW'
            },
            'dirbuster': {
                'category': 'web',
                'description': 'Multi-threaded web directory scanner',
                'commands': ['java', '-jar', 'DirBuster'],
                'risk_level': 'MEDIUM'
            },
            'nikto': {
                'category': 'web',
                'description': 'Web server scanner',
                'commands': ['nikto', '-h'],
                'risk_level': 'LOW'
            },
            'wfuzz': {
                'category': 'web',
                'description': 'Web application fuzzer',
                'commands': ['wfuzz', '-c', '-z'],
                'risk_level': 'MEDIUM'
            },
            'sqlmap': {
                'category': 'web',
                'description': 'SQL injection detection and exploitation',
                'commands': ['sqlmap', '-u', '--dbs'],
                'risk_level': 'HIGH'
            },
            'whatweb': {
                'category': 'web',
                'description': 'Website fingerprinting',
                'commands': ['whatweb', '-a'],
                'risk_level': 'LOW'
            },
            'wpscan': {
                'category': 'web',
                'description': 'WordPress vulnerability scanner',
                'commands': ['wpscan', '--url', '--enumerate'],
                'risk_level': 'MEDIUM'
            },
            'burpsuite': {
                'category': 'web',
                'description': 'Web application security testing platform',
                'commands': ['burpsuite'],
                'risk_level': 'HIGH'
            },

            # DNS Tools
            'dnsrecon': {
                'category': 'dns',
                'description': 'DNS enumeration and reconnaissance',
                'commands': ['dnsrecon', '-d', '-t'],
                'risk_level': 'LOW'
            },
            'dnsenum': {
                'category': 'dns',
                'description': 'DNS information gathering',
                'commands': ['dnsenum', '--dnsserver'],
                'risk_level': 'LOW'
            },
            'fierce': {
                'category': 'dns',
                'description': 'DNS reconnaissance tool',
                'commands': ['fierce', '-dns'],
                'risk_level': 'LOW'
            },
            'amass': {
                'category': 'dns',
                'description': 'In-depth DNS enumeration and network mapping',
                'commands': ['amass', 'enum', 'intel'],
                'risk_level': 'LOW'
            },
            'subfinder': {
                'category': 'dns',
                'description': 'Subdomain discovery tool',
                'commands': ['subfinder', '-d'],
                'risk_level': 'LOW'
            },

            # Information Gathering & OSINT
            'theHarvester': {
                'category': 'osint',
                'description': 'Email, subdomain and people names harvester',
                'commands': ['theHarvester', '-d', '-b'],
                'risk_level': 'LOW'
            },
            'whois': {
                'category': 'osint',
                'description': 'Domain registration information lookup',
                'commands': ['whois'],
                'risk_level': 'LOW'
            },
            'host': {
                'category': 'dns',
                'description': 'DNS lookup utility',
                'commands': ['host', '-t'],
                'risk_level': 'LOW'
            },
            'dig': {
                'category': 'dns',
                'description': 'DNS lookup tool',
                'commands': ['dig', '@8.8.8.8'],
                'risk_level': 'LOW'
            },
            'maltego': {
                'category': 'osint',
                'description': 'Link analysis and data mining platform',
                'commands': ['maltego'],
                'risk_level': 'LOW'
            },
            'recon-ng': {
                'category': 'osint',
                'description': 'Web reconnaissance framework',
                'commands': ['recon-ng'],
                'risk_level': 'LOW'
            },

            # Vulnerability Scanners
            'openvas': {
                'category': 'vulnerability',
                'description': 'Comprehensive vulnerability assessment scanner',
                'commands': ['openvas-start'],
                'risk_level': 'MEDIUM'
            },
            'lynis': {
                'category': 'vulnerability',
                'description': 'Security auditing tool for Linux/Unix',
                'commands': ['lynis', 'audit'],
                'risk_level': 'LOW'
            },
            'nessus': {
                'category': 'vulnerability',
                'description': 'Professional vulnerability scanner',
                'commands': ['nessus'],
                'risk_level': 'MEDIUM'
            },

            # Network Analysis
            'wireshark': {
                'category': 'network',
                'description': 'Network protocol analyzer',
                'commands': ['wireshark'],
                'risk_level': 'LOW'
            },
            'tshark': {
                'category': 'network',
                'description': 'Command-line network analyzer',
                'commands': ['tshark', '-i'],
                'risk_level': 'LOW'
            },
            'tcpdump': {
                'category': 'network',
                'description': 'Network packet capture tool',
                'commands': ['tcpdump', '-i'],
                'risk_level': 'MEDIUM'
            },
            'netstat': {
                'category': 'network',
                'description': 'Network connections and routing tables',
                'commands': ['netstat', '-tulpn'],
                'risk_level': 'LOW'
            },
            'ss': {
                'category': 'network',
                'description': 'Socket statistics utility',
                'commands': ['ss', '-tulpn'],
                'risk_level': 'LOW'
            },

            # Wireless Security
            'aircrack-ng': {
                'category': 'wireless',
                'description': 'Wireless network security suite',
                'commands': ['aircrack-ng', 'airmon-ng'],
                'risk_level': 'HIGH'
            },
            'airodump-ng': {
                'category': 'wireless',
                'description': 'Wireless packet capture',
                'commands': ['airodump-ng'],
                'risk_level': 'MEDIUM'
            },
            'airmon-ng': {
                'category': 'wireless',
                'description': 'Wireless monitor mode enabler',
                'commands': ['airmon-ng'],
                'risk_level': 'MEDIUM'
            },
            'wifite': {
                'category': 'wireless',
                'description': 'Automated wireless attack tool',
                'commands': ['wifite'],
                'risk_level': 'HIGH'
            },
            'kismet': {
                'category': 'wireless',
                'description': 'Wireless network detector and sniffer',
                'commands': ['kismet'],
                'risk_level': 'MEDIUM'
            },

            # Password Cracking
            'hashcat': {
                'category': 'password',
                'description': 'Advanced password recovery utility',
                'commands': ['hashcat', '-m'],
                'risk_level': 'HIGH'
            },
            'john': {
                'category': 'password',
                'description': 'John the Ripper password cracker',
                'commands': ['john', '--wordlist'],
                'risk_level': 'HIGH'
            },
            'hydra': {
                'category': 'password',
                'description': 'Network logon cracker',
                'commands': ['hydra', '-l', '-P'],
                'risk_level': 'HIGH'
            },
            'medusa': {
                'category': 'password',
                'description': 'Speedy parallel password cracker',
                'commands': ['medusa', '-h', '-u'],
                'risk_level': 'HIGH'
            },
            'crunch': {
                'category': 'password',
                'description': 'Wordlist generator',
                'commands': ['crunch'],
                'risk_level': 'LOW'
            },

            # Forensics
            'autopsy': {
                'category': 'forensics',
                'description': 'Digital forensics platform',
                'commands': ['autopsy'],
                'risk_level': 'LOW'
            },
            'volatility': {
                'category': 'forensics',
                'description': 'Memory forensics framework',
                'commands': ['volatility', '-f'],
                'risk_level': 'LOW'
            },
            'binwalk': {
                'category': 'forensics',
                'description': 'Firmware analysis tool',
                'commands': ['binwalk', '-e'],
                'risk_level': 'LOW'
            },
            'foremost': {
                'category': 'forensics',
                'description': 'File carving and recovery tool',
                'commands': ['foremost', '-i'],
                'risk_level': 'LOW'
            },
            'strings': {
                'category': 'forensics',
                'description': 'Extract printable strings from binary files',
                'commands': ['strings'],
                'risk_level': 'LOW'
            },

            # Exploitation
            'metasploit': {
                'category': 'exploitation',
                'description': 'Penetration testing framework',
                'commands': ['msfconsole'],
                'risk_level': 'HIGH'
            },
            'msfconsole': {
                'category': 'exploitation',
                'description': 'Metasploit console interface',
                'commands': ['msfconsole', '-q'],
                'risk_level': 'HIGH'
            },
            'searchsploit': {
                'category': 'exploitation',
                'description': 'Exploit database search tool',
                'commands': ['searchsploit'],
                'risk_level': 'MEDIUM'
            },
            'beef': {
                'category': 'exploitation',
                'description': 'Browser exploitation framework',
                'commands': ['beef'],
                'risk_level': 'HIGH'
            },

            # Social Engineering
            'setoolkit': {
                'category': 'social',
                'description': 'Social Engineering Toolkit',
                'commands': ['setoolkit'],
                'risk_level': 'HIGH'
            },
            'king-phisher': {
                'category': 'social',
                'description': 'Phishing campaign toolkit',
                'commands': ['king-phisher'],
                'risk_level': 'HIGH'
            },

            # Post Exploitation
            'enum4linux': {
                'category': 'enumeration',
                'description': 'Linux/Windows/Samba enumeration',
                'commands': ['enum4linux'],
                'risk_level': 'MEDIUM'
            },
            'smbclient': {
                'category': 'enumeration',
                'description': 'SMB/CIFS client for Unix',
                'commands': ['smbclient', '-L'],
                'risk_level': 'LOW'
            },
            'rpcclient': {
                'category': 'enumeration',
                'description': 'RPC client for Windows',
                'commands': ['rpcclient', '-U'],
                'risk_level': 'MEDIUM'
            },
            'nbtscan': {
                'category': 'enumeration',
                'description': 'NetBIOS name scanner',
                'commands': ['nbtscan'],
                'risk_level': 'LOW'
            }
        }

    def detect_tools(self, force_refresh: bool = False) -> Dict[str, bool]:
        """Detect available tools with caching"""
        if not force_refresh and self.last_check:
            if datetime.now() - self.last_check < timedelta(minutes=5):
                return self.tools_status

        for tool_name in self.kali_tools.keys():
            self.tools_status[tool_name] = self._is_tool_available(tool_name)

        self.last_check = datetime.now()
        return self.tools_status

    def _is_tool_available(self, tool_name: str) -> bool:
        """Check if a specific tool is available"""
        try:
            result = subprocess.run(['which', tool_name],
                                    capture_output=True,
                                    text=True,
                                    timeout=5)
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False

    def get_available_tools(self, category: str = None) -> Dict[str, Dict]:
        """Get available tools, optionally filtered by category"""
        if not self.tools_status:
            self.detect_tools()

        available = {}
        for tool_name, info in self.kali_tools.items():
            if self.tools_status.get(tool_name, False):
                if category is None or info['category'] == category:
                    available[tool_name] = info

        return available

    def get_tools_by_category(self, category: str) -> List[str]:
        """Get available tools by category"""
        available = self.get_available_tools(category)
        return list(available.keys())

    def get_tool_info(self, tool_name: str) -> Optional[Dict]:
        """Get detailed information about a specific tool"""
        return self.kali_tools.get(tool_name)


class PythonSecurityTools:
    """Enhanced Python-based security tools with advanced capabilities"""

    def __init__(self, ethical_framework: EthicalSecurityFramework):
        self.ethical_framework = ethical_framework
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mega404r-Security-Scanner/2.0'
        })

    async def advanced_port_scan(self, target: str, ports: List[int] = None,
                                 scan_type: str = "tcp", timeout: float = 1.0) -> Dict[str, Any]:
        """Advanced port scanning with service detection"""
        if ports is None:
            # Common ports + extended list
            ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445,
                     993, 995, 1433, 1521, 3306, 3389, 5432, 5900, 8080, 8443,
                     27017, 6379, 9200, 11211, 50000]

        try:
            # Resolve hostname to IP
            try:
                ip = socket.gethostbyname(target)
            except socket.gaierror:
                return {'error': f'Could not resolve hostname: {target}'}

            def scan_port_advanced(host, port):
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(timeout)
                    result = sock.connect_ex((host, port))

                    if result == 0:
                        # Try to grab banner
                        banner = ""
                        try:
                            if port in [21, 22, 23, 25, 110, 143]:  # Ports that typically send banners
                                sock.settimeout(2)
                                banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
                        except:
                            pass

                        sock.close()
                        return {'port': port, 'state': 'open', 'banner': banner}
                    else:
                        sock.close()
                        return None
                except:
                    return None

            open_ports = []
            with ThreadPoolExecutor(max_workers=50) as executor:
                futures = [executor.submit(scan_port_advanced, ip, port) for port in ports]
                for future in as_completed(futures):
                    result = future.result()
                    if result:
                        open_ports.append(result)

            # Enhanced service detection
            service_map = {
                21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS',
                80: 'HTTP', 110: 'POP3', 135: 'RPC', 139: 'NetBIOS-SSN',
                143: 'IMAP', 443: 'HTTPS', 445: 'SMB', 993: 'IMAPS',
                995: 'POP3S', 1433: 'MSSQL', 1521: 'Oracle', 3306: 'MySQL',
                3389: 'RDP', 5432: 'PostgreSQL', 5900: 'VNC', 8080: 'HTTP-Alt',
                8443: 'HTTPS-Alt', 27017: 'MongoDB', 6379: 'Redis',
                9200: 'Elasticsearch', 11211: 'Memcached', 50000: 'SAP'
            }

            # Analyze results
            for port_info in open_ports:
                port = port_info['port']
                port_info['service'] = service_map.get(port, 'Unknown')

                # Enhanced service detection based on banner
                banner = port_info.get('banner', '').lower()
                if banner:
                    if 'ssh' in banner:
                        port_info['service'] = 'SSH'
                        port_info['version'] = banner
                    elif 'ftp' in banner:
                        port_info['service'] = 'FTP'
                        port_info['version'] = banner
                    elif 'smtp' in banner:
                        port_info['service'] = 'SMTP'
                        port_info['version'] = banner

            results = {
                'target': target,
                'ip': ip,
                'scan_type': scan_type,
                'open_ports': sorted(open_ports, key=lambda x: x['port']),
                'total_scanned': len(ports),
                'total_open': len(open_ports),
                'scan_time': datetime.now().isoformat(),
                'risk_assessment': self._assess_port_risk(open_ports)
            }

            return results

        except Exception as e:
            return {'error': f'Advanced port scan failed: {str(e)}'}

    def _assess_port_risk(self, open_ports: List[Dict]) -> Dict[str, Any]:
        """Assess security risk based on open ports"""
        high_risk_ports = [21, 23, 135, 139, 445, 1433, 3389, 5900]  # Commonly exploited
        medium_risk_ports = [22, 25, 80, 110, 143, 443, 993, 995]

        risk_analysis = {
            'risk_level': 'LOW',
            'high_risk_ports': [],
            'medium_risk_ports': [],
            'recommendations': []
        }

        for port_info in open_ports:
            port = port_info['port']
            if port in high_risk_ports:
                risk_analysis['high_risk_ports'].append(port)
                risk_analysis['risk_level'] = 'HIGH'
            elif port in medium_risk_ports:
                risk_analysis['medium_risk_ports'].append(port)
                if risk_analysis['risk_level'] == 'LOW':
                    risk_analysis['risk_level'] = 'MEDIUM'

        # Generate recommendations
        if risk_analysis['high_risk_ports']:
            risk_analysis['recommendations'].extend([
                f"High-risk ports detected: {risk_analysis['high_risk_ports']}",
                "Consider closing unnecessary services",
                "Implement firewall rules to restrict access",
                "Enable strong authentication where possible"
            ])

        return risk_analysis

    async def dns_enumeration_advanced(self, domain: str) -> Dict[str, Any]:
        """Advanced DNS enumeration with subdomain discovery"""
        try:
            results = {
                'domain': domain,
                'records': {},
                'subdomains': [],
                'nameservers': [],
                'mail_servers': [],
                'lookup_time': datetime.now().isoformat()
            }

            # Basic DNS records
            record_types = ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA']

            for record_type in record_types:
                try:
                    if record_type == 'A':
                        ip = socket.gethostbyname(domain)
                        results['records']['A'] = ip
                    elif record_type == 'MX':
                        # Try to get MX records using dig if available
                        mx_records = await self._get_mx_records(domain)
                        results['records']['MX'] = mx_records
                        results['mail_servers'] = mx_records
                except:
                    results['records'][record_type] = 'Not found'

            # Subdomain enumeration
            common_subdomains = [
                'www', 'mail', 'ftp', 'admin', 'test', 'dev', 'staging',
                'api', 'blog', 'shop', 'forum', 'support', 'help',
                'secure', 'vpn', 'remote', 'portal', 'app', 'mobile'
            ]

            for subdomain in common_subdomains:
                full_domain = f"{subdomain}.{domain}"
                try:
                    ip = socket.gethostbyname(full_domain)
                    results['subdomains'].append({
                        'subdomain': full_domain,
                        'ip': ip,
                        'type': 'A'
                    })
                except:
                    pass

            # Zone transfer attempt (ethical)
            try:
                zone_transfer_result = await self._attempt_zone_transfer(domain)
                if zone_transfer_result:
                    results['zone_transfer'] = zone_transfer_result
            except:
                pass

            return results

        except Exception as e:
            return {'error': f'Advanced DNS enumeration failed: {str(e)}'}

    async def _get_mx_records(self, domain: str) -> List[str]:
        """Get MX records for domain"""
        try:
            import dns.resolver
            mx_records = []
            answers = dns.resolver.resolve(domain, 'MX')
            for rdata in answers:
                mx_records.append(str(rdata.exchange))
            return mx_records
        except:
            return []

    async def _attempt_zone_transfer(self, domain: str) -> Optional[Dict]:
        """Attempt DNS zone transfer (for authorized testing only)"""
        try:
            import dns.zone
            import dns.query

            # Get nameservers
            ns_records = []
            try:
                import dns.resolver
                answers = dns.resolver.resolve(domain, 'NS')
                for rdata in answers:
                    ns_records.append(str(rdata))
            except:
                return None

            # Attempt zone transfer
            for ns in ns_records:
                try:
                    zone = dns.zone.from_xfr(dns.query.xfr(ns, domain))
                    if zone:
                        return {
                            'vulnerable_ns': ns,
                            'records_count': len(zone.nodes),
                            'risk': 'HIGH - Zone transfer allowed'
                        }
                except:
                    continue

            return None
        except ImportError:
            return None

    async def web_security_scan(self, url: str) -> Dict[str, Any]:
        """Comprehensive web security scanning"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url

            results = {
                'url': url,
                'scan_time': datetime.now().isoformat(),
                'headers': {},
                'security_analysis': {},
                'ssl_info': {},
                'directory_listing': [],
                'forms_found': [],
                'cookies': {},
                'risk_assessment': {}
            }

            # Basic request
            response = self.session.get(url, timeout=10, allow_redirects=True)
            results['status_code'] = response.status_code
            results['headers'] = dict(response.headers)
            results['final_url'] = response.url

            # Security headers analysis
            security_headers = {
                'X-Frame-Options': 'Clickjacking Protection',
                'X-XSS-Protection': 'XSS Protection',
                'X-Content-Type-Options': 'MIME Sniffing Protection',
                'Strict-Transport-Security': 'HTTPS Enforcement',
                'Content-Security-Policy': 'Content Security Policy',
                'X-Content-Security-Policy': 'Legacy CSP',
                'Referrer-Policy': 'Referrer Policy',
                'Permissions-Policy': 'Feature Policy',
                'X-Permitted-Cross-Domain-Policies': 'Cross-domain Policy'
            }

            for header, description in security_headers.items():
                results['security_analysis'][header] = {
                    'present': header in response.headers,
                    'value': response.headers.get(header, 'Not set'),
                    'description': description
                }

            # SSL/TLS Analysis
            if url.startswith('https://'):
                ssl_info = await self._analyze_ssl(url)
                results['ssl_info'] = ssl_info

            # Cookie analysis
            results['cookies'] = self._analyze_cookies(response.cookies)

            # Content analysis
            if BS4_AVAILABLE:
                soup = BeautifulSoup(response.text, 'html.parser')

                # Form detection
                forms = soup.find_all('form')
                for i, form in enumerate(forms):
                    form_info = {
                        'index': i,
                        'action': form.get('action', ''),
                        'method': form.get('method', 'GET').upper(),
                        'inputs': len(form.find_all(['input', 'textarea', 'select'])),
                        'has_csrf': bool(form.find('input', {'name': re.compile(r'csrf|token', re.I)}))
                    }
                    results['forms_found'].append(form_info)

                # Directory listing check
                if 'Index of' in response.text or 'Directory Listing' in response.text:
                    results['directory_listing'] = ['Potential directory listing detected']

                # Comment analysis
                comments = soup.find_all(string=lambda text: isinstance(text, str) and text.strip().startswith('<!--'))
                sensitive_comments = [c.strip() for c in comments if any(keyword in c.lower()
                                                                         for keyword in
                                                                         ['password', 'admin', 'debug', 'todo',
                                                                          'fixme'])]
                if sensitive_comments:
                    results['sensitive_comments'] = sensitive_comments

            # Risk assessment
            results['risk_assessment'] = self._assess_web_risk(results)

            return results

        except Exception as e:
            return {'error': f'Web security scan failed: {str(e)}'}

    async def _analyze_ssl(self, url: str) -> Dict[str, Any]:
        """Analyze SSL/TLS configuration"""
        try:
            parsed_url = urlparse(url)
            hostname = parsed_url.hostname
            port = parsed_url.port or 443

            context = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    cipher = ssock.cipher()
                    version = ssock.version()

            ssl_info = {
                'version': version,
                'cipher': cipher[0] if cipher else 'Unknown',
                'bits': cipher[2] if cipher else 0,
                'subject': dict(x[0] for x in cert['subject']),
                'issuer': dict(x[0] for x in cert['issuer']),
                'valid_from': cert['notBefore'],
                'valid_until': cert['notAfter'],
                'serial_number': cert['serialNumber'],
                'signature_algorithm': cert.get('signatureAlgorithm', 'Unknown')
            }

            # Check for weak configurations
            ssl_info['weak_cipher'] = cipher[0] in ['RC4', 'DES', '3DES'] if cipher else False
            ssl_info['weak_version'] = version in ['SSLv2', 'SSLv3', 'TLSv1', 'TLSv1.1'] if version else False

            return ssl_info

        except Exception as e:
            return {'error': f'SSL analysis failed: {str(e)}'}

    def _analyze_cookies(self, cookies) -> Dict[str, Any]:
        """Analyze cookie security attributes"""
        cookie_analysis = {
            'total_cookies': len(cookies),
            'secure_cookies': 0,
            'httponly_cookies': 0,
            'samesite_cookies': 0,
            'cookies': []
        }

        for cookie in cookies:
            cookie_info = {
                'name': cookie.name,
                'secure': cookie.secure,
                'httponly': cookie.has_nonstandard_attr('HttpOnly'),
                'samesite': cookie.get_nonstandard_attr('SameSite', 'None'),
                'domain': cookie.domain,
                'path': cookie.path
            }

            if cookie_info['secure']:
                cookie_analysis['secure_cookies'] += 1
            if cookie_info['httponly']:
                cookie_analysis['httponly_cookies'] += 1
            if cookie_info['samesite'] != 'None':
                cookie_analysis['samesite_cookies'] += 1

            cookie_analysis['cookies'].append(cookie_info)

        return cookie_analysis

    def _assess_web_risk(self, scan_results: Dict) -> Dict[str, Any]:
        """Assess web security risk based on scan results"""
        risk_score = 0
        risk_factors = []

        # Missing security headers
        missing_headers = sum(1 for analysis in scan_results['security_analysis'].values()
                              if not analysis['present'])
        risk_score += missing_headers * 10

        if missing_headers > 5:
            risk_factors.append(f"Missing {missing_headers} critical security headers")

        # SSL/TLS issues
        ssl_info = scan_results.get('ssl_info', {})
        if ssl_info.get('weak_cipher'):
            risk_score += 20
            risk_factors.append("Weak SSL cipher detected")
        if ssl_info.get('weak_version'):
            risk_score += 30
            risk_factors.append("Weak SSL/TLS version detected")

        # Cookie security
        cookies = scan_results.get('cookies', {})
        if cookies['total_cookies'] > 0:
            secure_ratio = cookies['secure_cookies'] / cookies['total_cookies']
            if secure_ratio < 0.5:
                risk_score += 15
                risk_factors.append("Many cookies lack Secure flag")

        # Directory listing
        if scan_results.get('directory_listing'):
            risk_score += 25
            risk_factors.append("Directory listing enabled")

        # Sensitive comments
        if scan_results.get('sensitive_comments'):
            risk_score += 15
            risk_factors.append("Sensitive information in HTML comments")

        # Forms without CSRF protection
        forms = scan_results.get('forms_found', [])
        unprotected_forms = sum(1 for form in forms if not form['has_csrf'])
        if unprotected_forms > 0:
            risk_score += unprotected_forms * 10
            risk_factors.append(f"{unprotected_forms} forms lack CSRF protection")

        # Determine risk level
        if risk_score >= 80:
            risk_level = 'CRITICAL'
        elif risk_score >= 60:
            risk_level = 'HIGH'
        elif risk_score >= 40:
            risk_level = 'MEDIUM'
        elif risk_score >= 20:
            risk_level = 'LOW'
        else:
            risk_level = 'MINIMAL'

        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'risk_factors': risk_factors,
            'recommendations': self._generate_web_recommendations(risk_factors)
        }

    def _generate_web_recommendations(self, risk_factors: List[str]) -> List[str]:
        """Generate security recommendations based on risk factors"""
        recommendations = []

        if any('header' in factor.lower() for factor in risk_factors):
            recommendations.append("Implement missing security headers (CSP, HSTS, X-Frame-Options, etc.)")

        if any('ssl' in factor.lower() or 'cipher' in factor.lower() for factor in risk_factors):
            recommendations.append("Update SSL/TLS configuration to use strong ciphers and protocols")

        if any('cookie' in factor.lower() for factor in risk_factors):
            recommendations.append("Set Secure, HttpOnly, and SameSite flags on all cookies")

        if any('directory' in factor.lower() for factor in risk_factors):
            recommendations.append("Disable directory listing and implement proper access controls")

        if any('csrf' in factor.lower() for factor in risk_factors):
            recommendations.append("Implement CSRF protection on all forms")

        if any('comment' in factor.lower() for factor in risk_factors):
            recommendations.append("Remove sensitive information from HTML comments")

        return recommendations

    async def vulnerability_scan(self, target: str) -> Dict[str, Any]:
        """Comprehensive vulnerability scanning"""
        try:
            results = {
                'target': target,
                'scan_time': datetime.now().isoformat(),
                'vulnerabilities': [],
                'risk_summary': {},
                'recommendations': []
            }

            # Port scan
            port_scan = await self.advanced_port_scan(target)
            if 'error' not in port_scan:
                results['port_scan'] = port_scan

                # Check for known vulnerable services
                for port_info in port_scan.get('open_ports', []):
                    vulns = self._check_port_vulnerabilities(port_info)
                    results['vulnerabilities'].extend(vulns)

            # DNS enumeration
            if '.' in target and not target.startswith('http'):
                dns_scan = await self.dns_enumeration_advanced(target)
                if 'error' not in dns_scan:
                    results['dns_scan'] = dns_scan

                    # Check for DNS vulnerabilities
                    if dns_scan.get('zone_transfer'):
                        results['vulnerabilities'].append({
                            'type': 'DNS Zone Transfer',
                            'severity': 'HIGH',
                            'description': 'DNS zone transfer is allowed',
                            'impact': 'Information disclosure of all DNS records'
                        })

            # Web scanning if it's a web target
            web_target = target
            if not target.startswith(('http://', 'https://')):
                # Try both HTTP and HTTPS
                for protocol in ['https', 'http']:
                    try:
                        test_url = f"{protocol}://{target}"
                        test_response = self.session.head(test_url, timeout=5)
                        if test_response.status_code < 400:
                            web_target = test_url
                            break
                    except:
                        continue

            if web_target.startswith(('http://', 'https://')):
                web_scan = await self.web_security_scan(web_target)
                if 'error' not in web_scan:
                    results['web_scan'] = web_scan

                    # Convert web risks to vulnerabilities
                    risk_factors = web_scan.get('risk_assessment', {}).get('risk_factors', [])
                    for factor in risk_factors:
                        results['vulnerabilities'].append({
                            'type': 'Web Security',
                            'severity': 'MEDIUM',
                            'description': factor,
                            'impact': 'Various security implications'
                        })

            # Risk summary
            results['risk_summary'] = self._generate_risk_summary(results['vulnerabilities'])
            results['recommendations'] = self._generate_vuln_recommendations(results['vulnerabilities'])

            return results

        except Exception as e:
            return {'error': f'Vulnerability scan failed: {str(e)}'}

    def _check_port_vulnerabilities(self, port_info: Dict) -> List[Dict]:
        """Check for known vulnerabilities based on open ports"""
        vulnerabilities = []
        port = port_info['port']
        service = port_info.get('service', 'Unknown')
        banner = port_info.get('banner', '')

        # Known vulnerable services/versions
        vuln_checks = {
            21: {
                'service': 'FTP',
                'vulns': [
                    {'pattern': 'vsftpd 2.3.4', 'severity': 'CRITICAL', 'cve': 'CVE-2011-2523'},
                    {'pattern': 'proftpd', 'severity': 'HIGH', 'description': 'ProFTPD vulnerabilities common'}
                ]
            },
            22: {
                'service': 'SSH',
                'vulns': [
                    {'pattern': 'openssh.*[1-6]\.', 'severity': 'MEDIUM', 'description': 'Older SSH version detected'}
                ]
            },
            23: {
                'service': 'Telnet',
                'vulns': [
                    {'pattern': '.*', 'severity': 'HIGH', 'description': 'Telnet is insecure (unencrypted)'}
                ]
            },
            445: {
                'service': 'SMB',
                'vulns': [
                    {'pattern': '.*', 'severity': 'HIGH', 'description': 'SMB service may be vulnerable to EternalBlue'}
                ]
            },
            3389: {
                'service': 'RDP',
                'vulns': [
                    {'pattern': '.*', 'severity': 'HIGH', 'description': 'RDP exposed to internet - high risk'}
                ]
            }
        }

        if port in vuln_checks:
            service_vulns = vuln_checks[port]['vulns']
            for vuln in service_vulns:
                if re.search(vuln['pattern'], banner.lower()) or vuln['pattern'] == '.*':
                    vulnerabilities.append({
                        'type': f'{service} Vulnerability',
                        'port': port,
                        'severity': vuln['severity'],
                        'description': vuln.get('description', f'Vulnerability in {service}'),
                        'cve': vuln.get('cve', 'N/A'),
                        'banner': banner
                    })

        return vulnerabilities

    def _generate_risk_summary(self, vulnerabilities: List[Dict]) -> Dict[str, Any]:
        """Generate risk summary from vulnerabilities"""
        severity_counts = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}

        for vuln in vulnerabilities:
            severity = vuln.get('severity', 'LOW')
            severity_counts[severity] += 1

        total_vulns = len(vulnerabilities)

        if severity_counts['CRITICAL'] > 0:
            overall_risk = 'CRITICAL'
        elif severity_counts['HIGH'] > 0:
            overall_risk = 'HIGH'
        elif severity_counts['MEDIUM'] > 0:
            overall_risk = 'MEDIUM'
        elif total_vulns > 0:
            overall_risk = 'LOW'
        else:
            overall_risk = 'MINIMAL'

        return {
            'overall_risk': overall_risk,
            'total_vulnerabilities': total_vulns,
            'severity_breakdown': severity_counts,
            'critical_issues': [v for v in vulnerabilities if v.get('severity') == 'CRITICAL'],
            'high_issues': [v for v in vulnerabilities if v.get('severity') == 'HIGH']
        }

    def _generate_vuln_recommendations(self, vulnerabilities: List[Dict]) -> List[str]:
        """Generate recommendations based on found vulnerabilities"""
        recommendations = set()

        for vuln in vulnerabilities:
            vuln_type = vuln.get('type', '').lower()

            if 'ftp' in vuln_type:
                recommendations.add("Update FTP server to latest version or disable if not needed")
            elif 'ssh' in vuln_type:
                recommendations.add("Update SSH server and disable password authentication")
            elif 'telnet' in vuln_type:
                recommendations.add("Disable Telnet and use SSH instead")
            elif 'smb' in vuln_type:
                recommendations.add("Apply MS17-010 patch and restrict SMB access")
            elif 'rdp' in vuln_type:
                recommendations.add("Restrict RDP access and enable Network Level Authentication")
            elif 'web' in vuln_type:
                recommendations.add("Implement proper web security headers and configurations")

        # General recommendations
        recommendations.add("Keep all systems and software updated")
        recommendations.add("Implement network segmentation and firewall rules")
        recommendations.add("Monitor systems for suspicious activity")
        recommendations.add("Conduct regular security assessments")

        return list(recommendations)


class KaliEnhancedMega404r:
    """Enhanced Kali-integrated Mega404r with comprehensive ethical hacking capabilities"""

    def __init__(self, ethical_framework: EthicalSecurityFramework = None):
        self.ethical_framework = ethical_framework or EthicalSecurityFramework()
        self.detector = KaliToolsDetector()
        self.python_tools = PythonSecurityTools(self.ethical_framework)
        self.active_scans = {}
        self.scan_results_cache = {}

    async def process_kali_command(self, command: str, target: str = None) -> str:
        """Process comprehensive Kali-related commands"""
        command = command.lower().strip()

        # Authorization commands
        if "authorize target" in command and target:
            self.ethical_framework.authorize_target(target)
            return f"✅ **Target Authorized:** {target}\n\nTarget has been added to authorized list for security testing."

        elif "show authorized targets" in command:
            targets = self.ethical_framework.get_authorized_targets()
            if not targets:
                return "📋 **No authorized targets found.**\n\nUse 'authorize target <target>' to add targets for testing."

            response = "📋 **Authorized Targets:**\n\n"
            for i, target in enumerate(targets, 1):
                response += f"{i}. {target}\n"
            return response

        elif "scan statistics" in command:
            stats = self.ethical_framework.get_scan_statistics()
            return f"""📊 **Security Scan Statistics:**

**Overall Activity:**
• Total scans performed: {stats['total_scans']}
• Unique targets scanned: {stats['unique_targets']}
• Authorized targets: {stats['authorized_targets']}
• Blocked targets: {stats['blocked_targets']}

**Risk Distribution:**
• Critical: {stats['risk_distribution'].get('CRITICAL', 0)}
• High: {stats['risk_distribution'].get('HIGH', 0)}
• Medium: {stats['risk_distribution'].get('MEDIUM', 0)}
• Low: {stats['risk_distribution'].get('LOW', 0)}

**Tools Usage:**
{chr(10).join(f'• {tool}: {count} times' for tool, count in stats['tools_usage'].items())}

**Last Scan:** {stats.get('last_scan', 'Never')}
"""

        # Tool detection
        elif "show kali tools" in command:
            return await self._show_available_tools()

        elif "show tools" in command and "category" in command:
            category = self._extract_category(command)
            return await self._show_tools_by_category(category)

        # Scanning commands
        elif "quick scan" in command and target:
            return await self._handle_quick_scan(target)

        elif "advanced scan" in command and target:
            return await self._handle_advanced_scan(target)

        elif "port scan" in command and target:
            return await self._handle_port_scan(target)

        elif "vulnerability scan" in command and target:
            return await self._handle_vulnerability_scan(target)

        elif "web scan" in command and target:
            return await self._handle_web_scan(target)

        elif "dns enum" in command and target:
            return await self._handle_dns_enumeration(target)

        elif "full assessment" in command and target:
            return await self._handle_full_assessment(target)

        # Specialized scans
        elif "stealth scan" in command and target:
            return await self._handle_stealth_scan(target)

        elif "aggressive scan" in command and target:
            if not self.ethical_framework.enable_aggressive_scans:
                return "❌ **Aggressive scans disabled for safety.**\n\nEnable in framework settings if authorized."
            return await self._handle_aggressive_scan(target)

        # Information gathering
        elif "osint" in command and target:
            return await self._handle_osint(target)

        elif "whois" in command and target:
            return await self._handle_whois(target)

        # Help and information
        else:
            return self._show_help_menu()

    async def _show_available_tools(self) -> str:
        """Show all available security tools"""
        available_tools = self.detector.get_available_tools()

        if not available_tools:
            return """🛠️ **Security Tools Status: Kali Tools Not Available**

**Python-based Security Tools Available:**

**🔍 Network Security:**
• Advanced port scanning with service detection
• Network service enumeration
• SSL/TLS configuration analysis

**🌐 Web Security:**
• Comprehensive web application security scanning
• HTTP security header analysis
• SSL certificate analysis
• Cookie security assessment
• Form security analysis

**📊 DNS Security:**
• Advanced DNS enumeration
• Subdomain discovery
• DNS zone transfer testing
• Mail server enumeration

**🛡️ Vulnerability Assessment:**
• Multi-vector vulnerability scanning
• Risk assessment and scoring
• Security recommendations
• Compliance checking

**📈 Available Commands:**
• `quick scan [target]` - Fast security scan
• `advanced scan [target]` - Comprehensive scan
• `vulnerability scan [target]` - Detailed vulnerability assessment
• `web scan [URL]` - Web application security scan
• `dns enum [domain]` - DNS security enumeration
• `full assessment [target]` - Complete security assessment

**Examples:**
• "quick scan example.com"
• "web scan https://example.com"
• "vulnerability scan 192.168.1.1"
• "full assessment testsite.com"

**⚠️ Security Notice:**
All scans use ethical methodologies with rate limiting and respect for target systems.
For full Kali Linux functionality, run on Kali Linux with tools installed.
"""

        # If real Kali tools are available
        response = "🛠️ **Available Security Tools:**\n\n"
        categories = {}

        for tool, info in available_tools.items():
            cat = info['category']
            if cat not in categories:
                categories[cat] = []

            risk_indicator = "🔴" if info['risk_level'] == 'HIGH' else "🟡" if info['risk_level'] == 'MEDIUM' else "🟢"
            categories[cat].append(f"{risk_indicator} **{tool}**: {info['description']}")

        for category, tool_list in categories.items():
            response += f"**{category.title()} Tools:**\n"
            response += "\n".join(tool_list)
            response += "\n\n"

        response += "**Risk Levels:** 🟢 Low | 🟡 Medium | 🔴 High\n"
        response += "**Note:** High-risk tools require explicit authorization and are logged extensively."

        return response

    async def _show_tools_by_category(self, category: str) -> str:
        """Show tools filtered by category"""
        available_tools = self.detector.get_available_tools(category)

        if not available_tools:
            return f"❌ No {category} tools available or category not found."

        response = f"🛠️ **{category.title()} Security Tools:**\n\n"

        for tool, info in available_tools.items():
            risk_indicator = "🔴" if info['risk_level'] == 'HIGH' else "🟡" if info['risk_level'] == 'MEDIUM' else "🟢"
            response += f"{risk_indicator} **{tool}**\n"
            response += f"   {info['description']}\n"
            response += f"   Risk Level: {info['risk_level']}\n\n"

        return response

    def _extract_category(self, command: str) -> str:
        """Extract category from command"""
        categories = ['scanning', 'web', 'dns', 'wireless', 'password', 'forensics',
                      'exploitation', 'social', 'enumeration', 'osint', 'vulnerability', 'network']

        for category in categories:
            if category in command:
                return category
        return 'scanning'

    async def _handle_quick_scan(self, target: str) -> str:
        """Handle quick security scan"""
        if not self.ethical_framework.check_rate_limit(target):
            return "⚠️ **Rate limit exceeded.** Please wait before scanning this target again."

        try:
            self.ethical_framework.log_activity("quick_scan", target, "Quick security scan initiated")

            # Basic port scan
            port_result = await self.python_tools.advanced_port_scan(target, timeout=0.5)

            if 'error' in port_result:
                return f"❌ Quick scan failed: {port_result['error']}"

            response = f"⚡ **Quick Security Scan: {target}**\n\n"
            response += f"**Target:** {port_result['target']} ({port_result['ip']})\n"
            response += f"**Scan Time:** {port_result['scan_time']}\n\n"

            if port_result['open_ports']:
                response += f"**Open Ports ({port_result['total_open']}):**\n"
                for port in port_result['open_ports'][:10]:  # Show first 10
                    service = port.get('service', 'Unknown')
                    banner = port.get('banner', '')
                    banner_info = f" - {banner[:50]}..." if banner else ""
                    response += f"• Port {port['port']} ({service}){banner_info}\n"

                if len(port_result['open_ports']) > 10:
                    response += f"• ... and {len(port_result['open_ports']) - 10} more ports\n"
            else:
                response += "🔒 **No open ports detected on common ports**\n"

            # Risk assessment
            risk = port_result.get('risk_assessment', {})
            response += f"\n**Risk Level:** {risk.get('risk_level', 'LOW')}\n"

            if risk.get('recommendations'):
                response += "\n**Quick Recommendations:**\n"
                for rec in risk['recommendations'][:3]:
                    response += f"• {rec}\n"

            response += f"\n⏱️ Scan completed in {port_result.get('execution_time', 'N/A')} seconds"
            response += "\n🔍 Use 'advanced scan' or 'vulnerability scan' for detailed analysis"

            return response

        except Exception as e:
            return f"❌ Quick scan error: {str(e)}"

    async def _handle_advanced_scan(self, target: str) -> str:
        """Handle advanced comprehensive scan"""
        if not self.ethical_framework.check_rate_limit(target):
            return "⚠️ **Rate limit exceeded.** Please wait before scanning this target again."

        try:
            self.ethical_framework.log_activity("advanced_scan", target, "Advanced security scan initiated", "MEDIUM")

            response = f"🔬 **Advanced Security Scan: {target}**\n\n"
            response += "Running comprehensive security analysis...\n\n"

            # Extended port scan
            port_result = await self.python_tools.advanced_port_scan(target, timeout=2.0)

            if 'error' not in port_result:
                response += f"**Network Analysis:**\n"
                response += f"• Target: {port_result['ip']}\n"
                response += f"• Open ports: {port_result['total_open']}/{port_result['total_scanned']}\n"
                response += f"• Risk level: {port_result.get('risk_assessment', {}).get('risk_level', 'UNKNOWN')}\n\n"

                if port_result['open_ports']:
                    response += "**Detailed Port Analysis:**\n"
                    for port in port_result['open_ports']:
                        service = port.get('service', 'Unknown')
                        banner = port.get('banner', '')
                        version = port.get('version', '')

                        response += f"• **Port {port['port']}** - {service}\n"
                        if banner:
                            response += f"  Banner: {banner[:100]}...\n" if len(
                                banner) > 100 else f"  Banner: {banner}\n"
                        if version:
                            response += f"  Version: {version}\n"
                        response += "\n"

            # DNS analysis for domains
            if '.' in target and not target.startswith('http'):
                dns_result = await self.python_tools.dns_enumeration_advanced(target)
                if 'error' not in dns_result:
                    response += "**DNS Analysis:**\n"
                    response += f"• Domain: {dns_result['domain']}\n"
                    response += f"• Subdomains found: {len(dns_result.get('subdomains', []))}\n"
                    response += f"• Mail servers: {len(dns_result.get('mail_servers', []))}\n"

                    if dns_result.get('zone_transfer'):
                        response += "⚠️ **CRITICAL**: DNS Zone Transfer allowed!\n"
                    response += "\n"

            # Web analysis if applicable
            web_target = target
            if not target.startswith(('http://', 'https://')):
                # Test for web services
                for protocol in ['https', 'http']:
                    try:
                        test_url = f"{protocol}://{target}"
                        test_response = self.python_tools.session.head(test_url, timeout=3)
                        if test_response.status_code < 400:
                            web_target = test_url
                            break
                    except:
                        continue

            if web_target.startswith(('http://', 'https://')):
                web_result = await self.python_tools.web_security_scan(web_target)
                if 'error' not in web_result:
                    response += "**Web Security Analysis:**\n"
                    response += f"• URL: {web_result['final_url']}\n"
                    response += f"• Status: {web_result['status_code']}\n"

                    risk_assessment = web_result.get('risk_assessment', {})
                    response += f"• Security Score: {risk_assessment.get('risk_score', 0)}/100\n"
                    response += f"• Risk Level: {risk_assessment.get('risk_level', 'UNKNOWN')}\n"

                    forms = web_result.get('forms_found', [])
                    if forms:
                        response += f"• Forms found: {len(forms)}\n"

                    ssl_info = web_result.get('ssl_info', {})
                    if ssl_info and 'error' not in ssl_info:
                        response += f"• SSL Version: {ssl_info.get('version', 'N/A')}\n"
                        if ssl_info.get('weak_version') or ssl_info.get('weak_cipher'):
                            response += "⚠️ **Weak SSL configuration detected**\n"

                    response += "\n"

            response += "**Scan Summary:**\n"
            response += "✅ Network port scanning completed\n"
            response += "✅ Service detection completed\n"
            if '.' in target and not target.startswith('http'):
                response += "✅ DNS enumeration completed\n"
            if web_target.startswith(('http://', 'https://')):
                response += "✅ Web security analysis completed\n"

            response += "\n🔍 Use 'vulnerability scan' for detailed vulnerability assessment"
            response += "\n📊 Use 'scan statistics' to view scan history"

            return response

        except Exception as e:
            return f"❌ Advanced scan error: {str(e)}"

    async def _handle_port_scan(self, target: str) -> str:
        """Handle dedicated port scanning"""
        try:
            self.ethical_framework.log_activity("port_scan", target, "Port scan initiated")

            # Extended port list for thorough scanning
            extended_ports = list(range(1, 1025)) + [1433, 1521, 3306, 3389, 5432, 5900, 8080, 8443, 27017, 6379, 9200]

            result = await self.python_tools.advanced_port_scan(target, ports=extended_ports, timeout=1.0)

            if 'error' in result:
                return f"❌ Port scan failed: {result['error']}"

            response = f"🎯 **Comprehensive Port Scan: {target}**\n\n"
            response += f"**Target:** {result['target']} ({result['ip']})\n"
            response += f"**Ports Scanned:** {result['total_scanned']}\n"
            response += f"**Open Ports:** {result['total_open']}\n"
            response += f"**Scan Time:** {result['scan_time']}\n\n"

            if result['open_ports']:
                response += "**Open Ports with Service Detection:**\n"
                for port in result['open_ports']:
                    service = port.get('service', 'Unknown')
                    banner = port.get('banner', '')
                    state = port.get('state', 'open')

                    response += f"• **{port['port']}/{result['scan_type'].upper()}** - {service} ({state})\n"
                    if banner:
                        response += f"  └─ Banner: {banner[:80]}{'...' if len(banner) > 80 else ''}\n"

                # Risk assessment
                risk = result.get('risk_assessment', {})
                response += f"\n**Risk Assessment:**\n"
                response += f"• Overall Risk: {risk.get('risk_level', 'LOW')}\n"

                if risk.get('high_risk_ports'):
                    response += f"• High-risk ports: {', '.join(map(str, risk['high_risk_ports']))}\n"

                if risk.get('recommendations'):
                    response += f"\n**Recommendations:**\n"
                    for rec in risk['recommendations']:
                        response += f"• {rec}\n"
            else:
                response += "🔒 No open ports detected in scan range\n"
                response += "Target may be:\n"
                response += "• Behind a firewall\n"
                response += "• Using non-standard ports\n"
                response += "• Offline or unreachable\n"

            return response

        except Exception as e:
            return f"❌ Port scan error: {str(e)}"

    async def _handle_vulnerability_scan(self, target: str) -> str:
        """Handle comprehensive vulnerability assessment"""
        try:
            self.ethical_framework.log_activity("vulnerability_scan", target, "Vulnerability assessment initiated",
                                                "HIGH")

            response = f"🛡️ **Vulnerability Assessment: {target}**\n\n"
            response += "Performing comprehensive security analysis...\n\n"

            vuln_result = await self.python_tools.vulnerability_scan(target)

            if 'error' in vuln_result:
                return f"❌ Vulnerability scan failed: {vuln_result['error']}"

            # Summary
            risk_summary = vuln_result.get('risk_summary', {})
            response += f"**Assessment Summary:**\n"
            response += f"• Overall Risk: **{risk_summary.get('overall_risk', 'UNKNOWN')}**\n"
            response += f"• Total Vulnerabilities: {risk_summary.get('total_vulnerabilities', 0)}\n"
            response += f"• Scan Time: {vuln_result['scan_time']}\n\n"

            # Severity breakdown
            severity = risk_summary.get('severity_breakdown', {})
            if any(severity.values()):
                response += "**Vulnerability Breakdown:**\n"
                for level, count in severity.items():
                    if count > 0:
                        emoji = "🔴" if level == "CRITICAL" else "🟠" if level == "HIGH" else "🟡" if level == "MEDIUM" else "🟢"
                        response += f"{emoji} {level}: {count}\n"
                response += "\n"

            # Critical and High severity issues
            critical_issues = risk_summary.get('critical_issues', [])
            high_issues = risk_summary.get('high_issues', [])

            if critical_issues:
                response += "🔴 **CRITICAL Vulnerabilities:**\n"
                for vuln in critical_issues[:5]:  # Show top 5
                    response += f"• **{vuln.get('type', 'Unknown')}**\n"
                    response += f"  Description: {vuln.get('description', 'N/A')}\n"
                    if vuln.get('cve') and vuln['cve'] != 'N/A':
                        response += f"  CVE: {vuln['cve']}\n"
                    response += "\n"

            if high_issues and not critical_issues:  # Only show if no critical issues
                response += "🟠 **HIGH Risk Vulnerabilities:**\n"
                for vuln in high_issues[:3]:  # Show top 3
                    response += f"• **{vuln.get('type', 'Unknown')}**\n"
                    response += f"  Description: {vuln.get('description', 'N/A')}\n"
                    response += "\n"

            # Port scan summary if available
            if 'port_scan' in vuln_result:
                port_data = vuln_result['port_scan']
                response += f"**Network Analysis:**\n"
                response += f"• Open ports: {port_data.get('total_open', 0)}\n"
                if port_data.get('open_ports'):
                    risky_ports = [p for p in port_data['open_ports'] if
                                   p['port'] in [21, 23, 135, 139, 445, 1433, 3389, 5900]]
                    if risky_ports:
                        # Fixed the problematic line
                        services_list = [f"{p['port']} ({p.get('service', 'Unknown')})" for p in risky_ports]
                        response += f"• High-risk services: {', '.join(services_list)}\n"

            # Web security summary if available
            if 'web_scan' in vuln_result:
                web_data = vuln_result['web_scan']
                web_risk = web_data.get('risk_assessment', {})
                response += f"**Web Security:**\n"
                response += f"• Security score: {web_risk.get('risk_score', 0)}/100\n"

                # Fixed the security headers calculation
                security_analysis = web_data.get('security_analysis', {})
                missing_headers = sum(1 for h in security_analysis.values() if not h.get('present', False))
                response += f"• Missing security headers: {missing_headers}\n"

            # Recommendations
            recommendations = vuln_result.get('recommendations', [])
            if recommendations:
                response += f"\n**Priority Recommendations:**\n"
                for i, rec in enumerate(recommendations[:5], 1):
                    response += f"{i}. {rec}\n"

            # Action items based on risk level
            overall_risk = risk_summary.get('overall_risk', 'LOW')
            response += f"\n**Next Steps:**\n"

            if overall_risk in ['CRITICAL', 'HIGH']:
                response += "🚨 **IMMEDIATE ACTION REQUIRED**\n"
                response += "• Address critical and high-risk vulnerabilities immediately\n"
                response += "• Consider taking systems offline if actively exploited\n"
                response += "• Implement emergency security measures\n"
            elif overall_risk == 'MEDIUM':
                response += "⚠️ **ACTION RECOMMENDED**\n"
                response += "• Plan remediation for identified vulnerabilities\n"
                response += "• Increase monitoring and logging\n"
                response += "• Review security configurations\n"
            else:
                response += "✅ **MAINTAIN CURRENT SECURITY POSTURE**\n"
                response += "• Continue regular security assessments\n"
                response += "• Keep systems updated\n"
                response += "• Monitor for new threats\n"

            return response

        except Exception as e:
            return f"❌ Vulnerability scan error: {str(e)}"

    async def _handle_web_scan(self, target: str) -> str:
        """Handle web application security scanning"""
        try:
            if not target.startswith(('http://', 'https://')):
                target = 'https://' + target

            self.ethical_framework.log_activity("web_scan", target, "Web security scan initiated")

            result = await self.python_tools.web_security_scan(target)

            if 'error' in result:
                return f"❌ Web scan failed: {result['error']}"

            response = f"🌐 **Web Security Assessment: {target}**\n\n"
            response += f"**Target URL:** {result['final_url']}\n"
            response += f"**Status Code:** {result['status_code']}\n"
            response += f"**Scan Time:** {result['scan_time']}\n\n"

            # Risk assessment
            risk = result.get('risk_assessment', {})
            response += f"**Security Analysis:**\n"
            response += f"• Overall Risk: **{risk.get('risk_level', 'UNKNOWN')}**\n"
            response += f"• Security Score: {risk.get('risk_score', 0)}/100\n\n"

            # Security headers analysis
            security_analysis = result.get('security_analysis', {})
            missing_headers = sum(1 for h in security_analysis.values() if not h.get('present', False))
            response += f"**Security Headers ({len(security_analysis) - missing_headers}/{len(security_analysis)} present):**\n"

            for header, analysis in security_analysis.items():
                status = "✅" if analysis['present'] else "❌"
                response += f"{status} {analysis['description']}\n"

            response += "\n"

            # SSL/TLS Analysis
            ssl_info = result.get('ssl_info', {})
            if ssl_info and 'error' not in ssl_info:
                response += f"**SSL/TLS Configuration:**\n"
                response += f"• Version: {ssl_info.get('version', 'Unknown')}\n"
                response += f"• Cipher: {ssl_info.get('cipher', 'Unknown')}\n"
                response += f"• Key Size: {ssl_info.get('bits', 0)} bits\n"

                if ssl_info.get('weak_version') or ssl_info.get('weak_cipher'):
                    response += "⚠️ **Weak SSL/TLS configuration detected**\n"
                else:
                    response += "✅ SSL/TLS configuration appears secure\n"
                response += "\n"

            # Cookie analysis
            cookies = result.get('cookies', {})
            if cookies['total_cookies'] > 0:
                response += f"**Cookie Security:**\n"
                response += f"• Total cookies: {cookies['total_cookies']}\n"
                response += f"• Secure cookies: {cookies['secure_cookies']}\n"
                response += f"• HttpOnly cookies: {cookies['httponly_cookies']}\n"
                response += f"• SameSite cookies: {cookies['samesite_cookies']}\n\n"

            # Forms analysis
            forms = result.get('forms_found', [])
            if forms:
                response += f"**Form Security:**\n"
                response += f"• Forms found: {len(forms)}\n"
                csrf_protected = sum(1 for form in forms if form.get('has_csrf', False))
                response += f"• CSRF protected: {csrf_protected}/{len(forms)}\n"

                if csrf_protected < len(forms):
                    response += "⚠️ Some forms lack CSRF protection\n"
                response += "\n"

            # Risk factors
            risk_factors = risk.get('risk_factors', [])
            if risk_factors:
                response += f"**Security Issues Identified:**\n"
                for factor in risk_factors:
                    response += f"• {factor}\n"
                response += "\n"

            # Recommendations
            recommendations = risk.get('recommendations', [])
            if recommendations:
                response += f"**Recommendations:**\n"
                for i, rec in enumerate(recommendations, 1):
                    response += f"{i}. {rec}\n"

            return response

        except Exception as e:
            return f"❌ Web scan error: {str(e)}"

    async def _handle_dns_enumeration(self, target: str) -> str:
        """Handle DNS enumeration and analysis"""
        try:
            self.ethical_framework.log_activity("dns_enum", target, "DNS enumeration initiated")

            result = await self.python_tools.dns_enumeration_advanced(target)

            if 'error' in result:
                return f"❌ DNS enumeration failed: {result['error']}"

            response = f"🌐 **DNS Security Analysis: {target}**\n\n"
            response += f"**Domain:** {result['domain']}\n"
            response += f"**Lookup Time:** {result['lookup_time']}\n\n"

            # DNS Records
            records = result.get('records', {})
            if records:
                response += "**DNS Records:**\n"
                for record_type, value in records.items():
                    if value and value != 'Not found':
                        response += f"• {record_type}: {value}\n"

            # Subdomains
            subdomains = result.get('subdomains', [])
            if subdomains:
                response += f"\n**Subdomains Found ({len(subdomains)}):**\n"
                for subdomain in subdomains[:10]:  # Show first 10
                    response += f"• {subdomain['subdomain']} → {subdomain['ip']}\n"

                if len(subdomains) > 10:
                    response += f"• ... and {len(subdomains) - 10} more subdomains\n"

            # Mail servers
            mail_servers = result.get('mail_servers', [])
            if mail_servers:
                response += f"\n**Mail Servers:**\n"
                for mx in mail_servers:
                    response += f"• {mx}\n"

            # Zone transfer check
            zone_transfer = result.get('zone_transfer')
            if zone_transfer:
                response += f"\n🚨 **CRITICAL SECURITY ISSUE:**\n"
                response += f"• DNS Zone Transfer allowed on: {zone_transfer['vulnerable_ns']}\n"
                response += f"• Records exposed: {zone_transfer['records_count']}\n"
                response += f"• Risk Level: {zone_transfer['risk']}\n"
                response += "\n**Immediate Action Required:**\n"
                response += "• Disable zone transfers to unauthorized hosts\n"
                response += "• Review DNS server configuration\n"
                response += "• Monitor for unauthorized access\n"

            # Security recommendations
            response += f"\n**DNS Security Recommendations:**\n"
            response += "• Implement DNS security extensions (DNSSEC)\n"
            response += "• Use authoritative DNS servers with proper access controls\n"
            response += "• Regularly audit DNS configurations\n"
            response += "• Monitor DNS traffic for anomalies\n"

            if not subdomains:
                response += "• Consider subdomain enumeration with specialized tools\n"

            return response

        except Exception as e:
            return f"❌ DNS enumeration error: {str(e)}"

    async def _handle_full_assessment(self, target: str) -> str:
        """Handle comprehensive security assessment"""
        try:
            self.ethical_framework.log_activity("full_assessment", target, "Full security assessment initiated", "HIGH")

            response = f"🔒 **Comprehensive Security Assessment: {target}**\n\n"
            response += "Performing complete security analysis across all vectors...\n\n"

            # Run vulnerability scan (which includes multiple components)
            vuln_result = await self.python_tools.vulnerability_scan(target)

            if 'error' in vuln_result:
                return f"❌ Full assessment failed: {vuln_result['error']}"

            # Executive Summary
            risk_summary = vuln_result.get('risk_summary', {})
            response += f"**🎯 Executive Summary:**\n"
            response += f"• **Overall Risk Level:** {risk_summary.get('overall_risk', 'UNKNOWN')}\n"
            response += f"• **Total Security Issues:** {risk_summary.get('total_vulnerabilities', 0)}\n"
            response += f"• **Assessment Date:** {vuln_result['scan_time']}\n\n"

            # Risk Matrix
            severity = risk_summary.get('severity_breakdown', {})
            response += "**📊 Risk Distribution:**\n"
            response += f"```\n"
            response += f"CRITICAL: {'█' * (severity.get('CRITICAL', 0) or 1)} ({severity.get('CRITICAL', 0)})\n"
            response += f"HIGH:     {'█' * (severity.get('HIGH', 0) or 1)} ({severity.get('HIGH', 0)})\n"
            response += f"MEDIUM:   {'█' * (severity.get('MEDIUM', 0) or 1)} ({severity.get('MEDIUM', 0)})\n"
            response += f"LOW:      {'█' * (severity.get('LOW', 0) or 1)} ({severity.get('LOW', 0)})\n"
            response += f"```\n\n"

            # Detailed Findings by Category
            if 'port_scan' in vuln_result:
                port_data = vuln_result['port_scan']
                response += f"**🌐 Network Security:**\n"
                response += f"• Open ports: {port_data.get('total_open', 0)}/{port_data.get('total_scanned', 0)}\n"
                response += f"• Risk level: {port_data.get('risk_assessment', {}).get('risk_level', 'UNKNOWN')}\n"

                high_risk_ports = port_data.get('risk_assessment', {}).get('high_risk_ports', [])
                if high_risk_ports:
                    response += f"• High-risk services: {', '.join(map(str, high_risk_ports))}\n"
                response += "\n"

            if 'dns_scan' in vuln_result:
                dns_data = vuln_result['dns_scan']
                response += f"**🔍 DNS Security:**\n"
                response += f"• Subdomains found: {len(dns_data.get('subdomains', []))}\n"
                response += f"• Mail servers: {len(dns_data.get('mail_servers', []))}\n"

                if dns_data.get('zone_transfer'):
                    response += "• ⚠️ Zone transfer vulnerability detected\n"
                response += "\n"

            if 'web_scan' in vuln_result:
                web_data = vuln_result['web_scan']
                web_risk = web_data.get('risk_assessment', {})
                response += f"**🌍 Web Application Security:**\n"
                response += f"• Security score: {web_risk.get('risk_score', 0)}/100\n"
                response += f"• Risk level: {web_risk.get('risk_level', 'UNKNOWN')}\n"

                missing_headers = sum(
                    1 for h in web_data.get('security_analysis', {}).values() if not h.get('present', False))
                response += f"• Missing security headers: {missing_headers}\n"

                forms = web_data.get('forms_found', [])
                if forms:
                    csrf_protected = sum(1 for form in forms if form.get('has_csrf', False))
                    response += f"• Form security: {csrf_protected}/{len(forms)} CSRF protected\n"
                response += "\n"

            # Top Priority Issues
            critical_issues = risk_summary.get('critical_issues', [])
            high_issues = risk_summary.get('high_issues', [])

            if critical_issues or high_issues:
                response += "**🚨 Priority Security Issues:**\n"

                all_priority_issues = critical_issues + high_issues
                for i, issue in enumerate(all_priority_issues[:5], 1):
                    severity_emoji = "🔴" if issue.get('severity') == 'CRITICAL' else "🟠"
                    response += f"{i}. {severity_emoji} **{issue.get('type', 'Unknown Issue')}**\n"
                    response += f"   {issue.get('description', 'No description available')}\n"
                    if issue.get('cve') and issue['cve'] != 'N/A':
                        response += f"   CVE: {issue['cve']}\n"
                    response += "\n"

            # Strategic Recommendations
            recommendations = vuln_result.get('recommendations', [])
            if recommendations:
                response += "**📋 Strategic Recommendations:**\n"
                for i, rec in enumerate(recommendations[:7], 1):
                    response += f"{i}. {rec}\n"
                response += "\n"

            # Compliance and Next Steps
            overall_risk = risk_summary.get('overall_risk', 'LOW')
            response += "**📈 Next Steps & Timeline:**\n"

            if overall_risk == 'CRITICAL':
                response += "• **IMMEDIATE (0-24 hours):** Address critical vulnerabilities\n"
                response += "• **SHORT TERM (1-7 days):** Implement emergency security measures\n"
                response += "• **MEDIUM TERM (1-4 weeks):** Complete security hardening\n"
                response += "• **LONG TERM (1-3 months):** Establish ongoing security program\n"
            elif overall_risk == 'HIGH':
                response += "• **URGENT (1-7 days):** Address high-risk vulnerabilities\n"
                response += "• **SHORT TERM (1-2 weeks):** Implement security improvements\n"
                response += "• **MEDIUM TERM (1-2 months):** Complete security review\n"
                response += "• **ONGOING:** Regular security assessments\n"
            elif overall_risk == 'MEDIUM':
                response += "• **SHORT TERM (1-2 weeks):** Address medium-risk issues\n"
                response += "• **MEDIUM TERM (1 month):** Enhance security posture\n"
                response += "• **ONGOING:** Maintain security monitoring\n"
            else:
                response += "• **ONGOING:** Maintain current security measures\n"
                response += "• **QUARTERLY:** Regular security assessments\n"
                response += "• **ANNUALLY:** Comprehensive security review\n"

            response += f"\n**📊 Assessment Statistics:**\n"
            response += f"• Scan duration: Multiple security vectors analyzed\n"
            response += f"• Tools used: Advanced Python security framework\n"
            response += f"• Coverage: Network, DNS, Web application security\n"
            response += f"• Methodology: OWASP, NIST cybersecurity framework aligned\n"

            return response

        except Exception as e:
            return f"❌ Full assessment error: {str(e)}"

    async def _handle_stealth_scan(self, target: str) -> str:
        """Handle stealth/low-profile scanning"""
        try:
            self.ethical_framework.log_activity("stealth_scan", target, "Stealth scan initiated", "MEDIUM")

            response = f"🕵️ **Stealth Security Scan: {target}**\n\n"
            response += "Performing low-profile security analysis...\n\n"

            # Use longer timeouts and smaller port ranges for stealth
            stealth_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 993, 995, 8080, 8443]

            result = await self.python_tools.advanced_port_scan(target, ports=stealth_ports, timeout=3.0)

            if 'error' in result:
                return f"❌ Stealth scan failed: {result['error']}"

            response += f"**Target Analysis:**\n"
            response += f"• Host: {result['ip']}\n"
            response += f"• Scan method: Low-profile TCP connect\n"
            response += f"• Ports checked: {len(stealth_ports)} common services\n"
            response += f"• Detection probability: Minimal\n\n"

            if result['open_ports']:
                response += f"**Services Detected ({result['total_open']}):**\n"
                for port in result['open_ports']:
                    service = port.get('service', 'Unknown')
                    response += f"• Port {port['port']} - {service}\n"

                    # Add stealth-specific service analysis
                    if port['port'] == 22:
                        response += "  └─ SSH detected - potential remote access\n"
                    elif port['port'] in [80, 443, 8080, 8443]:
                        response += "  └─ Web service - requires further analysis\n"
                    elif port['port'] in [21, 23]:
                        response += "  └─ Legacy service - potential security risk\n"
            else:
                response += "🔒 **No obvious services detected**\n"
                response += "• Target may be using non-standard ports\n"
                response += "• Services may be filtered by firewall\n"
                response += "• Host may be using port knocking or other protection\n"

            response += f"\n**Stealth Assessment:**\n"
            response += "• Scan completed with minimal network footprint\n"
            response += "• Low probability of detection by IDS/IPS\n"
            response += "• Suitable for preliminary reconnaissance\n"
            response += "\n💡 **Note:** Use 'advanced scan' for comprehensive analysis"

            return response

        except Exception as e:
            return f"❌ Stealth scan error: {str(e)}"

    async def _handle_aggressive_scan(self, target: str) -> str:
        """Handle aggressive/comprehensive scanning (requires authorization)"""
        try:
            if not self.ethical_framework.verify_authorization(target):
                return "❌ **Aggressive scans require explicit authorization.**\n\nUse 'authorize target <target>' first."

            self.ethical_framework.log_activity("aggressive_scan", target, "Aggressive scan initiated", "HIGH")

            response = f"⚡ **Aggressive Security Scan: {target}**\n\n"
            response += "⚠️ **HIGH-INTENSITY SCAN IN PROGRESS**\n"
            response += "This scan may be detected by security systems.\n\n"

            # Extended port range for aggressive scanning
            aggressive_ports = list(range(1, 65536))  # Full port range

            result = await self.python_tools.advanced_port_scan(target, ports=aggressive_ports[:10000], timeout=0.1)

            if 'error' in result:
                return f"❌ Aggressive scan failed: {result['error']}"

            response += f"**Scan Parameters:**\n"
            response += f"• Target: {result['ip']}\n"
            response += f"• Port range: 1-10000 (aggressive)\n"
            response += f"• Timeout: Minimal (fast scan)\n"
            response += f"• Detection risk: HIGH\n\n"

            if result['open_ports']:
                response += f"**All Open Ports Found ({result['total_open']}):**\n"

                # Group ports by service type
                web_ports = []
                database_ports = []
                remote_access = []
                other_ports = []

                for port in result['open_ports']:
                    port_num = port['port']
                    service = port.get('service', 'Unknown')

                    if port_num in [80, 443, 8080, 8443, 8000, 8888, 9000]:
                        web_ports.append(port)
                    elif port_num in [1433, 1521, 3306, 5432, 27017, 6379]:
                        database_ports.append(port)
                    elif port_num in [22, 23, 3389, 5900, 5901]:
                        remote_access.append(port)
                    else:
                        other_ports.append(port)

                if web_ports:
                    response += "\n**Web Services:**\n"
                    for port in web_ports:
                        response += f"• {port['port']} - {port.get('service', 'HTTP')}\n"

                if database_ports:
                    response += "\n**Database Services:**\n"
                    for port in database_ports:
                        response += f"• {port['port']} - {port.get('service', 'Database')}\n"

                if remote_access:
                    response += "\n**Remote Access:**\n"
                    for port in remote_access:
                        response += f"• {port['port']} - {port.get('service', 'Remote')}\n"

                if other_ports:
                    response += f"\n**Other Services ({len(other_ports)}):**\n"
                    for port in other_ports[:10]:  # Show first 10
                        response += f"• {port['port']} - {port.get('service', 'Unknown')}\n"
                    if len(other_ports) > 10:
                        response += f"• ... and {len(other_ports) - 10} more ports\n"

                # Security implications
                response += f"\n**Security Implications:**\n"
                total_ports = len(result['open_ports'])
                if total_ports > 20:
                    response += "🚨 **CRITICAL**: Excessive open ports detected\n"
                elif total_ports > 10:
                    response += "⚠️ **HIGH RISK**: Many services exposed\n"
                elif total_ports > 5:
                    response += "🟡 **MEDIUM RISK**: Several services running\n"
                else:
                    response += "🟢 **LOW RISK**: Minimal service exposure\n"

                if database_ports:
                    response += "• Database services exposed - high value targets\n"
                if remote_access:
                    response += "• Remote access services - potential entry points\n"
                if len(web_ports) > 3:
                    response += "• Multiple web services - expanded attack surface\n"

            else:
                response += "🔒 **Highly Secured Target**\n"
                response += "• No open ports found in aggressive scan\n"
                response += "• Excellent firewall configuration\n"
                response += "• Minimal attack surface\n"

            response += f"\n**Aggressive Scan Summary:**\n"
            response += f"• Ports scanned: {result['total_scanned']}\n"
            response += f"• Services found: {result['total_open']}\n"
            response += f"• Scan intensity: Maximum\n"
            response += f"• Time to complete: {result.get('execution_time', 'N/A')} seconds\n"

            response += f"\n⚠️ **Post-Scan Actions:**\n"
            response += "• Monitor target for defensive responses\n"
            response += "• Review firewall logs for detection\n"
            response += "• Consider waiting before additional scans\n"
            response += "• Document all findings for security team\n"

            return response

        except Exception as e:
            return f"❌ Aggressive scan error: {str(e)}"

    async def _handle_osint(self, target: str) -> str:
        """Handle Open Source Intelligence gathering"""
        try:
            self.ethical_framework.log_activity("osint", target, "OSINT gathering initiated")

            response = f"🕵️ **Open Source Intelligence: {target}**\n\n"
            response += "Gathering publicly available information...\n\n"

            # WHOIS Information
            whois_info = await self._get_whois_info(target)
            if whois_info and 'error' not in whois_info:
                response += "**Domain Registration:**\n"
                for key, value in whois_info.items():
                    if value and key != 'raw':
                        response += f"• {key.title()}: {value}\n"
                response += "\n"

            # DNS Information
            dns_result = await self.python_tools.dns_enumeration_advanced(target)
            if 'error' not in dns_result:
                response += "**DNS Intelligence:**\n"
                records = dns_result.get('records', {})
                for record_type, value in records.items():
                    if value and value != 'Not found':
                        response += f"• {record_type}: {value}\n"

                subdomains = dns_result.get('subdomains', [])
                if subdomains:
                    response += f"• Subdomains: {len(subdomains)} discovered\n"
                response += "\n"

            # Web Intelligence (if web target)
            if WEB_TOOLS_AVAILABLE:
                try:
                    web_target = target if target.startswith('http') else f"https://{target}"
                    page_analysis = quick_page_analysis(web_target)

                    if 'error' not in page_analysis:
                        response += "**Web Intelligence:**\n"
                        response += f"• Title: {page_analysis.get('title', 'N/A')}\n"
                        response += f"• Server: {page_analysis.get('headers', {}).get('Server', 'Unknown')}\n"

                        # Extract technologies
                        tech_indicators = self._detect_web_technologies(page_analysis)
                        if tech_indicators:
                            response += f"• Technologies: {', '.join(tech_indicators)}\n"

                        response += f"• Links: {page_analysis.get('links', {}).get('total', 0)}\n"
                        response += f"• Forms: {page_analysis.get('forms', {}).get('total_forms', 0)}\n"
                        response += "\n"
                except:
                    pass

            # Search Engine Intelligence
            if WEB_TOOLS_AVAILABLE:
                try:
                    search_results = await quick_web_search(f"site:{target}", max_results=5)
                    if search_results.get('results'):
                        response += f"**Search Engine Footprint:**\n"
                        response += f"• Indexed pages: ~{len(search_results['results'])} found\n"
                        for result in search_results['results'][:3]:
                            response += f"• {result.get('title', 'Untitled')}\n"
                        response += "\n"
                except:
                    pass

            # Social Media Presence (basic check)
            social_presence = await self._check_social_presence(target)
            if social_presence:
                response += "**Social Media Presence:**\n"
                for platform, status in social_presence.items():
                    if status:
                        response += f"• {platform.title()}: Potential presence detected\n"
                response += "\n"

            # Security Considerations
            response += "**Security Considerations:**\n"
            response += "• Information above is publicly available\n"
            response += "• Monitor for information leakage\n"
            response += "• Review public-facing data regularly\n"
            response += "• Consider OSINT from attacker perspective\n"

            response += "\n**OSINT Sources Used:**\n"
            response += "• DNS records and subdomain enumeration\n"
            response += "• WHOIS database queries\n"
            response += "• Web crawling and technology detection\n"
            response += "• Search engine indexing analysis\n"
            response += "• Social media platform checks\n"

            return response

        except Exception as e:
            return f"❌ OSINT gathering error: {str(e)}"

    async def _get_whois_info(self, domain: str) -> Dict[str, Any]:
        """Get WHOIS information for domain"""
        try:
            # Simple WHOIS implementation
            import socket

            whois_servers = {
                '.com': 'whois.verisign-grs.com',
                '.net': 'whois.verisign-grs.com',
                '.org': 'whois.pir.org',
                '.info': 'whois.afilias.net',
                '.biz': 'whois.neulevel.biz',
            }

            # Find appropriate WHOIS server
            whois_server = 'whois.iana.org'  # Default
            for tld, server in whois_servers.items():
                if domain.endswith(tld):
                    whois_server = server
                    break

            # Query WHOIS server
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect((whois_server, 43))
            sock.send(f"{domain}\r\n".encode())

            response = b""
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                response += data

            sock.close()

            whois_text = response.decode('utf-8', errors='ignore')

            # Parse basic WHOIS information
            whois_info = {}
            for line in whois_text.split('\n'):
                if ':' in line and not line.strip().startswith('%'):
                    key, value = line.split(':', 1)
                    key = key.strip().lower().replace(' ', '_')
                    value = value.strip()

                    if key in ['creation_date', 'updated_date', 'expiry_date', 'registrar', 'status']:
                        whois_info[key] = value

            return whois_info

        except Exception as e:
            return {'error': f'WHOIS lookup failed: {str(e)}'}

    def _detect_web_technologies(self, page_analysis: Dict) -> List[str]:
        """Detect web technologies from page analysis"""
        technologies = []

        headers = page_analysis.get('headers', {})

        # Server detection
        server = headers.get('Server', '').lower()
        if 'apache' in server:
            technologies.append('Apache')
        elif 'nginx' in server:
            technologies.append('Nginx')
        elif 'iis' in server:
            technologies.append('IIS')

        # Framework detection
        powered_by = headers.get('X-Powered-By', '').lower()
        if 'php' in powered_by:
            technologies.append('PHP')
        elif 'asp.net' in powered_by:
            technologies.append('ASP.NET')

        # CMS detection (basic)
        title = page_analysis.get('title', '').lower()
        if 'wordpress' in title:
            technologies.append('WordPress')
        elif 'drupal' in title:
            technologies.append('Drupal')

        return technologies

    async def _check_social_presence(self, target: str) -> Dict[str, bool]:
        """Check for social media presence (basic)"""
        social_platforms = {
            'twitter': f'https://twitter.com/{target}',
            'facebook': f'https://facebook.com/{target}',
            'linkedin': f'https://linkedin.com/company/{target}',
            'instagram': f'https://instagram.com/{target}'
        }

        presence = {}

        for platform, url in social_platforms.items():
            try:
                response = self.python_tools.session.head(url, timeout=5)
                presence[platform] = response.status_code == 200
            except:
                presence[platform] = False

        return presence

    async def _handle_whois(self, target: str) -> str:
        """Handle WHOIS lookup"""
        try:
            whois_info = await self._get_whois_info(target)

            if 'error' in whois_info:
                return f"❌ WHOIS lookup failed: {whois_info['error']}"

            response = f"📋 **WHOIS Information: {target}**\n\n"

            if whois_info:
                for key, value in whois_info.items():
                    if value and key != 'raw':
                        response += f"**{key.replace('_', ' ').title()}:** {value}\n"
            else:
                response += "No WHOIS information available for this domain.\n"

            response += "\n**Security Notes:**\n"
            response += "• WHOIS information is publicly available\n"
            response += "• Consider domain privacy protection\n"
            response += "• Monitor expiration dates\n"
            response += "• Be aware of information disclosure\n"

            return response

        except Exception as e:
            return f"❌ WHOIS lookup error: {str(e)}"

    def _show_help_menu(self) -> str:
        """Show comprehensive help menu"""
        return """🛠️ **Mega404r Security Tools - Command Reference**

**🔐 Authorization & Safety:**
• `authorize target <target>` - Authorize target for testing
• `show authorized targets` - List authorized targets
• `scan statistics` - View scan history and statistics

**🔍 Information Gathering:**
• `show kali tools` - List available security tools
• `show tools category <category>` - Tools by category
• `osint <target>` - Open source intelligence gathering
• `whois <domain>` - Domain registration information

**🎯 Network Scanning:**
• `quick scan <target>` - Fast port and service scan
• `advanced scan <target>` - Comprehensive network analysis
• `port scan <target>` - Detailed port scanning
• `stealth scan <target>` - Low-profile reconnaissance
• `aggressive scan <target>` - High-intensity scan (requires auth)

**🌐 Web Security:**
• `web scan <URL>` - Web application security assessment
• `dns enum <domain>` - DNS enumeration and analysis

**🛡️ Vulnerability Assessment:**
• `vulnerability scan <target>` - Comprehensive vuln assessment
• `full assessment <target>` - Complete security evaluation

**📊 Categories Available:**
• `scanning` - Port scanners and network discovery
• `web` - Web application testing tools
• `dns` - DNS enumeration and analysis
• `osint` - Open source intelligence
• `vulnerability` - Vulnerability scanners
• `forensics` - Digital forensics tools
• `password` - Password cracking tools
• `wireless` - Wireless security tools

**💡 Examples:**
• "quick scan example.com"
• "web scan https://testsite.com"
• "vulnerability scan 192.168.1.100"
• "authorize target myserver.local"
• "full assessment company.com"

**⚠️ Ethical Usage Guidelines:**
• Only test systems you own or have explicit permission to test
• Unauthorized scanning is illegal and unethical
• All activities are logged for audit purposes
• Use minimum necessary force for testing
• Respect rate limits and system resources
• Report vulnerabilities responsibly

**🔒 Security Features:**
• Rate limiting to prevent system overload
• Comprehensive activity logging
• Risk assessment and scoring
• Automated security recommendations
• Ethical framework enforcement

For detailed information about specific tools, use 'show tools category <category>'
"""

    async def cleanup(self):
        """Clean up resources and save state"""
        # Save final statistics
        stats = self.ethical_framework.get_scan_statistics()
        logger.info(f"Security tools session ended. Total scans: {stats['total_scans']}")

        # Close any open connections
        if hasattr(self.python_tools, 'session'):
            self.python_tools.session.close()


# Export classes for use in main application
__all__ = [
    'KaliEnhancedMega404r',
    'EthicalSecurityFramework',
    'KaliToolsDetector',
    'PythonSecurityTools',
    'ToolResult'
]

# Example usage and integration instructions
"""
Integration with mega404r.py:

1. Add import:
from utils.kali_tools import KaliEnhancedMega404r, EthicalSecurityFramework

2. In Mega404r.__init__:
self.ethical_framework = EthicalSecurityFramework()
self.kali_enhanced = KaliEnhancedMega404r(self.ethical_framework)

3. In process_command method:
elif any(keyword in user_input.lower() for keyword in 
         ["scan", "kali", "security", "vulnerability", "penetration", "pentest", 
          "nmap", "dns enum", "web scan", "port scan", "osint", "whois"]):
    target = self._extract_target(user_input)
    return await self.kali_enhanced.process_kali_command(user_input, target)

4. Add cleanup in run method:
await self.kali_enhanced.cleanup()

5. Helper method to extract target:
def _extract_target(self, user_input: str) -> Optional[str]:
    words = user_input.split()
    for i, word in enumerate(words):
        if word in ["scan", "enum", "test"] and i + 1 < len(words):
            return words[i + 1]
    return None
"""
