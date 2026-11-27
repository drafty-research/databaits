import argparse, json

if __name__ == '__main__':
    # python3 test_args.py --json '{"University": ["Brown University", "Harvard University"]}'
    # python3 test_args.py --json '{"tuple": [0,1]}'
    parser = argparse.ArgumentParser(description='Create DataBaits from a CSV')
    parser.add_argument('--json', default='',
                        help='Either a URL or location on your filesystem for a CSV file to analyze.')
    args = parser.parse_args()
    fields = json.loads(args.json)

    print(fields)
