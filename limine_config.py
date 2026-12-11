"""Lossless line-based editing of modern Limine configuration files."""

from dataclasses import dataclass
import re

HEADER = re.compile(r"^[ \t]*(/+)(\+?)(.*)$")
OPTION = re.compile(r"^([ \t]*)([\w]+)([ \t]*:[ \t]*)(.*)$")


@dataclass(frozen=True)
class Entry:
    start: int
    end: int
    depth: int
    title: str


class Config:
    def __init__(self, source):
        self.lines = source.splitlines(keepends=True)
        self.eol = "\r\n" if "\r\n" in source else "\n"

    def __str__(self):
        return "".join(self.lines)

    def entries(self):
        headers = []
        for index, line in enumerate(self.lines):
            match = HEADER.fullmatch(line.rstrip("\r\n"))
            if match:
                headers.append((index, len(match[1]), match[3].strip()))
        return [
            Entry(start, headers[i + 1][0] if i + 1 < len(headers) else len(self.lines),
                  depth, title)
            for i, (start, depth, title) in enumerate(headers)
        ]

    def options(self, keys, start=0, end=None):
        for index in range(start, len(self.lines) if end is None else end):
            match = OPTION.fullmatch(self.lines[index].rstrip("\r\n"))
            if match and match[2].lower() in keys:
                yield index, match

    def global_end(self):
        entries = self.entries()
        return entries[0].start if entries else len(self.lines)

    def values(self, keys):
        return [match[4].strip() for _, match in self.options(keys, end=self.global_end())]

    def set_values(self, keys, values):
        matches = list(self.options(keys, end=self.global_end()))
        for i in reversed(range(len(matches))):
            index, match = matches[i]
            if i < len(values):
                suffix = self.lines[index][len(match[0]):]
                self.lines[index] = "".join(match.groups()[:3]) + values[i] + suffix
            else:
                del self.lines[index]
        if len(values) > len(matches):
            index = self.global_end()
            self.replace(index, index, "".join(
                f"{keys[0]}: {value}{self.eol}" for value in values[len(matches):]
            ))

    def replace(self, start, end, source):
        if source and start and not self.lines[start - 1].endswith(("\r", "\n")):
            self.lines[start - 1] += self.eol
        if source and end < len(self.lines) and not source.endswith(("\r", "\n")):
            source += self.eol
        self.lines[start:end] = source.splitlines(keepends=True)

    def branch_end(self, entry):
        return next((item.start for item in self.entries()
                     if item.start > entry.start and item.depth <= entry.depth),
                    len(self.lines))

    def move(self, entry, direction):
        siblings = []
        for item in self.entries():
            if item.depth < entry.depth:
                if item.start > entry.start:
                    break
                siblings.clear()
            elif item.depth == entry.depth:
                siblings.append(item)
        index = siblings.index(entry)
        neighbor = index + direction
        if not 0 <= neighbor < len(siblings):
            return None
        first, second = sorted((entry, siblings[neighbor]), key=lambda item: item.start)
        end = self.branch_end(second)
        upper = "".join(self.lines[first.start:second.start])
        lower = "".join(self.lines[second.start:end])
        if not lower.endswith(("\n", "\r")):
            lower += self.eol
        self.replace(first.start, end, lower + upper)
        return first.start if direction < 0 else first.start + len(lower.splitlines())

    def validate(self):
        errors = []
        entries = self.entries()
        if not entries:
            return ["Añade al menos una entrada de arranque (/Nombre)."]
        previous_depth = 0
        for index, entry in enumerate(entries):
            number = entry.start + 1
            if not entry.title or entry.depth > previous_depth + 1:
                errors.append(f"Línea {number}: título vacío o nivel de entrada inválido.")
            directory = index + 1 < len(entries) and entries[index + 1].depth > entry.depth
            if not directory and not any(
                match[4].strip() for _, match in
                self.options(("protocol",), entry.start + 1, entry.end)
            ):
                errors.append(f"Línea {number}: falta el protocolo de arranque.")
            previous_depth = entry.depth
        if "\x00" in str(self):
            errors.append("La configuración contiene caracteres nulos.")
        return errors
