"""Strictly validated NGINX reverse-proxy configuration generator."""
import ipaddress
import re
from dataclasses import dataclass

_LABEL = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")
_BODY_SIZE = re.compile(r"^[1-9][0-9]*(?:k|m|g)?$", re.IGNORECASE)


@dataclass(frozen=True)
class Upstream:
    host: str
    port: int = 8000


def _host(value, *, allow_ip=True):
    if not isinstance(value, str) or not value or len(value) > 253 or any(ord(c) < 33 for c in value):
        raise ValueError("Invalid host.")
    try:
        address = ipaddress.ip_address(value)
    except ValueError:
        address = None
    if address is not None:
        if not allow_ip:
            raise ValueError("Server name must be a DNS hostname.")
        if address.is_unspecified or address.is_multicast:
            raise ValueError("Unspecified and multicast upstreams are not allowed.")
        return str(address)
    if value.endswith(".."):
        raise ValueError("Host cannot contain repeated trailing dots.")
    labels = value.rstrip(".").split(".")
    if not labels or any(not _LABEL.fullmatch(label) for label in labels):
        raise ValueError("Host must be a valid IP address or DNS name.")
    if len(labels) == 1 and labels[0].lower() in {"localhost", "local"}:
        raise ValueError("Local-only DNS names are not accepted.")
    return ".".join(labels).lower()


def generate_config(server_name, upstreams, listen_port=80, body_limit="10m"):
    host_name = _host(server_name, allow_ip=False)
    if not isinstance(listen_port, int) or isinstance(listen_port, bool) or not 1 <= listen_port <= 65535:
        raise ValueError("listen_port must be an integer between 1 and 65535.")
    if not isinstance(upstreams, (list, tuple)) or not 1 <= len(upstreams) <= 64:
        raise ValueError("Provide between 1 and 64 upstreams.")
    if not isinstance(body_limit, str) or not _BODY_SIZE.fullmatch(body_limit):
        raise ValueError("body_limit must be a positive size such as 10m.")

    lines = ["upstream app_backend {"]
    for item in upstreams:
        if not isinstance(item, Upstream):
            raise ValueError("Every upstream must be an Upstream value.")
        host = _host(item.host)
        if not isinstance(item.port, int) or isinstance(item.port, bool) or not 1 <= item.port <= 65535:
            raise ValueError("Upstream port must be an integer between 1 and 65535.")
        if ":" in host:
            host = f"[{host}]"
        lines.append(f"    server {host}:{item.port};")
    lines += [
        "}", "", "server {", f"    listen {listen_port};",
        f"    server_name {host_name};", f"    client_max_body_size {body_limit};",
        "    location / {", "        proxy_pass http://app_backend;",
        "        proxy_set_header Host $host;", "        proxy_set_header X-Real-IP $remote_addr;",
        "        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;",
        "        proxy_set_header X-Forwarded-Proto $scheme;", "    }", "}", "",
    ]
    return "\n".join(lines)
