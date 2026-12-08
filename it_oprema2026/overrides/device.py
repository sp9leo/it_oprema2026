import frappe


def before_save(doc, method):
    set_location_details(doc)
    track_location_change(doc)
    propagate_location_to_members(doc)


def set_location_details(doc):
    """Compose a read-only 'number - name' label for the linked location."""
    if not doc.location:
        doc.location_details = ""
        return
    loc = frappe.db.get_value("Location", doc.location, ["location_number", "location_name"], as_dict=True)
    if not loc:
        doc.location_details = doc.location
        return
    number = (loc.location_number or "").strip()
    name = (loc.location_name or "").strip()
    if number and name:
        doc.location_details = f"{number} - {name}"
    else:
        doc.location_details = name or number or doc.location


def track_location_change(doc):
    if doc.is_new() or not hasattr(doc, "location"):
        return
    old_location = frappe.db.get_value("Device", doc.name, "location") if not doc.is_new() else None
    new_location = doc.location
    if old_location != new_location:
        log = frappe.get_doc(
            {
                "doctype": "Device Location Log",
                "device": doc.name,
                "location": new_location,
                "previous_location": old_location,
                "timestamp": frappe.utils.now(),
                "user": frappe.session.user,
            }
        )
        log.insert(ignore_permissions=True)


def propagate_location_to_members(doc):
    if not doc.is_computer or doc.is_new():
        return
    old_location = frappe.db.get_value("Device", doc.name, "location")
    new_location = doc.location
    if old_location == new_location:
        return
    members = frappe.get_all(
        "Device Group Member",
        filters={"parent": doc.name},
        fields=["device"]
    )
    for m in members:
        frappe.db.set_value("Device", m.device, "location", new_location)
        log = frappe.get_doc(
            {
                "doctype": "Device Location Log",
                "device": m.device,
                "location": new_location,
                "previous_location": old_location,
                "timestamp": frappe.utils.now(),
                "user": frappe.session.user,
                "notes": f"Auto-sync from group leader {doc.name}",
            }
        )
        log.insert(ignore_permissions=True)
