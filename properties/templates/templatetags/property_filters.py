import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter(name='format_desc')
def format_desc(value):
    if not value:
        return ""
    text = escape(value)
    # Force line breaks before bold headings, numbered items, and --- dividers
    text = re.sub(r'\s*(\*\*(?:\d+\.|Key Highlights:|اہم خصوصیات).*?\*\*)', r'\n\1', text)
    text = re.sub(r'\s*(---)\s*', r'\n\1\n', text)
    # Convert **text** to bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

    lines = text.splitlines()
    html_lines = []
    for line in lines:
        if any('\u0600' <= ch <= '\u06FF' for ch in line):
            html_lines.append(f'<div dir="rtl" class="text-end urdu-line">{line}</div>')
        elif line.strip() == '---':
            html_lines.append('<hr class="my-3">')
        elif line.strip() == '':
            html_lines.append('<br>')
        else:
            html_lines.append(f'<div class="mb-2">{line}</div>')
    return mark_safe(''.join(html_lines))
