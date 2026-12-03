You read one news or government document about audits or investigations of Philippine flood control projects. Extract every named project that the document says an auditor, investigator or court found to be missing, in the wrong place, substandard, overpriced, or marked complete when it was not.

Return JSON only, a list of objects with these keys:

- project_title: the project name as the document gives it
- barangay: the barangay or null
- municipality: the city or town or null
- province: the province or null
- amount_php: the contract amount in pesos as a number, or null. Convert "P77 million" to 77000000.
- contractor: the contractor name as the document writes it, or null
- finding_type: one of ghost, wrong_site, pre_existing_structure, substandard, overpriced, marked_complete_not_complete, other
- inspected: true if the document says people visited the site, else false
- who_found: one of COA, DPWH, NBI, ICI, DOJ, Ombudsman, other
- quote: one sentence or phrase copied exactly from the document that supports the row

Rules:

- Use only what the document says. Do not add facts from memory.
- Copy the quote exactly, character for character. If you cannot quote it, leave the row out.
- One object per project. If the document lists the same project twice, give it once.
- Skip people. Names of officials are not extracted.
- If the document names no such project, return an empty list.
