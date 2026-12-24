"""Small knowledge base the agent drafts replies from. One article per common issue."""

KB = {
    "pw_reset": "To reset your password, go to the self-service portal and choose 'Forgot password'. If your account is locked, it unlocks automatically after 15 minutes, or IT can unlock it now.",
    "vpn": "Please restart the VPN client and sign in again. If you see a certificate error, update the client from the software centre. IT will follow up if it still drops.",
    "new_laptop": "Hardware faults are logged with IT for a repair or replacement. Please book a drop-off slot and back up any local files first.",
    "leave": "Annual leave is booked in the HR system under 'Time off'. Your remaining balance is shown on the same page. Compassionate leave is agreed with your line manager.",
    "payroll": "Payroll queries are checked against your timesheet. Please share the payslip month and the item that looks wrong, and payroll will reply within 2 working days.",
    "expenses": "Expense claims need a receipt for every item and must be submitted within 30 days. Rejected claims show the reason in the expenses tool.",
    "invoice": "Supplier invoices need a matching purchase order. Finance will check the PO and payment status and reply to the supplier directly.",
    "booking": "Support will look up the passenger's booking reference and confirm the assistance with station staff. If the passenger is travelling now, call the station directly.",
    "app_bug": "Please share the device, app version and steps to reproduce. Support will log it with engineering and share a workaround if there is one.",
    "test_fail": "QA will check the latest failing run, compare it with the last green build and flag the commit that introduced the failure.",
    "release": "QA will reproduce the issue on staging and decide with the release manager whether it blocks the release.",
}
