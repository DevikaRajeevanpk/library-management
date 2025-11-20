from frappe.model.document import Document

class LibraryMember(Document):
    def before_save(self):
        # Set full name
        self.full_name = f"{self.first_name} {self.last_name or ''}"
