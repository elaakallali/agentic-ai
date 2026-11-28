# Local AFI data
Original supplied files go in sources/. Imported originals and extracted text live in store/ (SQLite plus files). All source documents and runtime data are ignored by Git. Excel values are not yet mapped to contracts; formulas are preserved as formulas and not recalculated. No model downloads or outbound AI requests occur during import.

## Initial source observations (verify before contract import)

The supplied annual procurement plan has two sheets: طلبات العروض and الإستشارات. The cost header states amounts are in THOUSANDS of dinars; retain that unit explicitly when mapping values. Multi-row headers describe different date milestones. Many dates are month/year strings, not exact dates, so do not invent a day for alerts. Row-number columns include Excel formulas such as =A9+1; totals are formulas too. The current library preserves these formulas and does not use them as contract identifiers or calculated totals. A future semantic index must include header context when indexing spreadsheet rows.
