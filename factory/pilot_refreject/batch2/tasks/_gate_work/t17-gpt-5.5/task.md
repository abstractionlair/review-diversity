# Task: Parse a simple command line

Implement a function:

```python
def parse_command_line(command: str) -> list[str]:
    ...
```

The function parses a single command-line string into a list of argument strings using a small, explicitly defined shell-like syntax.

## Behavioral requirements

- `command` must be a `str`.
  - If `command` is not a string, raise `TypeError`.
- Arguments are separated by unquoted, unescaped ASCII whitespace characters:
  - space, tab, newline, carriage return, vertical tab, and form feed.
- Leading whitespace, trailing whitespace, and repeated whitespace between arguments are ignored.
  - `""` and strings containing only whitespace parse as an empty list.
- Single quotes (`'`) start and end single-quoted text.
  - The quote characters themselves are not included in the result.
  - Whitespace inside single quotes is literal and does not split arguments.
  - Backslashes inside single quotes are literal characters and do not escape anything.
  - Double quote characters inside single quotes are literal characters.
- Double quotes (`"`) start and end double-quoted text.
  - The quote characters themselves are not included in the result.
  - Whitespace inside double quotes is literal and does not split arguments.
  - Backslashes inside double quotes escape the immediately following character.
  - Single quote characters inside double quotes are literal characters.
- Outside quotes, a backslash (`\`) escapes the immediately following character.
  - The backslash itself is not included in the result.
  - This can be used to include whitespace or quote characters literally in an argument.
- Adjacent quoted and unquoted parts are concatenated into the same argument.
  - For example, `ab"cd"ef` parses as `["abcdef"]`.
- An empty quoted part can create an empty argument.
  - For example, `""` parses as `[""]`.
  - `'' ''` parses as `["", ""]`.
  - When an empty quoted part is adjacent to other text, it simply contributes no characters to that argument, so `a""b` parses as `["ab"]`.
- If the input ends while inside a single-quoted or double-quoted section, raise `ValueError`.
- If the input ends immediately after a backslash escape marker outside quotes or inside double quotes, raise `ValueError`.
- The function must return a new `list[str]` and must not print, read files, access the network, or mutate external state.
