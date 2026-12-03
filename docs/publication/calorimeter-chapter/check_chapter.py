#!/usr/bin/env python3
"""Check the chapter contract, local assets and optional pdfLaTeX render log."""
import argparse
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--log', type=Path)
    args = parser.parse_args()
    text = (HERE/'chapters/calorimeter.tex').read_text()
    refs = (HERE/'chapters/calorimeter-references.tex').read_text()
    assert text.count('\\chapter{') == 1
    assert '\\maketitle' not in text and '\\tableofcontents' not in text
    assert not re.search(r'github\.com|DES-\d|ADR-\d|Si.?W|alternative|restored|\bPR\d', text+refs, re.I)
    for path in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', text):
        assert (HERE/path).is_file(), 'Missing figure: '+path
    labels = set(re.findall(r'\\label\{([^}]+)\}', text))
    for label in re.findall(r'\\ref\{([^}]+)\}', text):
        assert label in labels, 'Missing label: '+label
    bibkeys = set(re.findall(r'\\bibitem\{([^}]+)\}', refs))
    assert set(re.findall(r'\\cite\{([^}]+)\}', text)) <= bibkeys
    if args.log:
        log = args.log.read_text(errors='replace')
        bad = re.findall(r'Overfull \\[hv]box|(?:Citation|Reference) .+ undefined|There were undefined references|Missing character:', log)
        assert not bad, '\n'.join(bad)
        result = re.search(r'Output written on .*?\((\d+) pages?[,\s]', log)
        assert result, 'No completed pdfLaTeX PDF page count in log'
        pages = int(result[1])
        assert 1 <= pages <= 20, f'Chapter has {pages} pages; limit is 20'
        print(f'Verified pdfLaTeX chapter render: {pages} pages, resolved references, no overfull boxes.')
    print('Verified chapter scope, public bibliography, figure assets and local references.')


if __name__ == '__main__':
    main()
