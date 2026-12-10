"""Run the demo scenario seed with its original exception and a failing exit code."""
import os

import frappe

if __name__ == "__main__":
    frappe.init(site=os.environ.get("FRAPPE_SITE_NAME", "logistics.local"))
    try:
        frappe.connect()
        frappe.set_user("Administrator")
        from logistics_wizard.seed_demo_scenarios import seed_all_demo_scenarios

        result = seed_all_demo_scenarios()
        if not result["success"]:
            raise RuntimeError(result["error"])
        print(f">>> Seeded {result['count']} E2E demo scenarios.")
    finally:
        frappe.destroy()
