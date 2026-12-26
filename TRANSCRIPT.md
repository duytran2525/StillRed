# StillRed · What did the rerun miss?

A silent 26-second walkthrough. The examples run from a StillRed 0.3.0
source checkout with Python 3.11 or later. The animation uses the two
recorded TOML jobs and replays actual command output at reading speed.
The test IDs stand for real cases in the study. Times are chapter marks.

**00:00** The second job passed all 341 cases it ran. Did it cover the
ten tests that had failed? Each dot is one case in the second job.

**00:04** Compare test identities in the same lane. The four cases with
a later pass are T0543, T0611, T0699, T0739. The other six IDs are
absent. Their results remain unverified.

**00:10** Replay the recorded runs in a new directory.

```sh
python examples/green.py --save demo-reports
```

```text
1-primary.xml  tomli==2.2.1  681 cases  10 failed
2-primary.xml  tomli==2.4.0  341 cases  0 failed

Later passed: 4   Still unverified: 6
  test_contract[T0613]  failed in 1-primary.xml  (absent)
  test_contract[T0733]  failed in 1-primary.xml  (absent)
  test_contract[T0745]  failed in 1-primary.xml  (absent)
  test_contract[T0773]  failed in 1-primary.xml  (absent)
  test_contract[T0809]  failed in 1-primary.xml  (absent)
  test_contract[T0817]  failed in 1-primary.xml  (absent)
```

**00:17** Pass the six open items to the next shift. The video shows
one entry. The complete output follows. In this example the history
check returns 1. Keep the test runner's result separately.

```sh
python -m stillred check demo-reports --markdown
```

**StillRed** | Run 2 | 6 unverified | 4 later passed

- [ ] `primary` `"contract" / "test_contract[T0613]"` failed in `1-primary.xml` -> not in the latest report (`2-primary.xml`)
- [ ] `primary` `"contract" / "test_contract[T0733]"` failed in `1-primary.xml` -> not in the latest report (`2-primary.xml`)
- [ ] `primary` `"contract" / "test_contract[T0745]"` failed in `1-primary.xml` -> not in the latest report (`2-primary.xml`)
- [ ] `primary` `"contract" / "test_contract[T0773]"` failed in `1-primary.xml` -> not in the latest report (`2-primary.xml`)
- [ ] `primary` `"contract" / "test_contract[T0809]"` failed in `1-primary.xml` -> not in the latest report (`2-primary.xml`)
- [ ] `primary` `"contract" / "test_contract[T0817]"` failed in `1-primary.xml` -> not in the latest report (`2-primary.xml`)

Covers the supplied reports. Check the test runner and missing jobs separately.

**00:22** Try the built-in checkout example. It needs no reports or network.

```sh
python -m stillred demo
```
