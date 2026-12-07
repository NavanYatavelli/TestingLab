import argparse
from pathlib import Path
from .graph import build_graph


def main():
    parser = argparse.ArgumentParser(description='LangGraph autonomous test workflow')
    parser.add_argument('--requirement', default='Cart totals and percentage discounts should be correct')
    parser.add_argument('--output', default='test_report.md')
    args = parser.parse_args()
    result = build_graph().invoke({'requirement': args.requirement})
    destination = Path(args.output)
    destination.write_text(result['report'] + '\n', encoding='utf-8')
    print(result['report'])
    print(f'\nSaved report: {destination.resolve()}')

if __name__ == '__main__':
    main()
