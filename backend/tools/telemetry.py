"""
FRIDAY Network & Hardware Telemetry Engine
Network diagnostics (port inspection, ping, bandwidth), active connections, and hardware sensors.
"""

import logging
import os
import socket
import subprocess
import time
from typing import Any, Dict, List, Optional
import psutil

logger = logging.getLogger(__name__)


def check_port_status(port: int, host: str = "127.0.0.1", **kwargs) -> Dict[str, Any]:
    """
    Check if a specific network port is currently open or in use by a local application.
    Identifies the PID and Process Name holding the port.
    """
    try:
        target_port = int(port)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.0)
        result = sock.connect_ex((host, target_port))
        is_open = (result == 0)
        sock.close()

        occupying_proc = None
        # Check if local process is bound to it
        if is_open or host in ("127.0.0.1", "localhost", "0.0.0.0"):
            for conn in psutil.net_connections(kind="inet"):
                if conn.laddr and conn.laddr.port == target_port:
                    if conn.pid:
                        try:
                            proc = psutil.Process(conn.pid)
                            occupying_proc = {
                                "pid": conn.pid,
                                "name": proc.name(),
                                "status": conn.status
                            }
                        except Exception:
                            pass
                    break

        return {
            "success": True,
            "port": target_port,
            "host": host,
            "is_in_use": is_open or (occupying_proc is not None),
            "occupying_process": occupying_proc
        }
    except Exception as e:
        logger.error(f"Error checking port {port}: {e}")
        return {"success": False, "error": str(e)}


def ping_host(host: str, count: int = 3, **kwargs) -> Dict[str, Any]:
    """Ping a remote server or domain to measure network latency and packet loss."""
    try:
        clean_host = str(host).replace("http://", "").replace("https://", "").split("/")[0].strip()
        cmd = ["ping", "-n", str(count), clean_host]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        is_reachable = res.returncode == 0
        return {
            "success": True,
            "host": clean_host,
            "is_reachable": is_reachable,
            "output": res.stdout
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_network_interfaces() -> Dict[str, Any]:
    """List network adapters, local IP addresses, and throughput stats."""
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        io_counters = psutil.net_io_counters()

        adapters = []
        for name, addr_list in addrs.items():
            ipv4 = [a.address for a in addr_list if a.family == socket.AF_INET]
            if ipv4:
                is_up = stats[name].isup if name in stats else False
                adapters.append({
                    "interface": name,
                    "ipv4": ipv4[0],
                    "is_up": is_up
                })

        return {
            "success": True,
            "interfaces": adapters,
            "total_bytes_sent_mb": round(io_counters.bytes_sent / (1024 * 1024), 2),
            "total_bytes_recv_mb": round(io_counters.bytes_recv / (1024 * 1024), 2)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_detailed_hardware_stats() -> Dict[str, Any]:
    """Retrieve detailed CPU cores, RAM breakdown, disk space, and battery/power state."""
    try:
        cpu_pct = psutil.cpu_percent(interval=0.1)
        cpu_count = psutil.cpu_count(logical=True)
        mem = psutil.virtual_memory()
        disks = []
        for part in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(part.mountpoint)
                disks.append({
                    "mount": part.mountpoint,
                    "total_gb": round(usage.total / (1024**3), 1),
                    "free_gb": round(usage.free / (1024**3), 1),
                    "used_percent": usage.percent
                })
            except Exception:
                pass

        battery = psutil.sensors_battery()
        bat_info = None
        if battery:
            bat_info = {
                "percent": battery.percent,
                "power_plugged": battery.power_plugged
            }

        return {
            "success": True,
            "cpu_percent": cpu_pct,
            "cpu_cores": cpu_count,
            "ram_total_gb": round(mem.total / (1024**3), 2),
            "ram_available_gb": round(mem.available / (1024**3), 2),
            "ram_used_percent": mem.percent,
            "disks": disks,
            "battery": bat_info
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def register_telemetry_tools(bridge: Any) -> None:
    """Register Network & Hardware Telemetry tools into MCP bridge."""
    bridge.register_manual_tool(
        name="check_port_status",
        description="Check if a specific TCP network port (e.g. 3000, 8000, 5432) is open or in use and identify the process using it",
        input_schema={
            "type": "object",
            "properties": {
                "port": {"type": "integer", "description": "Port number to check"},
                "host": {"type": "string", "default": "127.0.0.1"}
            },
            "required": ["port"]
        },
        handler=check_port_status,
        server_name="telemetry"
    )
    bridge.register_manual_tool(
        name="ping_host",
        description="Ping an IP address or domain to check connectivity and round-trip latency",
        input_schema={
            "type": "object",
            "properties": {
                "host": {"type": "string", "description": "Domain or IP to ping (e.g. '8.8.8.8', 'google.com')"},
                "count": {"type": "integer", "default": 3}
            },
            "required": ["host"]
        },
        handler=ping_host,
        server_name="telemetry"
    )
    bridge.register_manual_tool(
        name="get_network_interfaces",
        description="Get network adapter IP addresses, status, and network data transfer statistics",
        input_schema={"type": "object", "properties": {}},
        handler=get_network_interfaces,
        server_name="telemetry"
    )
    bridge.register_manual_tool(
        name="get_detailed_hardware_stats",
        description="Get comprehensive CPU, RAM, disk space, and battery telemetry",
        input_schema={"type": "object", "properties": {}},
        handler=get_detailed_hardware_stats,
        server_name="telemetry"
    )
