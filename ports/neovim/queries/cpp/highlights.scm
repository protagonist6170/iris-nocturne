; extends

([
  (class_specifier name: (type_identifier) @iris_nocturne.type.declaration)
  (struct_specifier name: (type_identifier) @iris_nocturne.type.declaration)
  (union_specifier name: (type_identifier) @iris_nocturne.type.declaration)
  (enum_specifier name: (type_identifier) @iris_nocturne.type.declaration)
  (alias_declaration name: (type_identifier) @iris_nocturne.type.declaration)
  (type_definition declarator: (type_identifier) @iris_nocturne.type.declaration)
] (#iris-nocturne?) (#set! priority 110))

([
  (function_declarator declarator: (identifier) @iris_nocturne.function.reference)
  (function_declarator declarator: (field_identifier) @iris_nocturne.function.reference)
  (function_declarator declarator: (qualified_identifier name: (identifier) @iris_nocturne.function.reference))
  (parameter_declaration declarator: (identifier) @iris_nocturne.parameter.reference)
  (optional_parameter_declaration declarator: (identifier) @iris_nocturne.parameter.reference)
  (field_declaration declarator: (field_identifier) @iris_nocturne.field.reference)
  (declaration declarator: (identifier) @iris_nocturne.variable.reference)
  (init_declarator declarator: (identifier) @iris_nocturne.variable.reference)
  (enumerator name: (identifier) @iris_nocturne.member.declaration)
] (#iris-nocturne?) (#set! priority 110))

((null) @iris_nocturne.literal
  (#iris-nocturne?) (#set! priority 110))
