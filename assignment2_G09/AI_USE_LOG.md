# AI USE LOG

<!-- SECB3203 prompt log. Policy: PROPOSED - for approval by the SECB3203 course team before circulation to students. Fill in, then run: python tools/check_ai_log.py AI_USE_LOG.md --assessment <key> -->

- Course: SECB3203
- Assessment: <ASSIGNMENT 2>
- Student name: <full name>
- Matric no: <matric>
- Group ID: <G09>
- AI level: <0, 1 or 2 - see the assessment brief>
- Tools cited: 
    - Member 1: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
    - Member 2: DeepSeek (2026). DeepSeek-V4.1-Flash. Retrieved 18 December 2026 from https://www.deepseek.com
    - Member 3:
    - Member 4:

## Declaration (tick exactly one)

- [ ] NIL RETURN: I did not use any generative AI tool for this assessment.
- [X] I used AI. Every interaction that influenced my work is logged below. The log is true and complete.

## Entry 1 - Member 1 (NUR ANISAH SOLEHAH BINTI MOHD HAMIM)

- Date: 18 December 2026
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: explain
- Prompt: Explain what I need to understand by the end of this assignment as Member 1 and guide me step-by-step on how to split my work into clean git commits.
- Output: Summarized Member 1 responsibilities (T1 & T5: 5-step data cleaning without mutating raw input, ExpressionDataset validation/immutability, CSV exports, and unit tests) and provided a step-by-step plan to split the work into small, meaningful git commits.
- Verified by: Checked requirements against the assignment brief, `GROUP_CONTRACT.md`, and `src/a2_expression.py` docstrings.
- My change: Followed the commit plan to organize my work into small commits while adapting the Group ID, member roles, and commit messages to match our repository.
- Used in: Overall workflow, `GROUP_CONTRACT.md`, and `src/a2_expression.py` commit history.

## Entry 2 - Member 1 (NUR ANISAH SOLEHAH BINTI MOHD HAMIM)

- Date: 18 December 2026
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: review
- Prompt: Recheck my code in `src/a2_expression.py` and `tests/test_a2_expression.py`, correct any issues, and help me add Member 1 unit tests without touching Member 2's work.
- Output: Confirmed Member 1 and Member 2 implementations in `src/a2_expression.py`, identified duplicate and unused imports in `tests/test_a2_expression.py`, and provided Member 1 unit tests for `gene_columns`, `clean_expression`, validation/immutability, and CSV exports appended below Member 2's tests.
- Verified by: Ran `python -m pytest` and `ruff check src tests` in VS Code terminal and confirmed all tests and lint checks passed.
- My change: Removed the duplicate import lines, kept all of Member 2's existing tests untouched, appended my Member 1 unit tests, and resolved git push/rebase conflicts manually.
- Used in: `tests/test_a2_expression.py` (Member 1 test functions: `test_gene_columns_returns_prefixed_in_order`, `test_clean_expression_rules_and_log`, `test_dataset_rejects_invalid_inputs`, `test_dataset_immutability_and_properties`, `test_to_csv_and_export_ranking`).

## Entry 3 - Member 2: FAKHIRA ANISA BINTI MOHD RADZI

- Date: 17 Dec 2026, 11:17 PM
- Tool: DeepSeek (2026). DeepSeek-V4.1-Flash. Retrieved 18 December 2026 from https://www.deepseek.com
- Purpose: generate-code
- Prompt: "implement filter_genes(min_cpm, min_samples): keep genes with CPM >= min_cpm in at least min_samples samples, raw scale only, ValueError if min_samples out of range or no gene passes, new dataset returned, original unchanged"
- Output: The AI returned a method using `totals = m.sum(axis=0, keepdims=True)`, `cpm_matrix = (m / totals) * CPM_FACTOR`, and `mask = (cpm_matrix >= min_cpm).sum(axis=1) >= min_samples`.
- Verified by: Ran test_filter_genes_keeps_expected_gene, test_filter_genes_invalid_min_sample_raises, test_filter_genes_does_not_modify_original — all pass.
- My change: I added cleaning_log=self.cleaning_log to the return so the new dataset carries the log. I fixed ruff by writing zip(self.genes, mask, strict=True) instead of the AI's plain zip. I removed the double self.table copy by caching src = self.table once.
- Used in: src/a2_expression.py

## Entry 4 - Member 2: FAKHIRA ANISA BINTI MOHD RADZI

- Date: 18 Dec 2026, 12:04 AM
- Tool: DeepSeek (2026). DeepSeek-V4.1-Flash. Retrieved 18 December 2026 from https://www.deepseek.com
- Purpose: tests-plan
- Prompt: "write own tests for with_metadata, group_summary< filter_genes and counts_to_dataset that cover validation errors, metadata merge, group means/SD/counts, the CPM filter, and an input-not-modified check"
- Output:  The AI returned around 13 test functions, the _four_sample_ds() helper, and used pytest.approx for floats.
- Verified by: Ran `python -m pytest tests/test_a2_expression.py --collect-only -q` — all tests collect.
- My change: I rejected few tests and rewrote the first version of test_group_summary_by_condition because the AI's version asserted `summary.index == {"control", "treated"}` — but group_summary returns a DataFrame with condition as a column, not the index.
- Used in: tests/test_a2_expression.py

## Entry 5 - Member 4: BATRISYIA AMANI BINTI KHAIRUN HALED
- Date: 18 December 2026, 09:08 AM
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: explaining the task
- Prompt: as member 4 of the group, what i need to understand to get this task done
- Output: To do your part, you need to understand what the pipeline does, what the cleaning log means, how to read the rankings, why 4 samples per group is a weak basis, and how to use Git.
- Verified by: SECB3203_assignment2_student docs file and initial `README.md`
- My change: Understanding all the listed output before and during completing the tasks.
- Used in: `src/a2_expression.py` and `docs/interpretation.py`

## Entry 6 - Member 4: BATRISYIA AMANI BINTI KHAIRUN HALED
- Date: 18 December 2026, 09:08 AM
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: finding error
- Prompt: spot error in my code, and how i can fix it
- Output: To do your part, you need to understand what the pipeline does, what the cleaning log means, how to read the rankings, why 4 samples per group is a weak basis, and how to use Git.
- Verified by: SECB3203_assignment2_student docs file and initial `README.md`
- My change: Understanding all the listed output before and during completing the tasks.
- Used in: `src/a2_expression.py` and `docs/interpretation.py`
