"""Validated NGINX reverse-proxy config generator."""
import ipaddress
import re
from dataclasses import dataclass

HOST = re.compile(r"^(?=.{1,253}$)[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?$")

@dataclass(frozen=True)
class Upstream:
    host: str
    port: int = 8000

def _host(value):
    if not isinstance(value, str) or any(c in value for c in "\r\n\t /;{}"):
        raise ValueError("Invalid upstream host.")
    try: return str(ipaddress.ip_address(value))
    except ValueError:
        if not HOST.fullmatch(value) or ".." in value: raise ValueError("Invalid upstream host.")
        return value.lower()

def generate_config(server_name, upstreams, listen_port=80, body_limit="10m"):
    if not isinstance(server_name, str) or not HOST.fullmatch(server_name) or ".." in server_name:
        raise ValueError("Invalid server name.")
    if not 1 <= listen_port <= 65535 or not upstreams: raise ValueError("Invalid listen port or empty upstreams.")
    if not re.fullmatch(r"\d+(?:k|m|g)?", body_limit, re.I): raise ValueError("Invalid body size.")
    lines = ["upstream app_backend {"]
    for item in upstreams:
        host = _host(item.host)
        if not 1 <= item.port <= 65535: raise ValueError("Invalid upstream port.")
        if ":" in host: host = f"[{host}]"
        lines.append(f"    server {host}:{item.port};")
    lines += ["}", "", "server {", f"    listen {listen_port};", f"    server_name {server_name};",
              f"    client_max_body_size {body_limit};", "    location / {",
              "        proxy_pass http://app_backend;", "        proxy_set_header Host $host;",
              "        proxy_set_header X-Real-IP $remote_addr;",
              "        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;",
              "        proxy_set_header X-Forwarded-Proto $scheme;", "    }", "}", ""]
    return "\n".join(lines)
