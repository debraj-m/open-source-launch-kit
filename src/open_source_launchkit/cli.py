import argparse
from pathlib import Path

REQUIRED = ['README.md','LICENSE','CONTRIBUTING.md','SECURITY.md','.github/workflows/ci.yml']

def audit(path):
    root = Path(path)
    return {'missing': [rel for rel in REQUIRED if not (root/rel).exists()]}

def init(path):
    root = Path(path)
    root.mkdir(parents=True, exist_ok=True)
    templates = {
        'README.md': f'# {root.name}\n\nDescribe what this project does.\n',
        'LICENSE': 'MIT License\n',
        'CONTRIBUTING.md': '# Contributing\n\nThanks for helping.\n',
        'SECURITY.md': '# Security\n\nDo not report secrets publicly.\n',
        '.github/workflows/ci.yml': 'name: CI\non: [push, pull_request]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n',
    }
    for rel, content in templates.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            p.write_text(content, encoding='utf-8')
    return audit(root)

def main():
    parser = argparse.ArgumentParser(description='Audit or create open-source repo basics.')
    sub = parser.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('audit'); a.add_argument('path', nargs='?', default='.')
    i = sub.add_parser('init'); i.add_argument('path')
    args = parser.parse_args()
    result = audit(args.path) if args.cmd == 'audit' else init(args.path)
    print('missing:', ', '.join(result['missing']) or 'none')

if __name__ == '__main__':
    main()
