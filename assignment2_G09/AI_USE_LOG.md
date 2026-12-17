# AI USE LOG

<!-- SECB3203 prompt log. Policy: PROPOSED - for approval by the SECB3203 course team before circulation to students. Fill in, then run: python tools/check_ai_log.py AI_USE_LOG.md --assessment <key> -->

- Course: SECB3203
- Assessment: <e.g. Lab 4>
- Student name: <full name>
- Matric no: <matric>
- Group ID: <group work only, else n/a>
- AI level: <0, 1 or 2 - see the assessment brief>
- Tools cited: 
    - Member 1:
    - Member 2: DeepSeek (2026). DeepSeek-V4.1-Flash. Retrieved 18 December 2026 from https://www.deepseek.com
    - Member 3:
    - Member 4:

## Declaration (tick exactly one)

- [ ] NIL RETURN: I did not use any generative AI tool for this assessment.
- [X] I used AI. Every interaction that influenced my work is logged below. The log is true and complete.

## Entry 1

- Date: <Date and time of the interaction>
- Tool: <Tool name, version, access date and URL (UTM citation format)>
- Purpose: <One of: explain, hint, review, debug, generate-code, generate-text, tests-plan, other>
- Prompt: <The exact prompt you typed (paste it)>
- Output: <What the AI gave back, in 1 to 3 lines (attach the full text if you used it)>
- Verified by: <How you checked it: ran pytest, read the docs, compared with data, asked lecturer>
- My change: <What you accepted, rejected or rewrote, and why>
- Used in: <File and function, or report section, where it ended up (or 'not used')>

## Entry 2 - Member 2: FAKHIRA ANISA BINTI MOHD RADZI

- Date: 17 Dec 2026, 11:17 PM
- Tool: DeepSeek (2026). DeepSeek-V4.1-Flash. Retrieved 18 December 2026 from https://www.deepseek.com
- Purpose: generate-code
- Prompt: "implement filter_genes(min_cpm, min_samples): keep genes with CPM >= min_cpm in at least min_samples samples, raw scale only, ValueError if min_samples out of range or no gene passes, new dataset returned, original unchanged"
- Output: The AI returned a method using `totals = m.sum(axis=0, keepdims=True)`, `cpm_matrix = (m / totals) * CPM_FACTOR`, and `mask = (cpm_matrix >= min_cpm).sum(axis=1) >= min_samples`.
- Verified by: Ran test_filter_genes_keeps_expected_gene, test_filter_genes_invalid_min_sample_raises, test_filter_genes_does_not_modify_original — all pass.
- My change: I added cleaning_log=self.cleaning_log to the return so the new dataset carries the log. I fixed ruff by writing zip(self.genes, mask, strict=True) instead of the AI's plain zip. I removed the double self.table copy by caching src = self.table once.
- Used in: src/a2_expression.py

## Entry 3 - Member 2: FAKHIRA ANISA BINTI MOHD RADZI

- Date: 18 Dec 2026, 12:04 AM
- Tool: DeepSeek (2026). DeepSeek-V4.1-Flash. Retrieved 18 December 2026 from https://www.deepseek.com
- Purpose: tests-plan
- Prompt: "write own tests for with_metadata, group_summary< filter_genes and counts_to_dataset that cover validation errors, metadata merge, group means/SD/counts, the CPM filter, and an input-not-modified check"
- Output:  The AI returned around 13 test functions, the _four_sample_ds() helper, and used pytest.approx for floats.
- Verified by: Ran `python -m pytest tests/test_a2_expression.py --collect-only -q` — all tests collect.
- My change: I rejected few tests and rewrote the first version of test_group_summary_by_condition because the AI's version asserted `summary.index == {"control", "treated"}` — but group_summary returns a DataFrame with condition as a column, not the index.
- Used in: tests/test_a2_expression.py
