#!/usr/bin/env python3
"""Fast offline FHIR R4/R5 structural pre-checker with optional --satusehat mode (stdlib only).

Usage:
    python3 fhir_precheck.py <file.json | -> [--satusehat] [--json]

shortcut: offline structural precheck only; does not validate IG profiles, FHIRPath invariants,
or ValueSet bindings. Always run HL7 validator_cli.jar or server $validate before release.
"""
import json
import re
import sys
from datetime import datetime, timezone

# Core FHIR R4/R5 required top-level elements for high-frequency clinical resources.
REQUIRED_FIELDS = {
    "Bundle": ("type",),
    "Observation": ("status", "code"),
    "DiagnosticReport": ("status", "code"),
    "ServiceRequest": ("status", "intent", "subject"),
    "Encounter": ("status", "class"),
    "Condition": ("subject",),
    "MedicationRequest": ("status", "intent", "subject"),
    "DocumentReference": ("status", "content"),
    "AllergyIntolerance": ("patient",),
    "ChargeItem": ("status", "code", "subject"),
    "Invoice": ("status",),
}

DATE_RE = re.compile(
    r"^\d{4}(-\d{2}(-\d{2}(T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2}))?)?)?$"
)
DATETIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")
DATE_KEYS = {
    "birthDate", "effectiveDateTime", "issued", "authoredOn", "recordedDate",
    "timestamp", "start", "end", "date", "occurrenceDateTime", "performedDateTime",
}
VALID_BUNDLE_TYPES = {
    "document", "message", "transaction", "transaction-response",
    "batch", "batch-response", "history", "searchset", "collection",
}
SATUSEHAT_MIN_DATE = datetime(2014, 6, 3, tzinfo=timezone.utc)


def _parse_iso_dt(val: str):
    if not DATETIME_RE.match(val):
        return None
    try:
        return datetime.fromisoformat(val.replace("Z", "+00:00"))
    except ValueError:
        return None


def check_resource(res: dict, path: str, issues: list, refs: list, satusehat: bool = False) -> None:
    if not isinstance(res, dict):
        issues.append({"severity": "error", "path": path, "msg": "Resource must be a JSON object."})
        return
    rtype = res.get("resourceType")
    if not isinstance(rtype, str) or not rtype:
        issues.append({"severity": "error", "path": path, "msg": "Missing or invalid 'resourceType'."})
        return

    for req in REQUIRED_FIELDS.get(rtype, ()):
        if req not in res or res[req] in (None, "", []):
            issues.append({"severity": "error", "path": f"{path}.{req}", "msg": f"{rtype} missing required element '{req}'."})

    if rtype == "Observation" and not any(k.startswith("value") for k in res) and "dataAbsentReason" not in res and "hasMember" not in res and "component" not in res:
        issues.append({"severity": "warning", "path": path, "msg": "Observation has no value[x], component, hasMember, or dataAbsentReason."})

    if satusehat:
        _check_satusehat_resource(res, rtype, path, issues)

    if rtype == "Bundle":
        btype = res.get("type")
        if btype and btype not in VALID_BUNDLE_TYPES:
            issues.append({"severity": "error", "path": f"{path}.type", "msg": f"Invalid Bundle.type '{btype}'."})
        entries = res.get("entry") or []
        known_urls = set()
        bundle_resources = []
        for i, ent in enumerate(entries):
            ep = f"{path}.entry[{i}]"
            fu = ent.get("fullUrl")
            if fu:
                known_urls.add(fu)
            er = ent.get("resource")
            if isinstance(er, dict) and er.get("resourceType") and er.get("id"):
                known_urls.add(f"{er['resourceType']}/{er['id']}")
            if btype in ("transaction", "batch"):
                req = ent.get("request") or {}
                if not req.get("method") or not req.get("url"):
                    issues.append({"severity": "error", "path": f"{ep}.request", "msg": f"{btype} entry requires request.method and request.url."})
            if er is not None:
                bundle_resources.append((f"{ep}.resource", er))
                check_resource(er, f"{ep}.resource", issues, refs, satusehat=satusehat)
        # Validate internal Bundle references.
        for rpath, target in refs:
            if target.startswith("urn:uuid:") and target not in known_urls:
                issues.append({"severity": "error", "path": rpath, "msg": f"Dangling urn:uuid reference '{target}' not found in Bundle.entry.fullUrl."})
        if satusehat:
            _check_satusehat_bundle(bundle_resources, issues)
        return

    walk_fields(res, path, issues, refs, satusehat=satusehat)


def _check_satusehat_resource(res: dict, rtype: str, path: str, issues: list) -> None:
    if rtype == "Patient":
        ids = res.get("identifier") or []
        systems = {i.get("system", "") for i in ids if isinstance(i, dict)}
        if not any("fhir.kemkes.go.id/id/nik" in s for s in systems):
            issues.append({"severity": "warning", "path": f"{path}.identifier", "msg": "SATUSEHAT Patient has no NIK/nik-ibu identifier (required except WNA)."})
    elif rtype == "ChargeItem":
        if res.get("status") != "billable":
            issues.append({"severity": "warning", "path": f"{path}.status", "msg": f"SATUSEHAT ChargeItem.status is '{res.get('status')}', expected 'billable' for BPJS-K claims."})
        if not res.get("context"):
            issues.append({"severity": "error", "path": f"{path}.context", "msg": "SATUSEHAT ChargeItem must reference Encounter in 'context'."})
        codings = (res.get("code") or {}).get("coding") or []
        systems = " ".join(c.get("system", "").lower() for c in codings if isinstance(c, dict))
        if not any(tag in systems for tag in ("kptl", "kfa")):
            issues.append({"severity": "warning", "path": f"{path}.code", "msg": "SATUSEHAT ChargeItem.code should use KPTL (procedures/services) or KFA (drugs/devices)."})


def _check_satusehat_bundle(bundle_resources: list, issues: list) -> None:
    encounters = [(p, r) for p, r in bundle_resources if isinstance(r, dict) and r.get("resourceType") == "Encounter"]
    has_invoice = any(isinstance(r, dict) and r.get("resourceType") == "Invoice" for _, r in bundle_resources)
    if has_invoice and encounters:
        for ep, enc in encounters:
            if enc.get("status") != "finished":
                issues.append({"severity": "error", "path": f"{ep}.status", "msg": "SATUSEHAT Invoice requires Encounter.status = 'finished'."})
            if not enc.get("account"):
                issues.append({"severity": "error", "path": f"{ep}.account", "msg": "SATUSEHAT BPJS claim requires Encounter.account linked (PATCH Encounter with Account)."})
    # Temporal consistency: clinical timestamps must fall within Encounter.period when a single Encounter is present.
    if len(encounters) == 1:
        ep, enc = encounters[0]
        per = enc.get("period") or {}
        p_start, p_end = _parse_iso_dt(per.get("start", "")), _parse_iso_dt(per.get("end", ""))
        if p_start and p_end:
            for rp, r in bundle_resources:
                if not isinstance(r, dict) or r.get("resourceType") not in ("Observation", "Procedure", "ChargeItem", "MedicationAdministration"):
                    continue
                for k in ("effectiveDateTime", "performedDateTime", "occurrenceDateTime"):
                    dt = _parse_iso_dt(r.get(k, "")) if isinstance(r.get(k), str) else None
                    if dt and (dt < p_start or dt > p_end):
                        issues.append({"severity": "error", "path": f"{rp}.{k}", "msg": f"SATUSEHAT temporal violation: '{r[k]}' outside Encounter.period ({per['start']}..{per['end']})."})


def walk_fields(obj, path: str, issues: list, refs: list, satusehat: bool = False) -> None:
    if isinstance(obj, dict):
        # Coding checks
        if "coding" in obj and isinstance(obj["coding"], list):
            for i, c in enumerate(obj["coding"]):
                cp = f"{path}.coding[{i}]"
                if not isinstance(c, dict):
                    issues.append({"severity": "error", "path": cp, "msg": "Coding must be an object."})
                    continue
                sys_uri, code = c.get("system"), c.get("code")
                if not sys_uri:
                    issues.append({"severity": "warning", "path": cp, "msg": "Coding missing 'system' URI."})
                elif "://" not in sys_uri and not sys_uri.startswith("urn:"):
                    issues.append({"severity": "error", "path": f"{cp}.system", "msg": f"Coding.system '{sys_uri}' is not a valid URI."})
                if not code:
                    issues.append({"severity": "warning", "path": cp, "msg": "Coding missing 'code'."})
                elif str(code).upper() in ("UNVERIFIED", "TBD", "TODO", "UNKNOWN_CODE"):
                    issues.append({"severity": "error", "path": f"{cp}.code", "msg": f"Unverified placeholder code '{code}' blocks release."})
        # Reference collection
        if isinstance(obj.get("reference"), str):
            refs.append((f"{path}.reference", obj["reference"]))
        # Date/time checks
        for k, v in obj.items():
            kp = f"{path}.{k}"
            if k in DATE_KEYS and isinstance(v, str):
                if not DATE_RE.match(v):
                    issues.append({"severity": "error", "path": kp, "msg": f"Invalid FHIR date/dateTime format '{v}'."})
                elif satusehat and k != "birthDate":
                    dt = _parse_iso_dt(v)
                    if dt is not None:
                        if dt.utcoffset() != timezone.utc.utcoffset(None):
                            issues.append({"severity": "error", "path": kp, "msg": f"SATUSEHAT requires UTC (+00:00/Z) timestamp, got '{v}' (convert WIB -7h, WITA -8h, WIT -9h)."})
                        if dt < SATUSEHAT_MIN_DATE:
                            issues.append({"severity": "error", "path": kp, "msg": f"SATUSEHAT date '{v}' is earlier than minimum allowed 2014-06-03."})
            elif k == "resourceType":
                continue
            else:
                walk_fields(v, kp, issues, refs, satusehat=satusehat)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            walk_fields(item, f"{path}[{i}]", issues, refs, satusehat=satusehat)


def precheck_fhir(data, satusehat: bool = False) -> dict:
    issues, refs = [], []
    check_resource(data, "$", issues, refs, satusehat=satusehat)
    errors = sum(1 for i in issues if i["severity"] == "error")
    warnings = sum(1 for i in issues if i["severity"] == "warning")
    mode = "satusehat+structural-precheck" if satusehat else "offline-structural-precheck-only"
    return {
        "ok": errors == 0,
        "scope": f"{mode} (run HL7 validator_cli.jar or $validate for full IG/ValueSet compliance)",
        "errors": errors,
        "warnings": warnings,
        "issues": issues,
    }


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    as_json = "--json" in args
    satusehat = "--satusehat" in args
    path = next((a for a in args if not a.startswith("--")), "-")
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        out = {"ok": False, "errors": 1, "warnings": 0, "issues": [{"severity": "error", "path": "$", "msg": f"Invalid JSON: {e}"}]}
        print(json.dumps(out, indent=2) if as_json else f"ERROR: Invalid JSON: {e}")
        return 1
    res = precheck_fhir(data, satusehat=satusehat)
    if as_json:
        print(json.dumps(res, indent=2))
    else:
        print(f"FHIR precheck: {res['errors']} error(s), {res['warnings']} warning(s)")
        for iss in res["issues"]:
            print(f"  [{iss['severity'].upper()}] {iss['path']}: {iss['msg']}")
        print("Note:", res["scope"])
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
