---
name: second-source
description: Draft source-backed checks for a research data pipeline before reading its code. Use when a researcher asks to test, verify or check code that imports, cleans or transforms data, especially code written with AI.
---

# Second Source

Write checks whose expected values come from outside the code. A test derived from the code can repeat its mistakes.

## 1. Ask before reading the implementation

Do not open the pipeline code or its existing tests yet. If you have already seen them in this session, say so and suggest a fresh session.

Ask the researcher for:

- the question the data has to answer;
- the documentation of the input and output formats;
- a few values they already know from somewhere else, such as a published figure or a field measurement;
- how missing data is marked in the source;
- the errors that would change their conclusion.

## 2. Draft the cards

Write one `<name>.card.toml` file per claim, five to ten in total:

```toml
claim = "What must be true of the output, in one sentence a domain expert can judge."
source = "Document, section and link, or the name and date of a written answer."
confirmed_by = ""
check = "module:function"
```

- Open every source you cite and find the passage that supports the claim. If you cannot open it, say so in `source`.
- If a claim has no source, ask the researcher. Never fill the gap with a plausible reference.
- Cover missing values, units, coordinate order, time zones, duplicates, row counts and physical limits where they apply.
- For each claim, ask which valid data could break it. Border cases such as islands, sea level or leap days belong in the card.
- Leave `confirmed_by` empty. Only a person fills it in, after opening the source.

## 3. Write the checks

Now look at the output format, and at the code only as far as you need to run it. Each check function takes no arguments and yields one line per problem. Do not change a claim to make a check pass.

Run them with `pytest -p second_source <cards folder>`.

## 4. Report

List what failed, which cards nobody has confirmed, and what no card covers. A failure can mean the data is wrong or the card is wrong: show the evidence for both and let the researcher decide.
