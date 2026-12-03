#!/usr/bin/env python3
"""Self-tests for hl7_inspect.py and fhir_precheck.py."""
from hl7_inspect import parse_hl7
from fhir_precheck import precheck_fhir

SAMPLE_ORU = (
    "\x0bMSH|^~\\&|LIS|LAB01|HMS|HOSP01|20261203143000+0700||ORU^R01|MSG0001|P|2.5.1\r"
    "PID|1||TEST-MRN-001^^^HOSP01^MR||DOE^JANE||19850412|F\r"
    "OBR|1|ORD100|FIL200|1558-6^Fasting Glucose^LN|||20261203140000+0700\r"
    "OBX|1|NM|1558-6^Fasting Glucose^LN||<0.5|mg/dL|70-99|L|||F\r"
    "ZLX|1|CUSTOM_LAB_FLAG\r\x1c\r"
)


def test_hl7_ok_and_warns():
    r = parse_hl7(SAMPLE_ORU)
    assert r["ok"], r
    assert r["summary"]["message_type"] == "ORU^R01"
    assert r["summary"]["control_id"] == "MSG0001"
    assert r["summary"]["z_segments"] == ["ZLX"]
    assert any("comparator" in i for i in r["issues"]), r["issues"]
    # Verify MSH-1/MSH-2 numbering did not shift MSH-9/10/12
    assert r["segments"][0]["fields"]["1"] == "|"
    assert r["segments"][0]["fields"]["2"] == "^~\\&"
    assert r["segments"][0]["fields"]["12"] == "2.5.1"


def test_hl7_missing_required():
    bad = "MSH|^~\\&|LIS|LAB|HMS|HOSP|20261203143000||ORU^R01||P|2.5.1\rPID|1||TEST1\r"
    r = parse_hl7(bad)
    assert not r["ok"]
    assert any("MSH-10" in i for i in r["issues"])
    assert any("OBR" in i for i in r["issues"])
    assert any("timezone" in i for i in r["issues"])


def test_fhir_valid_transaction_bundle():
    bundle = {
        "resourceType": "Bundle",
        "type": "transaction",
        "entry": [
            {
                "fullUrl": "urn:uuid:11111111-1111-1111-1111-111111111111",
                "resource": {"resourceType": "Patient", "birthDate": "1985-04-12"},
                "request": {"method": "POST", "url": "Patient"},
            },
            {
                "fullUrl": "urn:uuid:22222222-2222-2222-2222-222222222222",
                "resource": {
                    "resourceType": "Observation",
                    "status": "final",
                    "code": {"coding": [{"system": "http://loinc.org", "code": "1558-6"}]},
                    "subject": {"reference": "urn:uuid:11111111-1111-1111-1111-111111111111"},
                    "effectiveDateTime": "2026-12-03T14:00:00+07:00",
                    "valueQuantity": {"value": 92, "unit": "mg/dL", "system": "http://unitsofmeasure.org", "code": "mg/dL"},
                },
                "request": {"method": "POST", "url": "Observation"},
            },
        ],
    }
    r = precheck_fhir(bundle)
    assert r["ok"] and r["warnings"] == 0, r


def test_fhir_catches_dangling_ref_unverified_code_and_bad_date():
    bad = {
        "resourceType": "Bundle",
        "type": "transaction",
        "entry": [
            {
                "fullUrl": "urn:uuid:22222222-2222-2222-2222-222222222222",
                "resource": {
                    "resourceType": "Observation",
                    "code": {"coding": [{"system": "loinc", "code": "UNVERIFIED"}]},
                    "subject": {"reference": "urn:uuid:99999999-9999-9999-9999-999999999999"},
                    "effectiveDateTime": "20261203140000",
                },
                "request": {"method": "POST", "url": "Observation"},
            }
        ],
    }
    r = precheck_fhir(bad)
    assert not r["ok"]
    msgs = " | ".join(i["msg"] for i in r["issues"])
    assert "status" in msgs
    assert "not a valid URI" in msgs
    assert "UNVERIFIED" in msgs
    assert "Dangling urn:uuid" in msgs
    assert "Invalid FHIR date" in msgs


def test_satusehat_valid_bpjs_bundle():
    bundle = {
        "resourceType": "Bundle",
        "type": "transaction",
        "entry": [
            {
                "fullUrl": "urn:uuid:aaaa",
                "resource": {
                    "resourceType": "Patient",
                    "identifier": [{"system": "https://fhir.kemkes.go.id/id/nik", "value": "3171000000000001"}],
                    "birthDate": "1985-04-12",
                },
                "request": {"method": "POST", "url": "Patient"},
            },
            {
                "fullUrl": "urn:uuid:bbbb",
                "resource": {
                    "resourceType": "Encounter",
                    "status": "finished",
                    "class": {"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"},
                    "account": [{"reference": "Account/acc-1"}],
                    "period": {"start": "2026-12-03T01:00:00+00:00", "end": "2026-12-03T03:00:00+00:00"},
                },
                "request": {"method": "POST", "url": "Encounter"},
            },
            {
                "fullUrl": "urn:uuid:cccc",
                "resource": {
                    "resourceType": "ChargeItem",
                    "status": "billable",
                    "code": {"coding": [{"system": "http://terminology.kemkes.go.id/CodeSystem/kptl", "code": "10001"}]},
                    "subject": {"reference": "urn:uuid:aaaa"},
                    "context": {"reference": "urn:uuid:bbbb"},
                    "occurrenceDateTime": "2026-12-03T02:00:00+00:00",
                },
                "request": {"method": "POST", "url": "ChargeItem"},
            },
            {
                "fullUrl": "urn:uuid:dddd",
                "resource": {"resourceType": "Invoice", "status": "issued"},
                "request": {"method": "POST", "url": "Invoice"},
            },
        ],
    }
    r = precheck_fhir(bundle, satusehat=True)
    assert r["ok"] and r["warnings"] == 0, r


def test_satusehat_catches_wib_offset_and_bpjs_violations():
    bad = {
        "resourceType": "Bundle",
        "type": "transaction",
        "entry": [
            {
                "fullUrl": "urn:uuid:bbbb",
                "resource": {
                    "resourceType": "Encounter",
                    "status": "in-progress",
                    "class": {"system": "http://terminology.hl7.org/CodeSystem/v3-ActCode", "code": "AMB"},
                    "period": {"start": "2026-12-03T08:00:00+07:00", "end": "2026-12-03T10:00:00+07:00"},
                },
                "request": {"method": "POST", "url": "Encounter"},
            },
            {
                "fullUrl": "urn:uuid:cccc",
                "resource": {
                    "resourceType": "Observation",
                    "status": "final",
                    "code": {"coding": [{"system": "http://loinc.org", "code": "2345-7"}]},
                    "effectiveDateTime": "2013-01-01T00:00:00+00:00",
                    "valueQuantity": {"value": 110, "unit": "mg/dL"},
                },
                "request": {"method": "POST", "url": "Observation"},
            },
            {
                "fullUrl": "urn:uuid:dddd",
                "resource": {"resourceType": "Invoice", "status": "issued"},
                "request": {"method": "POST", "url": "Invoice"},
            },
        ],
    }
    r = precheck_fhir(bad, satusehat=True)
    assert not r["ok"]
    msgs = " | ".join(i["msg"] for i in r["issues"])
    assert "UTC (+00:00/Z)" in msgs
    assert "2014-06-03" in msgs
    assert "Encounter.status = 'finished'" in msgs
    assert "Encounter.account" in msgs
    assert "temporal violation" in msgs


if __name__ == "__main__":
    test_hl7_ok_and_warns()
    test_hl7_missing_required()
    test_fhir_valid_transaction_bundle()
    test_fhir_catches_dangling_ref_unverified_code_and_bad_date()
    test_satusehat_valid_bpjs_bundle()
    test_satusehat_catches_wib_offset_and_bpjs_violations()
    print("All validator tests passed.")
