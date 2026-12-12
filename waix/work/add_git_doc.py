import os
import sys

api_file = os.path.expanduser('~/waix/bin/waix-api.py')
doc_file = os.path.expanduser('~/waix/work/git_doc_line.txt')

if not os.path.exists(doc_file):
    print('Error: no existe git_doc_line.txt', file=sys.stderr)
    sys.exit(1)

with open(doc_file, 'r', encoding='utf-8') as f:
    doc_line = f.read().strip()

with open(api_file, 'r', encoding='utf-8') as f:
    content = f.read()

if '- git: tras cada cambio' in content:
    print('ALREADY_PRESENT')
else:
    lines = content.splitlines(keepends=True)
    new_lines = []
    inserted = False
    for line in lines:
        new_lines.append(line)
        if line.strip().startswith('- google: herramientas Google') and not inserted:
            new_lines.append(doc_line + '\n')
            inserted = True
    if inserted:
        with open(api_file, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        print('INSERTED')
    else:
        print('ERROR_NOT_FOUND', file=sys.stderr)
        sys.exit(1)
