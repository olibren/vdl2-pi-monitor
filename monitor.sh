#!/bin/bash
# VDL2 Monitor for London airports
# Captures VDL Mode 2 messages to daily JSON files

DATA_DIR="${VDL2_DATA_DIR:-$HOME/vdl2-data}"
GAIN="${VDL2_GAIN:-49.6}"

mkdir -p "$DATA_DIR"

DATE=$(date +%Y%m%d)
OUTPUT="$DATA_DIR/vdl2_$DATE.json"

echo "[$(date)] Starting VDL2 monitor"
echo "  Output: $OUTPUT"
echo "  Gain: $GAIN"

exec dumpvdl2 --rtlsdr 0 --gain "$GAIN" \
    --output decoded:json:file:path="$OUTPUT" \
    136725000 136775000 136875000 136975000
