# __init__.py — the display folder marker

[Open the file](../src/display/__init__.py)

## Its job

This empty file marks the display folder as a Python package.
A package is a group of files that Python can import together.

## Functions

There are no functions, values, or drawing calls here.
Opening or importing it does not start the game.

## Small example

```python
from src.display.main_despaly import des_main
```

Python uses the package folders to find `main_despaly.py` and its `des_main`
function. The real game loop is in that other file, not here.
