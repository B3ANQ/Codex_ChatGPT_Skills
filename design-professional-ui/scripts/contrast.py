#!/usr/bin/env python3
"""Check WCAG contrast for one opaque sRGB hex pair, not an interface's accessibility."""
import argparse
import json
import re


def rgb(hex_color):
    value = hex_color.removeprefix('#')
    if not re.fullmatch(r'(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})', value):
        raise ValueError('Use opaque #RGB or #RRGGBB colors. Composite alpha/gradients/images separately.')
    if len(value) == 3:
        value = ''.join(char * 2 for char in value)
    return [int(value[index:index + 2], 16) / 255 for index in (0, 2, 4)]


def luminance(color):
    linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4 for channel in rgb(color)]
    return sum(channel * coefficient for channel, coefficient in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(foreground, background):
    values = sorted((luminance(foreground), luminance(background)))
    return (values[1] + 0.05) / (values[0] + 0.05)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('foreground')
    parser.add_argument('background')
    parser.add_argument('--kind', choices=('text', 'large-text', 'non-text'), default='text')
    parser.add_argument('--level', choices=('AA', 'AAA'), default='AA')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    if args.kind == 'non-text' and args.level == 'AAA':
        parser.error('Non-text contrast is checked against AA criterion 1.4.11, not a separate AAA threshold.')
    try:
        ratio = contrast(args.foreground, args.background)
    except ValueError as error:
        parser.error(str(error))
    if args.kind == 'non-text':
        required, criterion = 3.0, '1.4.11'
    elif args.level == 'AAA':
        required, criterion = (4.5 if args.kind == 'large-text' else 7.0), '1.4.6'
    else:
        required, criterion = (3.0 if args.kind == 'large-text' else 4.5), '1.4.3'
    passed = ratio >= required  # Compare raw values, never rounded display values.
    result = {
        'foreground': args.foreground, 'background': args.background,
        'contrast_ratio': ratio, 'required_ratio': required, 'pair_passes_threshold': passed,
        'kind': args.kind, 'level': args.level, 'criterion': 'WCAG 2.2 ' + criterion,
        'scope': 'Opaque solid sRGB color pair only; not a page or conformance assessment.',
        'limitations': 'Caller must verify rendered colors, font size/weight for large text, applicable states and criterion exceptions.',
        'source': 'https://www.w3.org/TR/WCAG22/'
    }
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(('PASS' if passed else 'FAIL') + ': ' + format(ratio, '.6f') + ':1; required ' + str(required) + ':1 (' + result['criterion'] + ').')
        print(result['scope'])
        print(result['limitations'])
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
