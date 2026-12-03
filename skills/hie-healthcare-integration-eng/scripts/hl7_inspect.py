#!/usr/bin/env python3
"""Deterministic HL7 v2 (ER7) message inspector and basic structural checker.

Usage:
    python3 hl7_inspect.py <file.hl7 | -> [--json]

Handles MSH-1/MSH-2 numbering correctly (MSH-1 is field sep, MSH-2 is encoding chars)
so agents never off-by-one pipe-delimited HL7 fields. Zero external dependencies.
"""
import json
import sys
from collections import Counter

REQUIRED_SEGMENTS = {
    "ADT": ("MSH", "PID"),
    "ORU": ("MSH", "PID", "OBR", "OBX"),
    "ORM": ("MSH", "PID", "ORC"),
    "OML": ("MSH", "PID", "ORC"),
    "MDM": ("MSH", "PID", "TXA"),
    "SIU": ("MSH", "SCH"),
}


def unescape_hl7(val: str, enc: str) -> str:
    fs, cs, rs, ec, sc = enc[0], enc[1], enc[2], enc[3], enc[4]
    if ec not in val:
        return val
    repl = {f"{ec}F{ec}": fs, f"{ec}S{ec}": cs, f"{ec}R{ec}": rs,
            f"{ec}E{ec}": ec, f"{ec}T{ec}": sc, f"{ec}.br{ec}": "\n"}
    for k, v in repl.items():
        val = val.replace(k, v)
    return val


def parse_hl7(raw: str) -> dict:
    # Strip MLLP framing (\x0b ... \x1c\x0d) if present.
    text = raw.strip("\x0b\x1c\r\n ")
    lines = [ln for ln in text.replace("\r\n", "\r").replace("\n", "\r").split("\r") if ln.strip()]
    issues = []
    if not lines or not lines[0].startswith("MSH") or len(lines[0]) < 8:
        return {"ok": False, "issues": ["ERROR: Message must start with an MSH segment with encoding chars."], "segments": []}

    fs = lines[0][3]
    enc_chars = lines[0][4:8]  # ^~\&
    if len(enc_chars) < 4:
        return {"ok": False, "issues": ["ERROR: MSH-2 encoding characters incomplete."], "segments": []}
    cs, rs, ec, sc = enc_chars[0], enc_chars[1], enc_chars[2], enc_chars[3]
    enc = fs + enc_chars

    segments = []
    for idx, line in enumerate(lines, 1):
        parts = line.split(fs)
        seg_id = parts[0]
        if len(seg_id) != 3 or not seg_id.isalnum():
            issues.append(f"ERROR: Line {idx} invalid segment ID '{seg_id}'.")
        fields = {}
        if seg_id == "MSH":
            fields["1"] = fs
            fields["2"] = parts[1] if len(parts) > 1 else ""
            for fnum, val in enumerate(parts[2:], 3):
                if val != "":
                    fields[str(fnum)] = val
        else:
            for fnum, val in enumerate(parts[1:], 1):
                if val != "":
                    fields[str(fnum)] = val
        segments.append({"line": idx, "segment": seg_id, "fields": fields})

    msh = segments[0]["fields"]
    msg_type_raw = msh.get("9", "")
    msg_parts = msg_type_raw.split(cs) if msg_type_raw else []
    msg_code = msg_parts[0] if len(msg_parts) >= 1 else ""
    trigger = msg_parts[1] if len(msg_parts) >= 2 else ""

    for req_f, label in (("9", "MSH-9 Message Type"), ("10", "MSH-10 Control ID"), ("12", "MSH-12 Version")):
        if not msh.get(req_f):
            issues.append(f"ERROR: Missing required {label}.")

    counts = Counter(s["segment"] for s in segments)
    z_segs = sorted({s["segment"] for s in segments if s["segment"].startswith("Z")})
    for req_seg in REQUIRED_SEGMENTS.get(msg_code, ("MSH",)):
        if counts[req_seg] == 0:
            issues.append(f"ERROR: Missing expected segment '{req_seg}' for {msg_code} message.")

    # Warn on naive timestamps lacking timezone offset in MSH-7.
    msh7 = msh.get("7", "")
    if msh7 and len(msh7) >= 12 and ("+" not in msh7 and "-" not in msh7):
        issues.append(f"WARN: MSH-7 timestamp '{msh7}' has no timezone offset; confirm facility timezone.")

    # Check OBX-5/OBX-2 comparator pitfall.
    for s in segments:
        if s["segment"] == "OBX":
            vtype = s["fields"].get("2", "")
            val = s["fields"].get("5", "")
            if vtype == "NM" and val and val[0] in "<>":
                issues.append(f"WARN: Line {s['line']} OBX-2=NM has comparator value '{val}'; map to Quantity.comparator.")

    return {
        "ok": not any(i.startswith("ERROR:") for i in issues),
        "encoding": {"field": fs, "component": cs, "repetition": rs, "escape": ec, "subcomponent": sc},
        "summary": {
            "message_type": f"{msg_code}^{trigger}" if trigger else msg_code,
            "control_id": msh.get("10", ""),
            "version": msh.get("12", ""),
            "timestamp": msh7,
            "segment_counts": dict(counts),
            "z_segments": z_segs,
        },
        "issues": issues,
        "segments": segments,
    }


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    as_json = "--json" in args
    path = next((a for a in args if not a.startswith("--")), "-")
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8", errors="replace").read()
    res = parse_hl7(raw)
    if as_json:
        print(json.dumps(res, indent=2))
    else:
        s = res.get("summary", {})
        print(f"HL7 {s.get('version','?')} | {s.get('message_type','?')} | MSH-10={s.get('control_id','?')} | MSH-7={s.get('timestamp','?')}")
        print(f"Segments: {s.get('segment_counts', {})}")
        if s.get("z_segments"):
            print(f"Z-segments: {s['z_segments']}")
        for iss in res["issues"]:
            print(f"  {iss}")
        print("Status:", "OK" if res["ok"] else "FAILED")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
