# config.py — read safe game settings

[Open the code](../src/display/config.py)

## 1. Its job

Read the config file and return checked settings. It does not draw or run a
game. Both launchers call `load_config()` before opening the display.

The input is a file path. The output is a dictionary called `config`,
with names such as `lives`, `level`, and `points_per_ghost`.

## 2. Its functions

- `strip_comments(text)`: remove whole lines starting with `#`, including
  lines with spaces before `#`. Keep empty lines in their place so error line
  numbers stay correct. It does not remove inline comments after JSON values.
- `read_integer(data, key, default, minimum, maximum, label)`: read one whole
  number. If missing, the wrong type, or out of range, show a warning and use
  `default`. `label` is the setting name shown in the warning.
- `validate_config(raw)`: check the decoded JSON. Keep only known settings,
  fix bad values, and add default levels until there are at least ten.
- `reject_constant(value)`: reject special numbers such as `NaN` and `Infinity`.
  They are not standard JSON numbers.
- `load_config(path)`: read the file, remove comments, decode JSON, check the
  values, and return the settings.

## 3. Code worth understanding

### Read in a safe order

```python
with open(path, "r", encoding="utf-8") as file:
    text = file.read()
```

`with` closes the file even if reading fails. UTF-8 is the text format.
`json.loads()` then changes the text into Python data.
A broken file raises an error for the launcher to show. It is not silently
replaced with a full new config.

### True is not a setting number

Python sometimes treats `True` like 1. The code rejects booleans first,
so `true` in JSON is not accepted as a maze width or points value.

### Defaults

Lives must be 3. Width and height must be 15-25. The default time is 90 seconds.
Default points are 10 for small dots, 50 for big dots, and 200 for ghosts.
Default seed is 42. Default score filename is `highscores.json`.

Unknown keys are ignored. Bad score filenames, including blank text or `#`,
use the default. Fewer than ten valid levels get extra 15-by-15 boards.

## 4. Small example

```python
from pathlib import Path
from src.display.config import load_config

config = load_config(Path("config.json"))
print(config["lives"])  # 3
```

If the input gives `points_per_ghost` as -5, a warning is shown and the returned
value is 200. The backend receives the safe value, not -5.
