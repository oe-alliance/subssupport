#!/usr/bin/env python3
# Prints the translatable attributes (title, text, description) of the given xml files as pot entries
from sys import argv
from xml.etree.ElementTree import parse

strings = set()
for fileName in argv[1:]:
    for element in parse(fileName).iter():
        strings.update(x for x in (element.get("title"), element.get("text"), element.get("description")) if x and x.replace("%s", "").strip())  # skip pure placeholders like "%s"
for text in sorted(strings):
    text = text.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n")
    flag = "#, python-format\n" if "%s" in text else ""
    print("\n%smsgid \"%s\"\nmsgstr \"\"" % (flag, text))
