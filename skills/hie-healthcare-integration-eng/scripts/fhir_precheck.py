#!/usr/bin/env python3
"""Fast offline FHIR R4/R5 structural pre-checker (zero external dependencies).

Usage:
    python3 fhir_precheck.py <file.json | -> [--json]

shortcut: offline structural precheck only; does not validate IG profiles, FHIRPath invariants,
or ValueSet bindings. Always run HL7 validator_cli.jar or server $validate before release.
"""
import json
import re
import sys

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
}

DATE_RE = re.compile(
    r"^\d{4}(-\d{2}(-\d{2}(T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2}))?)?)?$"
)
DATE_KEYS = {"birthDate", "effectiveDateTime", "issued", "authoredOn", "recordedDate", "timestamp", "start", "end", "date"}
VALID_BUNDLE_TYPES = {
    "document", "message", "transaction", "transaction-response",
    "batch", "batch-response", "history", "searchset", "collection",
}


def check_resource(res: dict, path: str, issues: list, refs: list) -> None:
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

    if rtype == "Bundle":
        btype = res.get("type")
        if btype and btype not in VALID_BUNDLE_TYPES:
            issues.append({"severity": "error", "path": f"{path}.type", "msg": f"Invalid Bundle.type '{btype}'."})
        entries = res.get("entry") or []
        known_urls = set()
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
                check_resource(er, f"{ep}.resource", issues, refs)
        # Validate internal Bundle references.
        for rpath, target in refs:
            if target.startswith("urn:uuid:") and target not in known_urls:
                issues.append({"severity": "error", "path": rpath, "msg": f"Dangling urn:uuid reference '{target}' not found in Bundle.entry.fullUrl."})
        return

    walk_fields(res, path, issues, refs)


def walk_fields(obj, path: str, issues: list, refs: list) -> None:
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
            if k in DATE_KEYS and isinstance(v, str) and not DATE_RE.match(v):
                issues.append({"severity": "error", "path": kp, "msg": f"Invalid FHIR date/dateTime format '{v}'."})
            elif k == "resourceType":
                continue
            else:
                walk_fields(v, kp, issues, refs)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            walk_fields(item, f"{path}[{i}]", issues, refs)


def precheck_fhir(data) -> dict:
    issues, refs = [], []
    check_resource(data, "$", issues, refs)
    errors = sum(1 for i in issues if i["severity"] == "error")
    warnings = sum(1 for i in issues if i["severity"] == "warning")
    return {
        "ok": errors == 0,
        "scope": "offline-structural-precheck-only (run HL7 validator_cli.jar or $validate for full IG/ValueSet compliance)",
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
    path = next((a for a in args if not a.startswith("--")), "-")
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        out = {"ok": False, "errors": 1, "warnings": 0, "issues": [{"severity": "error", "path": "$", "msg": f"Invalid JSON: {e}"}]}
        print(json.dumps(out, indent=2) if as_json else f"ERROR: Invalid JSON: {e}")
        return 1
    res = precheck_fhir(data)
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
