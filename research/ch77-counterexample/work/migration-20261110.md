# Migration 2026-11-10

The repository moved from `$HOME/Project/Research/caccetta-haggkvist-conjecture/` to `$HOME/Project/Research/Topic/caccetta-haggkvist-conjecture/` on 2026-11-10, when `$HOME/Project/Research/` was split into category directories. The full mapping is `$HOME/Project/Research/.archive/migration/migration.yaml`.

617 files in this unit still record the old path: 416 JSON, 193 stdout, 5 log and 3 text, under `output/` and `work/`. They are pinned by hashes in other records, or carry hashes of their own that may cover the recorded paths, so they keep their original bytes.

Read `$HOME/Project/Research/caccetta-haggkvist-conjecture/` in them as `$HOME/Project/Research/Topic/caccetta-haggkvist-conjecture/`.

A check that opens the recorded paths runs after temporarily linking the old location; remove the link afterwards:

```sh
ln -s "$HOME/Project/Research/Topic/caccetta-haggkvist-conjecture" "$HOME/Project/Research/caccetta-haggkvist-conjecture"
# run the check
rm "$HOME/Project/Research/caccetta-haggkvist-conjecture"
```
