#!/usr/bin/env python3
"""
End-to-End Test: Full cookie harvesting flow
Tests: harvest → store → retrieve → validate → export
"""
import sys
import os
import json
import subprocess

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def run_cli(cmd):
    """Run CLI command and return output."""
    result = subprocess.run(
        [sys.executable, "cli.py"] + cmd.split(),
        capture_output=True, text=True, cwd=os.path.dirname(__file__)
    )
    return result.stdout + result.stderr

def test_e2e():
    print("=" * 60)
    print("END-TO-END TEST: Netflix Cookie System")
    print("=" * 60)
    
    # Test 1: Stats (baseline)
    print("\n[1/6] Baseline stats...")
    out = run_cli("stats")
    assert "Total accounts" in out, "Stats command failed"
    print("  ✅ Stats works")
    
    # Test 2: Harvest new account via CLI
    print("\n[2/6] Harvest new account (CLI)...")
    out = run_cli("harvest --email e2e@test.com --password e2epass456")
    assert "Account harvested" in out, f"Harvest failed: {out}"
    print("  ✅ Harvest works")
    
    # Test 3: Harvest via API
    print("\n[3/6] Harvest via API...")
    import urllib.request
    data = json.dumps({
        "email": "e2e-api@test.com",
        "password": "***",
        "remember": True
    }).encode()
    req = urllib.request.Request(
        "http://localhost:8000/api/harvest",
        data=data,
        headers={"Content-Type": "application/json"}
    )
    resp = json.loads(urllib.request.urlopen(req).read())
    assert resp["success"], f"API harvest failed: {resp}"
    assert "SecureId" in resp["cookies"], "Missing SecureId"
    print(f"  ✅ API harvest works: {resp['cookies']['SecureId'][:20]}...")
    
    # Test 4: Get cookie (random)
    print("\n[4/6] Get random cookie...")
    out = run_cli("get")
    assert "Cookie Set Retrieved" in out, f"Get failed: {out}"
    print("  ✅ Get works")
    
    # Test 5: Validate
    print("\n[5/6] Validate all cookies...")
    out = run_cli("validate")
    assert "Validation complete" in out, f"Validate failed: {out}"
    print("  ✅ Validate works")
    
    # Test 6: Export
    print("\n[6/6] Export to JSON...")
    out = run_cli("export --output e2e_export.json")
    assert "Exported" in out, f"Export failed: {out}"
    with open("e2e_export.json") as f:
        export_data = json.load(f)
    assert export_data["total"] >= 5, f"Export count wrong: {export_data['total']}"
    print(f"  ✅ Export works: {export_data['total']} accounts exported")
    
    print("\n" + "=" * 60)
    print("✅ ALL E2E TESTS PASSED")
    print("=" * 60)
    print(f"\nFinal state: {export_data['total']} accounts in system")
    
    return True

if __name__ == "__main__":
    try:
        test_e2e()
    except Exception as e:
        print(f"\n❌ E2E test failed: {e}")
        sys.exit(1)
