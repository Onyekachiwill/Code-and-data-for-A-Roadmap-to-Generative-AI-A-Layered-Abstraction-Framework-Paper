# search_output

Output of `scripts/run_literature_search.py` (Section 2.2 and Table 1 of the article).
Run on 4 December 2026, limited to works published by 30 September 2026.

- `summary.txt`: record counts per keyword group in OpenAlex and arXiv, and coverage of the cited works.
- `search_log.json`: every query sent, with its date and the number of records returned. The API key is not stored.
- `coverage.csv`: one row per cited work: the OpenAlex record it was matched to, whether that record has an abstract, and which keyword groups (G1 to G5) match its title and abstract.
- `published_versions.csv`: cited preprints for which OpenAlex lists a published version. Both were checked against the publisher records and the bibliography was updated.

`cache.json` is not included; it only stores raw API responses so that an interrupted run can resume.

Known matching issues, found when checking `coverage.csv`. Neither changes the coverage count, because none of these works is retrieved by any group:
- `lecun2015deep` (Nature article) and `goodfellow2016deep` (MIT Press book) were both matched to the same OpenAlex record, W2919115771.
- `iea2025energy` (IEA report "Energy and AI") was matched to W3018181611, which is probably the journal of the same name rather than the report.

Counts from OpenAlex and arXiv change as the indexes are updated, so a later run will give slightly different numbers.

Publication years: the `year` column of `coverage.csv` is blank for 10 works whose year the script could not read from the bibliography. The counts by period in Section 2.2 of the article use the bibliography years of Table 2 for all 192 works: 37 of the 152 works published since 2017 and 1 of the 40 earlier works are matched (38 in total).
