#!/usr/bin/env python3
"""
MEGA AI - System Monitor
System monitoring and performance utilities
"""

import time
import platform
import threading
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging

# Optional system monitoring
try:
    import psutil

    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


@dataclass
class SystemMetrics:
    """System performance metrics"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    disk_usage_percent: float
    disk_free_gb: float
    network_sent_mb: float = 0.0
    network_recv_mb: float = 0.0
    temperature_c: float = 0.0
    load_average: List[float] = field(default_factory=list)


@dataclass
class ProcessInfo:
    """Process information"""
    pid: int
    name: str
    cpu_percent: float
    memory_percent: float
    memory_mb: float
    status: str
    create_time: datetime


class SystemMonitor:
    """Advanced system monitoring with performance tracking"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.logger = logging.getLogger("mega.system_monitor")

        # Monitoring settings
        self.update_interval = self.config.get('update_interval', 5.0)
        self.history_size = self.config.get('history_size', 100)

        # Metrics storage
        self.metrics_history: List[SystemMetrics] = []
        self.process_cache: Dict[int, ProcessInfo] = {}

        # Monitoring state
        self.monitoring_active = False
        self.monitor_thread: Optional[threading.Thread] = None

        # Performance thresholds
        self.cpu_warning_threshold = self.config.get('cpu_warning', 80.0)
        self.cpu_critical_threshold = self.config.get('cpu_critical', 95.0)
        self.memory_warning_threshold = self.config.get('memory_warning', 80.0)
        self.memory_critical_threshold = self.config.get('memory_critical', 90.0)

        # Callbacks
        self.warning_callback: Optional[callable] = None
        self.critical_callback: Optional[callable] = None

        self.logger.info("System Monitor initialized")

    def start_monitoring(self) -> bool:
        """Start continuous system monitoring"""
        try:
            if self.monitoring_active:
                self.logger.warning("Monitoring already active")
                return True

            if not PSUTIL_AVAILABLE:
                self.logger.warning("psutil not available - using mock monitoring")

            self.monitoring_active = True
            self.monitor_thread = threading.Thread(
                target=self._monitoring_worker,
                daemon=True
            )
            self.monitor_thread.start()

            self.logger.info("System monitoring started")
            return True

        except Exception as e:
            self.logger.error(f"Failed to start monitoring: {e}")
            return False

    def stop_monitoring(self) -> bool:
        """Stop system monitoring"""
        try:
            self.monitoring_active = False

            if self.monitor_thread and self.monitor_thread.is_alive():
                self.monitor_thread.join(timeout=2.0)

            self.logger.info("System monitoring stopped")
            return True

        except Exception as e:
            self.logger.error(f"Error stopping monitoring: {e}")
            return False

    def _monitoring_worker(self):
        """Worker thread for continuous monitoring"""
        while self.monitoring_active:
            try:
                # Collect metrics
                metrics = self.get_current_metrics()

                # Store in history
                self.metrics_history.append(metrics)

                # Limit history size
                if len(self.metrics_history) > self.history_size:
                    self.metrics_history = self.metrics_history[-self.history_size:]

                # Check thresholds
                self._check_thresholds(metrics)

                # Wait for next update
                time.sleep(self.update_interval)

            except Exception as e:
                self.logger.error(f"Monitoring worker error: {e}")
                time.sleep(self.update_interval)

    def get_current_metrics(self) -> SystemMetrics:
        """Get current system metrics"""
        try:
            timestamp = datetime.now()

            if PSUTIL_AVAILABLE:
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=0.1)

                # Memory usage
                memory = psutil.virtual_memory()
                memory_percent = memory.percent
                memory_used_gb = memory.used / (1024 ** 3)
                memory_total_gb = memory.total / (1024 ** 3)

                # Disk usage
                disk = psutil.disk_usage('/')
                disk_usage_percent = (disk.used / disk.total) * 100
                disk_free_gb = disk.free / (1024 ** 3)

                # Network stats
                network = psutil.net_io_counters()
                network_sent_mb = network.bytes_sent / (1024 ** 2)
                network_recv_mb = network.bytes_recv / (1024 ** 2)

                # Temperature (if available)
                temperature_c = 0.0
                try:
                    temps = psutil.sensors_temperatures()
                    if temps:
                        # Get first available temperature sensor
                        for name, entries in temps.items():
                            if entries:
                                temperature_c = entries[0].current
                                break
                except:
                    pass

                # Load average (Unix systems)
                load_average = []
                try:
                    if hasattr(psutil, 'getloadavg'):
                        load_average = list(psutil.getloadavg())
                except:
                    pass

            else:
                # Mock values when psutil not available
                import random
                cpu_percent = random.uniform(10, 60)
                memory_percent = random.uniform(30, 70)
                memory_used_gb = random.uniform(2, 6)
                memory_total_gb = 8.0
                disk_usage_percent = random.uniform(40, 80)
                disk_free_gb = random.uniform(50, 200)
                network_sent_mb = random.uniform(100, 1000)
                network_recv_mb = random.uniform(500, 2000)
                temperature_c = random.uniform(35, 65)
                load_average = [random.uniform(0.5, 2.0) for _ in range(3)]

            return SystemMetrics(
                timestamp=timestamp,
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                memory_used_gb=memory_used_gb,
                memory_total_gb=memory_total_gb,
                disk_usage_percent=disk_usage_percent,
                disk_free_gb=disk_free_gb,
                network_sent_mb=network_sent_mb,
                network_recv_mb=network_recv_mb,
                temperature_c=temperature_c,
                load_average=load_average
            )

        except Exception as e:
            self.logger.error(f"Failed to get system metrics: {e}")
            # Return default metrics on error
            return SystemMetrics(
                timestamp=datetime.now(),
                cpu_percent=0.0,
                memory_percent=0.0,
                memory_used_gb=0.0,
                memory_total_gb=0.0,
                disk_usage_percent=0.0,
                disk_free_gb=0.0
            )

    def get_process_list(self, limit: int = 10) -> List[ProcessInfo]:
        """Get list of top processes by CPU usage"""
        try:
            if not PSUTIL_AVAILABLE:
                return []

            processes = []

            for proc in psutil.process_iter(
                    ['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info', 'status', 'create_time']):
                try:
                    proc_info = ProcessInfo(
                        pid=proc.info['pid'],
                        name=proc.info['name'] or 'Unknown',
                        cpu_percent=proc.info['cpu_percent'] or 0.0,
                        memory_percent=proc.info['memory_percent'] or 0.0,
                        memory_mb=(proc.info['memory_info'].rss / (1024 ** 2)) if proc.info['memory_info'] else 0.0,
                        status=proc.info['status'] or 'unknown',
                        create_time=datetime.fromtimestamp(proc.info['create_time']) if proc.info[
                            'create_time'] else datetime.now()
                    )
                    processes.append(proc_info)

                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            # Sort by CPU usage and return top processes
            processes.sort(key=lambda p: p.cpu_percent, reverse=True)
            return processes[:limit]

        except Exception as e:
            self.logger.error(f"Failed to get process list: {e}")
            return []

    def get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system information"""
        try:
            info = {
                'platform': platform.system(),
                'platform_release': platform.release(),
                'platform_version': platform.version(),
                'architecture': platform.machine(),
                'processor': platform.processor(),
                'python_version': platform.python_version(),
                'hostname': platform.node()
            }

            if PSUTIL_AVAILABLE:
                # CPU info
                info.update({
                    'cpu_count_logical': psutil.cpu_count(logical=True),
                    'cpu_count_physical': psutil.cpu_count(logical=False),
                    'cpu_freq_current': psutil.cpu_freq().current if psutil.cpu_freq() else 0,
                    'cpu_freq_max': psutil.cpu_freq().max if psutil.cpu_freq() else 0
                })

                # Memory info
                memory = psutil.virtual_memory()
                swap = psutil.swap_memory()
                info.update({
                    'memory_total_gb': memory.total / (1024 ** 3),
                    'memory_available_gb': memory.available / (1024 ** 3),
                    'swap_total_gb': swap.total / (1024 ** 3),
                    'swap_used_gb': swap.used / (1024 ** 3)
                })

                # Disk info
                disk_usage = psutil.disk_usage('/')
                info.update({
                    'disk_total_gb': disk_usage.total / (1024 ** 3),
                    'disk_used_gb': disk_usage.used / (1024 ** 3),
                    'disk_free_gb': disk_usage.free / (1024 ** 3)
                })

                # Boot time
                info['boot_time'] = datetime.fromtimestamp(psutil.boot_time())
                info['uptime_hours'] = (datetime.now() - info['boot_time']).total_seconds() / 3600

            return info

        except Exception as e:
            self.logger.error(f"Failed to get system info: {e}")
            return {'error': str(e)}

    def get_metrics_summary(self, duration_minutes: int = 60) -> Dict[str, Any]:
        """Get summary of metrics over specified duration"""
        try:
            if not self.metrics_history:
                return {'error': 'No metrics data available'}

            cutoff_time = datetime.now() - timedelta(minutes=duration_minutes)
            recent_metrics = [
                m for m in self.metrics_history
                if m.timestamp > cutoff_time
            ]

            if not recent_metrics:
                return {'error': 'No recent metrics data'}

            # Calculate statistics
            cpu_values = [m.cpu_percent for m in recent_metrics]
            memory_values = [m.memory_percent for m in recent_metrics]

            return {
                'duration_minutes': duration_minutes,
                'sample_count': len(recent_metrics),
                'cpu_stats': {
                    'average': sum(cpu_values) / len(cpu_values),
                    'max': max(cpu_values),
                    'min': min(cpu_values),
                    'current': cpu_values[-1] if cpu_values else 0
                },
                'memory_stats': {
                    'average': sum(memory_values) / len(memory_values),
                    'max': max(memory_values),
                    'min': min(memory_values),
                    'current': memory_values[-1] if memory_values else 0
                },
                'timestamp': datetime.now()
            }

        except Exception as e:
            self.logger.error(f"Failed to get metrics summary: {e}")
            return {'error': str(e)}

    def _check_thresholds(self, metrics: SystemMetrics):
        """Check metrics against warning/critical thresholds"""
        try:
            warnings = []
            critical_alerts = []

            # Check CPU thresholds
            if metrics.cpu_percent >= self.cpu_critical_threshold:
                critical_alerts.append(f"Critical CPU usage: {metrics.cpu_percent:.1f}%")
            elif metrics.cpu_percent >= self.cpu_warning_threshold:
                warnings.append(f"High CPU usage: {metrics.cpu_percent:.1f}%")

            # Check memory thresholds
            if metrics.memory_percent >= self.memory_critical_threshold:
                critical_alerts.append(f"Critical memory usage: {metrics.memory_percent:.1f}%")
            elif metrics.memory_percent >= self.memory_warning_threshold:
                warnings.append(f"High memory usage: {metrics.memory_percent:.1f}%")

            # Check disk space (critical if < 5% free)
            if metrics.disk_usage_percent >= 95:
                critical_alerts.append(f"Critical disk usage: {metrics.disk_usage_percent:.1f}%")
            elif metrics.disk_usage_percent >= 85:
                warnings.append(f"High disk usage: {metrics.disk_usage_percent:.1f}%")

            # Check temperature
            if metrics.temperature_c >= 85:
                critical_alerts.append(f"Critical temperature: {metrics.temperature_c:.1f}°C")
            elif metrics.temperature_c >= 75:
                warnings.append(f"High temperature: {metrics.temperature_c:.1f}°C")

            # Trigger callbacks
            if critical_alerts and self.critical_callback:
                self.critical_callback(critical_alerts)
            elif warnings and self.warning_callback:
                self.warning_callback(warnings)

        except Exception as e:
            self.logger.error(f"Threshold checking failed: {e}")

    def set_warning_callback(self, callback: callable):
        """Set callback for warning threshold violations"""
        self.warning_callback = callback

    def set_critical_callback(self, callback: callable):
        """Set callback for critical threshold violations"""
        self.critical_callback = callback

    def get_status(self) -> Dict[str, Any]:
        """Get system monitor status"""
        return {
            'monitoring_active': self.monitoring_active,
            'psutil_available': PSUTIL_AVAILABLE,
            'update_interval': self.update_interval,
            'history_size': len(self.metrics_history),
            'thresholds': {
                'cpu_warning': self.cpu_warning_threshold,
                'cpu_critical': self.cpu_critical_threshold,
                'memory_warning': self.memory_warning_threshold,
                'memory_critical': self.memory_critical_threshold
            }
        }
