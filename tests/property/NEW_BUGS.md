# New bugs found while property testing

## `dump_args` emits invalid TOML for JSON arguments containing mappings inside lists

**Minimal reproducer**

```python
import asyncio, json
from pathlib import Path
from panpath import PanPath
from pipen_args.parser_ import Parser
from pipen_args.utils import dump_args

parser = Parser()
parser.add_argument("--val", type="json")
ns = parser.parse_args(["--val", json.dumps([0, {}])], _internal=True)
dest = PanPath(Path("/tmp/args.toml"))
asyncio.run(dump_args(parser, ns, dest, []))
print(dest.read_text())
```

**Expected**

A valid TOML file that parses back to `{"val": [0, {}]}` (or an explicit error if the
value cannot be represented).

**Actual**

```
val = [0
[[val]]
]

```

`tomllib.loads` raises `TOMLDecodeError: Unclosed array`. The same malformed output occurs
for a mapping nested in a list inside another table (`{"a": [0, {}]}`), and `_dump_dict`
does not detect it because the serializer call returns a string without raising.
