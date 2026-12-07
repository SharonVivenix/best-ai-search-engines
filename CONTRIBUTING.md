# Contributing

This repo files AI search tools by role and job and ships a small router over that data. The most useful contributions are a corrected fact with a vendor link and a new tool with a clear role.

## Change the data, then regenerate

1. Edit [tools.yaml](tools.yaml). One entry per tool, entry plan facts only.
2. Set `role` to `monitor` or `engine`, and give at least one `jobs` key.
3. Never type the README table by hand. Run `python render_table.py --write`, then `python render_table.py --check`.
4. Open a pull request with the vendor link.

## Accepted

* Price, plan or engine changes with a source link.
* A new tool with a role, a job key and one honest limit.
* Extra router options, with a test.

## Not accepted

* Affiliate or tracking links.
* Review scores and star ratings.
* Dependencies beyond PyYAML.

## Run the tests

```bash
pip install -r requirements.txt
python -m unittest discover -s tests
```
