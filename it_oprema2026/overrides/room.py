import frappe

def before_save(doc, method):
    set_location_details(doc)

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