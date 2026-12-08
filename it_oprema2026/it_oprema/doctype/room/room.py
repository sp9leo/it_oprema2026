import frappe
from frappe.model.document import Document


class Room(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.types import DF

        bounds_bottom: DF.Int
        bounds_left: DF.Int
        bounds_right: DF.Int
        bounds_top: DF.Int
        color: DF.Color | None
        floorplan: DF.Link
        location: DF.Link | None
        location_details: DF.Data | None
        room_name: DF.Data
    # end: auto-generated types

    pass
