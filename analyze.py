#!/usr/bin/env python3
"""Analyze VDL2 capture for weather and EGLC data."""
import json
import sys
import re
from collections import defaultdict
from pathlib import Path
import argparse


def analyze_file(filepath):
    """Analyze a VDL2 JSON capture file."""
    stats = defaultdict(int)
    eglc_msgs = []
    weather_msgs = []
    stations = defaultdict(lambda: {"count": 0, "coverage": None, "signals": []})

    with open(filepath) as f:
        for line in f:
            try:
                msg = json.loads(line)
                stats["total"] += 1

                vdl2 = msg.get("vdl2", {})
                avlc = vdl2.get("avlc", {})
                src = avlc.get("src", {})
                acars = avlc.get("acars", {})
                xid = avlc.get("xid", {})

                if src.get("type") == "Aircraft":
                    stats["aircraft"] += 1
                elif src.get("type") == "Ground station":
                    stats["ground"] += 1
                    addr = src.get("addr")
                    stations[addr]["count"] += 1
                    stations[addr]["signals"].append(vdl2.get("sig_level", 0))

                    # Check XID for airport coverage
                    for p in xid.get("vdl_params", []):
                        if p.get("name") == "airport_coverage":
                            cov = p.get("value")
                            stations[addr]["coverage"] = cov
                            if cov == "EGLC":
                                eglc_msgs.append({"type": "XID", "addr": addr})

                    # Check ACARS for weather
                    if acars:
                        msg_text = acars.get("msg_text", "")
                        label = acars.get("label", "")

                        if "EGLC" in msg_text.upper():
                            eglc_msgs.append({
                                "type": "ACARS",
                                "label": label,
                                "text": msg_text[:200]
                            })

                        upper = msg_text.upper()
                        if any(kw in upper for kw in ["METAR", "ATIS", "TAF", "QNH", "NOSIG"]):
                            weather_msgs.append({
                                "addr": addr,
                                "label": label,
                                "text": msg_text
                            })

                            # Try to parse temperature
                            match = re.search(r"(M?\d{2})/(M?\d{2})", msg_text)
                            if match:
                                stats["temp_readings"] += 1

            except json.JSONDecodeError:
                continue

    return stats, stations, eglc_msgs, weather_msgs


def main():
    parser = argparse.ArgumentParser(description="Analyze VDL2 capture files")
    parser.add_argument("file", nargs="?", help="JSON file to analyze")
    parser.add_argument("--data-dir", default=str(Path.home() / "vdl2-data"),
                        help="Data directory (default: ~/vdl2-data)")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)

    if args.file:
        filepath = Path(args.file)
    else:
        # Find latest file
        files = sorted(data_dir.glob("vdl2_*.json"))
        if not files:
            print(f"No data files found in {data_dir}")
            return
        filepath = files[-1]

    print(f"Analyzing: {filepath}")
    print("=" * 60)

    stats, stations, eglc_msgs, weather_msgs = analyze_file(filepath)

    print(f"Total messages: {stats['total']}")
    print(f"Aircraft -> Ground: {stats['aircraft']}")
    print(f"Ground -> Aircraft: {stats['ground']}")
    if stats['total']:
        print(f"Ground station %: {100*stats['ground']/stats['total']:.1f}%")
    print(f"Temperature readings: {stats['temp_readings']}")

    print(f"\n=== GROUND STATIONS ({len(stations)}) ===")
    for addr, data in sorted(stations.items(), key=lambda x: -x[1]["count"])[:10]:
        cov = data["coverage"] or "?"
        avg_sig = sum(data["signals"]) / len(data["signals"]) if data["signals"] else 0
        print(f"  {addr} ({cov}): {data['count']} msgs, avg signal: {avg_sig:.1f} dB")

    print(f"\n=== EGLC MESSAGES ({len(eglc_msgs)}) ===")
    for m in eglc_msgs[:5]:
        if m["type"] == "XID":
            print(f"  [XID] {m['addr']}")
        else:
            print(f"  [ACARS {m['label']}] {m.get('text', '')[:100]}")

    print(f"\n=== WEATHER MESSAGES ({len(weather_msgs)}) ===")
    for w in weather_msgs[:5]:
        print(f"  [{w['label']}] {w['addr']}: {w['text'][:150]}")


if __name__ == "__main__":
    main()
