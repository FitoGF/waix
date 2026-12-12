#!/usr/bin/env python3
"""Módulo de capacidades nativas del dispositivo (Termux:API)."""
import subprocess, json, os

def run(cmd, timeout=10):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout.strip()
    except Exception:
        return ""

def torch(on: bool):
    run(["termux-torch", "on" if on else "off"])
    return {"torch": on}

def vibrate(pattern: str = "100"):
    pattern = str(max(50, min(int(pattern) if str(pattern).isdigit() else 100, 2000)))
    run(["termux-vibrate", "-f", "-d", pattern])
    return {"vibrate": pattern}

def volume(stream: str, level: int):
    # streams: alarm, music, notification, ring, system, voice_call
    run(["termux-volume", stream, str(level)])
    return {"stream": stream, "level": level}

def wifi_info():
    out = run(["termux-wifi-connectioninfo"])
    if out and out.strip().startswith("{"):
        try:
            return json.loads(out)
        except Exception:
            pass
    try:
        import cuerpo
        r = cuerpo.red_estado()
        return {"supplicant_state": "COMPLETED" if r.get("wifi") else "DISCONNECTED",
                "fuente": "ifaces", "wifi": r.get("wifi"), "movil": r.get("movil"), "vpn": r.get("vpn")}
    except Exception:
        return {}

def location():
    out = run(["termux-location", "-p", "network", "-r", "once"], timeout=25)
    try:
        return json.loads(out) if out else {}
    except Exception:
        return {}

def battery():
    out = run(["termux-battery-status"])
    try:
        return json.loads(out) if out else {}
    except Exception:
        return {}

if __name__ == "__main__":
    import sys
    action = sys.argv[1] if len(sys.argv) > 1 else "info"
    if action == "torch":
        print(json.dumps(torch(sys.argv[2] == "on")))
    elif action == "vibrate":
        print(json.dumps(vibrate(sys.argv[2] if len(sys.argv) > 2 else "100")))
    elif action == "volume":
        print(json.dumps(volume(sys.argv[2], int(sys.argv[3]))))
    elif action == "wifi":
        print(json.dumps(wifi_info()))
    elif action == "location":
        print(json.dumps(location()))
    elif action == "battery":
        print(json.dumps(battery()))
    else:
        print(json.dumps({
            "battery": battery(),
            "wifi": wifi_info(),
            "torch": "available",
            "vibrate": "available",
            "volume": "available",
            "location": "available"
        }))
