"""Make an HTML page readable in any viewer: declare UTF-8 first and write every non-ASCII character as an escape
(an HTML entity in markup, a \\uXXXX escape inside <script> and <style>).
Usage: python3 ascii_safe.py page.html [more.html ...]   (rewrites the files in place)"""
import re, sys


def esc_html(t):
    return ''.join(c if ord(c) < 128 else f'&#x{ord(c):x};' for c in t)


def esc_js(t):
    out = []
    for c in t:
        o = ord(c)
        if o < 128:
            out.append(c)
        elif o < 0x10000:
            out.append(f'\\u{o:04x}')
        else:
            o -= 0x10000
            out.append(f'\\u{0xD800 + (o >> 10):04x}\\u{0xDC00 + (o & 0x3FF):04x}')
    return ''.join(out)


def ascii_safe(h):
    out, pos = [], 0
    for m in re.finditer(r'(<(?:script|style)\b[^>]*>)(.*?)(</(?:script|style)>)', h, re.S | re.I):
        out.append(esc_html(h[pos:m.start()]))
        out.append(m.group(1) + esc_js(m.group(2)) + m.group(3))
        pos = m.end()
    out.append(esc_html(h[pos:]))
    h = ''.join(out)
    if not h.lstrip().lower().startswith('<meta charset'):
        h = '<meta charset="utf-8">\n' + h
    return h


if __name__ == '__main__':
    for path in sys.argv[1:]:
        t = ascii_safe(open(path, encoding='utf-8').read())
        assert all(ord(c) < 128 for c in t), path
        open(path, 'w', encoding='utf-8').write(t)
        print('ascii-safe:', path)
