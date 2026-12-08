"""Create the standard Logistics Manager role if missing."""

from __future__ import annotations

import frappe


def execute():
    if not frappe.db.exists("Role", "Logistics Manager"):
        role = frappe.get_doc(
            {
                "doctype": "Role",
                "role_name": "Logistics Manager",
                "desk_access": 1,
            }
        )
        role.insert(ignore_permissions=True)
