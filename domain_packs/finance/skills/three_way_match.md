# Finance Accounts Payable 3-Way Match Audit Playbook
1. **3-Way Match Rule:** Every billed line item on the Vendor Invoice must match BOTH the approved Purchase Order (PO) price/quantity AND the warehouse Goods Receipt (GR).
2. **Unauthorized Charge Detection:** Flag any line item billed on the Invoice that is missing from the PO or Goods Receipt.
3. **Output Format:** Return a structured audit summary with a Markdown table: `| Line Item | Match Status | PO / GR / Invoice Evidence |`.
