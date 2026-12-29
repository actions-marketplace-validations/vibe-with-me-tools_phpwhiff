"""Write rules.blood: the table of rules, the tokens each one looks at, and the call for each.

    php tools/listen.php PHPCS_DIR STANDARD > tools/listen.json
    python3 -I tools/gen_rules.py tools/listen.json tools/calls.txt > src/rules.blood
"""
import json
import sys

CALLS = {
    'PSR12.Properties.ConstantVisibility': 'constant_visibility(f, i, mut r)',
    'PSR12.Functions.NullableTypeDeclaration': 'nullable_type(f, i, mut r)',
    'PSR12.Functions.ReturnTypeDeclaration': 'return_type(f, i, mut r)',
    'PSR12.Operators.OperatorSpacing': 'psr12_operator_spacing(f, i, mut r)',
    'PSR12.Files.ImportStatement': 'import_statement(f, i, mut r)',
    'PSR12.Files.DeclareStatement': 'declare_statement(f, i, mut r)',
    'PSR12.Files.OpenTag': 'open_tag(f, i, mut r)',
    'PSR12.Files.FileHeader': 'file_header(f, i, mut r)',
    'PSR12.ControlStructures.BooleanOperatorPlacement': 'boolean_operators(f, i, p, mut r)',
    'PSR12.ControlStructures.ControlStructureSpacing': 'psr12_control_spacing(f, i, p, mut r)',
    'PSR12.Keywords.ShortFormTypeKeywords': 'short_form_types(f, i, mut r)',
    'PSR12.Classes.ClassInstantiation': 'class_instantiation(f, i, mut r)',
    'PSR12.Classes.ClosingBrace': 'closing_brace(f, i, mut r)',
    'PSR12.Classes.AnonClassDeclaration': 'anon_class(f, i, p, mut r)',
    'PSR12.Classes.OpeningBraceSpace': 'opening_brace_space(f, i, mut r)',
    'PSR12.Namespaces.CompoundNamespaceDepth': 'namespace_depth(f, i, p, mut r)',
    'PSR12.Traits.UseDeclaration': 'trait_use(f, i, mut r)',
    'PSR1.Files.SideEffects': 'side_effects(f, mut r)',
    'PSR1.Classes.ClassDeclaration': 'class_per_file(f, i, mut r)',
    'PSR1.Methods.CamelCapsMethodName': 'camel_caps_method(f, i, mut r)',
    'Generic.PHP.DisallowAlternativePHPTags': 'alternative_php_tags(f, i, mut r)',
    'Generic.PHP.DisallowShortOpenTag': 'short_open_tag(f, i, mut r)',
    'Generic.Files.ByteOrderMark': 'byte_order_mark(f, i, mut r)',
    'Squiz.Classes.ValidClassName': 'valid_class_name(f, i, mut r)',
    'Generic.NamingConventions.UpperCaseConstantName': 'upper_case_constant(f, i, mut r)',
    'Generic.Files.LineEndings': 'line_endings(f, p, mut r)',
    'PSR2.Files.EndFileNewline': 'end_file_newline(f, i, mut r)',
    'PSR2.Files.ClosingTag': 'closing_tag(f, mut r)',
    'Generic.Files.LineLength': 'line_length(f, p, mut r)',
    'Squiz.WhiteSpace.SuperfluousWhitespace': 'superfluous_whitespace(f, i, p, mut r)',
    'Generic.Formatting.DisallowMultipleStatements': 'multiple_statements(f, i, mut r)',
    'Generic.WhiteSpace.ScopeIndent': 'scope_indent(f, i, p, mut r)',
    'Generic.WhiteSpace.DisallowTabIndent': 'tab_indent(f, mut r)',
    'Generic.PHP.LowerCaseKeyword': 'lower_case_keyword(f, i, mut r)',
    'Generic.PHP.LowerCaseConstant': 'lower_case_constant(f, i, mut r)',
    'Generic.PHP.LowerCaseType': 'lower_case_type(f, i, mut r)',
    'PSR2.Classes.ClassDeclaration': 'class_declaration(f, i, p, mut r)',
    'PSR2.Classes.PropertyDeclaration': 'property_declaration(f, i, mut r)',
    'Squiz.Scope.MethodScope': 'method_scope(f, i, mut r)',
    'Squiz.WhiteSpace.ScopeKeywordSpacing': 'scope_keyword_spacing(f, i, mut r)',
    'PSR2.Methods.MethodDeclaration': 'method_declaration(f, i, mut r)',
    'PSR2.Methods.FunctionClosingBrace': 'function_closing_brace(f, i, mut r)',
    'Squiz.Functions.FunctionDeclaration': 'function_declaration(f, i, mut r)',
    'Squiz.Functions.LowercaseFunctionKeywords': 'lower_case_word(f, i, mut r)',
    'Squiz.Functions.FunctionDeclarationArgumentSpacing': 'argument_declaration_spacing(f, i, p, mut r)',
    'PEAR.Functions.ValidDefaultValue': 'valid_default(f, i, mut r)',
    'Squiz.Functions.MultiLineFunctionDeclaration': 'multi_line_declaration(f, i, mut r)',
    'Generic.Functions.FunctionCallArgumentSpacing': 'call_argument_spacing(f, i, mut r)',
    'PSR2.Methods.FunctionCallSignature': 'function_call_signature(f, i, p, mut r)',
    'Squiz.ControlStructures.ControlSignature': 'control_signature(f, i, p, mut r)',
    'Squiz.WhiteSpace.ControlStructureSpacing': 'control_structure_spacing(f, i, mut r)',
    'Squiz.WhiteSpace.ScopeClosingBrace': 'scope_closing_brace(f, i, mut r)',
    'Squiz.ControlStructures.ForEachLoopDeclaration': 'foreach_declaration(f, i, p, mut r)',
    'Squiz.ControlStructures.ForLoopDeclaration': 'for_declaration(f, i, p, mut r)',
    'Squiz.ControlStructures.LowercaseDeclaration': 'lower_case_word(f, i, mut r)',
    'Generic.ControlStructures.InlineControlStructure': 'inline_control_structure(f, i, p, mut r)',
    'PSR2.ControlStructures.ElseIfDeclaration': 'else_if(f, i, mut r)',
    'PSR2.ControlStructures.ControlStructureSpacing': 'psr2_control_spacing(f, i, p, mut r)',
    'PSR2.Namespaces.NamespaceDeclaration': 'namespace_line(f, i, mut r)',
    'PSR2.Namespaces.UseDeclaration': 'use_declaration(f, i, mut r)',
    'PSR2.ControlStructures.SwitchDeclaration': 'switch_declaration(f, i, p, mut r)',
    'Generic.WhiteSpace.IncrementDecrementSpacing': 'increment_spacing(f, i, mut r)',
    'Squiz.WhiteSpace.CastSpacing': 'cast_spacing(f, i, mut r)',
}
# The rest come from a list: the rule, then what to call.
for line in open(sys.argv[2]):
    if line.strip():
        CALLS.update([line.strip().split(' ', 1)])

listen = json.load(open(sys.argv[1]))
missing = [c for c in CALLS if c not in listen]
if missing:
    sys.exit('no tokens known for ' + ', '.join(missing))
names = [c for c in listen if c in CALLS]


def wrap(items, indent):
    out, line = [], indent
    for x in items:
        if len(line) + len(x) + 2 > 118:
            out.append(line.rstrip())
            line = indent
        line += x + ', '
    out.append(line.rstrip())
    return '\n'.join(out)


print('/// The rules: their names, the tokens they look at, and how to call them.')
print('/// Written by tools/gen_rules.py; the names are those of PHP_CodeSniffer.')
print('namespace whiff\n')
print(f'pub const RULE_COUNT: u64 = {len(names)}\n')
print(f'pub const RULE_NAMES: [str; {len(names)}] = [')
print(wrap([f'"{n}"' for n in names], '    '))
print(']\n')
print(f'/// The tokens each rule looks at.\npub const RULE_TOKENS: [[u64; 4]; {len(names)}] = [')
for n in names:
    toks = [t.replace('T_PAAMAYIM_NEKUDOTAYIM', 'T_DOUBLE_COLON') for t in listen[n]]
    toks = [t if t.startswith('T_') else 'T_' + t for t in toks]
    text = '    set_of([' + ', '.join(toks) + ']),'
    if len(text) > 118:
        text = '    set_of([\n' + wrap(toks, '        ') + '\n    ]),'
    print(text)
print(']\n')
print('/// Runs rule `rule` on token `i`. The answer is the token up to which it wants no more calls, or `ON`.')
print('pub fn run_rule(rule: u8, f: File, i: i64, p: Props, mut r: Report) -> i64 {')
print('    match rule {')
for n, name in enumerate(names):
    print(f'        {n} => {CALLS[name]},')
print('        _ => ON,\n    }\n}')
