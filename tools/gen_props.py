"""Write props.blood: the settings of the rules, from tools/props.txt.

    python3 -I tools/gen_props.py tools/props.txt > src/props.blood

Each line is: field, type, default, rule, property. A `map` holds a property that many rules have.
"""
import sys

rows = [l.split(' ', 4) for l in open(sys.argv[1]).read().split('\n') if l]
KIND = {'int': 'i64', 'bool': 'bool', 'str': 'str', 'list': 'Vec<str>', 'tokens': '[u64; 4]', 'map': 'Vec<(str, Vec<str>)>'}


def start(kind, value):
    if value == '-':
        return {'str': '""', 'list': '[]', 'tokens': 'S_NONE', 'map': '[]'}[kind]
    if kind == 'str':
        return f'r"{value}"'
    if kind == 'list':
        return '[' + ', '.join(f'"{v}"' for v in value.split(',')) + ']'
    return value


READ = {'int': 'number(v)', 'bool': 'is_true(v)', 'str': 'v', 'list': 'items.clone()'}
print('/// The settings of the rules. Each starts at the value the original gives it; a ruleset may change it.')
print('/// Written by tools/gen_props.py from tools/props.txt.')
print('namespace whiff\n\npub struct Props {')
for field, kind, value, rule, prop in rows:
    print(f'    /// {rule}.{prop}\n    pub {field}: {KIND[kind]} = {start(kind, value)}')
print('}\n')
print('/// Changes a setting of a rule; false when this program has no such setting.')
print('pub fn Props.set(mut p: Props, rule: str, name: str, text: str, items: Vec<str>) -> bool {')
print('    let v = text.trim().clone()\n    match "$rule.$name" {')
for field, kind, value, rule, prop in rows:
    if kind == 'map':
        continue
    if kind == 'tokens':
        print(f'        "{rule}.{prop}" => {{')
        print(f'            p.{field} = S_NONE')
        print(f'            for i in items {{ if token_kind(i) is .Some(k) {{ p.{field} = both(p.{field}, set_of([k])) }} }}')
        print('        },')
    else:
        print(f'        "{rule}.{prop}" => {{ p.{field} = {READ[kind]} }},')
print('        _ => match name {')
for field, kind, value, rule, prop in rows:
    if kind == 'map':
        print(f'            "{prop}" => p.{field}.push((rule.clone(), if items.len() > 0 {{ items.clone() }} else {{ [v] }})),')
print('            _ => return false,\n        },\n    }\n    true\n}\n')
print("""/// What a ruleset gave rule `rule` for a setting that many rules have.
pub fn shared_setting(list: [(str, Vec<str>)], rule: str) -> Vec<str> {
    let out: Vec<str> = []
    for (name, items) in list { if name == rule { out = items.clone() } }
    out
}""")
