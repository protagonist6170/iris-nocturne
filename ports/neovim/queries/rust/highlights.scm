; extends

([
  (struct_item name: (type_identifier) @iris_nocturne.type.declaration)
  (enum_item name: (type_identifier) @iris_nocturne.type.declaration)
  (trait_item name: (type_identifier) @iris_nocturne.type.declaration)
  (type_item name: (type_identifier) @iris_nocturne.type.declaration)
] (#iris-nocturne?) (#set! priority 110))

([
  (function_item name: (identifier) @iris_nocturne.function.reference)
  (function_signature_item name: (identifier) @iris_nocturne.function.reference)
  (field_declaration name: (field_identifier) @iris_nocturne.field.reference)
  (const_item name: (identifier) @iris_nocturne.member.declaration)
  (static_item name: (identifier) @iris_nocturne.member.declaration)
  (enum_variant name: (identifier) @iris_nocturne.member.declaration)
  (parameter pattern: (identifier) @iris_nocturne.parameter.reference)
  (let_declaration pattern: (identifier) @iris_nocturne.variable.reference)
] (#iris-nocturne?) (#set! priority 110))
