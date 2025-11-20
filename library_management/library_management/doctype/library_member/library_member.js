// Copyright (c) 2025, Faris Ansari and contributors
// For license information, please see license.txt

frappe.ui.form.on("Library Member", {
    refresh: function(frm) {
        // Add custom buttons
        frm.add_custom_button("Create Membership", () => {
            frappe.new_doc("Library Membership", {
                library_member: frm.doc.name,
            });
        });

        frm.add_custom_button("Create Transaction", () => {
            frappe.new_doc("Library Transaction", {
                library_member: frm.doc.name,
            });
        });

        // Update status automatically on refresh
        update_status(frm);
    },

    membership_end_date: function(frm) {
        // Update status whenever end date changes
        update_status(frm);
    }
});

// Helper function to update Status
function update_status(frm) {
    if(frm.doc.membership_end_date){
        // Calculate difference in days between end date and today
        let diff = frappe.datetime.get_day_diff(frm.doc.membership_end_date, frappe.datetime.get_today());

        if(diff >= 0){
            frm.set_value('status', 'Active');
        } else {
            frm.set_value('status', 'Expired');
        }
    } else {
        frm.set_value('status', ''); // Clear status if no date
    }

    // Make Status read-only so user cannot edit it
    frm.set_df_property('status', 'read_only', 1);
}
