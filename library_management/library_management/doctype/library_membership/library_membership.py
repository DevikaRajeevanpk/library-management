from frappe.model.document import Document 
from frappe.model.docstatus import DocStatus
import frappe
from frappe.utils import add_days, getdate, today

class LibraryMembership(Document):
    def before_submit(self):
        # Check if an active membership already exists
        exists = frappe.db.exists(
            "Library Membership",
            {
                "library_member": self.library_member,
                "docstatus": DocStatus.submitted(),
                "to_date": (">", self.from_date),
            },
        )
        if exists:
            frappe.throw("There is an active membership for this member")

        # Get loan period from settings and compute to_date
        loan_period = frappe.db.get_single_value("Library Settings", "loan_period")
        self.to_date = add_days(self.from_date, loan_period or 30)

        # Update status before submit
        self.update_membership_status()

    def before_save(self):
        # Always update status when saving
        self.update_membership_status()

    def update_membership_status(self):
        """
        Sets the status field:
        - 'Active' if to_date is today or in the future
        - 'Expired' if to_date is in the past
        Also updates the Library Member DocType
        """
        current_date = getdate(today())
        end_date = getdate(self.to_date) if self.to_date else None

        status = "Expired"
        if end_date and end_date >= current_date:
            status = "Active"

        # Update status in this membership
        if hasattr(self, 'status'):
            self.status = status

        # Update the Library Member's status field
        if self.library_member:
            frappe.db.set_value("Library Member", self.library_member, "status", status)
