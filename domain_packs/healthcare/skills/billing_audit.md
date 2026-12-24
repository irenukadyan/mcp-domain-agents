# Healthcare CMS-1500 & Clinical Billing Audit Playbook
1. **Observation vs. Emergency Dept Rule:** Flag CPT `99284` (ED Visit) if the Clinical Note states the patient was admitted directly to Outpatient Observation without an Emergency Department encounter.
2. **Lab-to-Bill Reconciliation:** Verify that every billed lab CPT (e.g., `83036` HbA1c) has a matching result on the Lab Report.
3. **Output Format:** Return a structured audit summary with a Markdown table: `| CPT / Item | Status | Clinical & Billing Evidence |`.
