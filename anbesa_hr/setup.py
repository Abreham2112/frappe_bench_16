import os, json, frappe

def load_customizations():
    # 1. Ensure Hero Banner exists
    banner_name = "Anbesa Slogan Hero Banner"
    banner_path = os.path.expanduser("~/fixtures/custom_html_block.json")
    if os.path.exists(banner_path):
        with open(banner_path) as f:
            for b in json.load(f):
                if frappe.db.exists("Custom HTML Block", b.get("name")):
                    frappe.delete_doc("Custom HTML Block", b.get("name"), ignore_permissions=True)
                frappe.get_doc(b).insert(ignore_permissions=True)
        print("✓ Hero Banner HTML block registered")

    # 2. Build Workspace with embedded banner at the top
    ws_path = os.path.expanduser("~/anbesa_hr.json")
    if os.path.exists(ws_path):
        with open(ws_path) as f:
            ws = json.load(f)
        
        ws["type"] = "Workspace"
        ws["public"] = 1
        ws["sequence_id"] = 0.1
        ws["is_hidden"] = 0
        ws["module"] = "HR"
        ws["title"] = "Anbesa HR"

        # Embed the Hero Banner block at the very top of the layout
        content_blocks = json.loads(ws.get("content", "[]"))
        # Add banner block if not already first
        if not any(b.get("data", {}).get("custom_block_name") == banner_name for b in content_blocks):
            banner_block = {
                "type": "custom_block",
                "data": {"custom_block_name": banner_name, "col": 12}
            }
            content_blocks.insert(0, banner_block)
        
        ws["content"] = json.dumps(content_blocks)
        ws["custom_blocks"] = [{"custom_block_name": banner_name}]

        # Keep valid links and shortcuts
        if "links" in ws:
            ws["links"] = [l for l in ws["links"] if not l.get("link_to") or frappe.db.exists("DocType", l["link_to"])]
        if "shortcuts" in ws:
            ws["shortcuts"] = [s for s in ws["shortcuts"] if not s.get("link_to") or frappe.db.exists("DocType", s["link_to"])]

        if frappe.db.exists("Workspace", "Anbesa HR"):
            frappe.delete_doc("Workspace", "Anbesa HR", ignore_permissions=True)
            
        frappe.get_doc(ws).insert(ignore_permissions=True)
        print("✓ Anbesa HR Workspace created with banner embedded")

    frappe.db.commit()
    print("\n🎉 DONE!")
