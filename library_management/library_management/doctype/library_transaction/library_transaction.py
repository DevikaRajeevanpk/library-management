import frappe
from frappe.model.document import Document
from frappe.model.docstatus import DocStatus

class LibraryTransaction(Document):

    def before_submit(self):
        if self.type == "Issue":
            self.validate_issue()
            self.validate_maximum_limit()

            # get article
            article = frappe.get_doc("Article", self.article)

            # check quantity
            if article.quantity <= 0:
                frappe.throw("This article is not available right now.")

            # reduce quantity by 1
            article.quantity -= 1

            # update status
            article.status = "Issued" if article.quantity == 0 else "Available"
            article.save()

        elif self.type == "Return":
            self.validate_return()

            article = frappe.get_doc("Article", self.article)

            # increase quantity by 1 on return
            article.quantity += 1

            # update status
            article.status = "Available"
            article.save()

    def validate_issue(self):
        self.validate_membership()

    def validate_return(self):
        pass

    def validate_maximum_limit(self):
        max_articles = frappe.db.get_single_value("Library Settings", "max_articles")

        count = frappe.db.count(
            "Library Transaction",
            {
                "library_member": self.library_member,
                "type": "Issue",
                "docstatus": DocStatus.submitted(),
            },
        )

        if count >= max_articles:
            frappe.throw("Maximum limit reached for issuing articles")

    def validate_membership(self):
        valid_membership = frappe.db.exists(
            "Library Membership",
            {
                "library_member": self.library_member,
                "docstatus": DocStatus.submitted(),
                "from_date": ("<=", self.date),
                "to_date": (">=", self.date),
            },
        )

        if not valid_membership:
            frappe.throw("The member does not have a valid membership")
