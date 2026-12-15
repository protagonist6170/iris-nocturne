; extends

((class_definition name: (identifier) @iris_nocturne.type.declaration)
  (#iris-nocturne?) (#set! priority 110))

((type_alias_statement left: (type (identifier) @iris_nocturne.type.declaration))
  (#iris-nocturne?) (#set! priority 110))

((function_definition name: (identifier) @iris_nocturne.function.reference)
  (#iris-nocturne?) (#set! priority 110))

((parameters (identifier) @iris_nocturne.parameter.reference)
  (#iris-nocturne?) (#set! priority 110))

((typed_parameter (identifier) @iris_nocturne.parameter.reference)
  (#iris-nocturne?) (#set! priority 110))

((default_parameter name: (identifier) @iris_nocturne.parameter.reference)
  (#iris-nocturne?) (#set! priority 110))

((typed_default_parameter name: (identifier) @iris_nocturne.parameter.reference)
  (#iris-nocturne?) (#set! priority 110))

((assignment left: (identifier) @iris_nocturne.variable.reference type: (type))
  (#iris-nocturne?) (#set! priority 110))

; Python assignment can rebind; do not assume every left-hand side declares a symbol.
((none) @iris_nocturne.literal
  (#iris-nocturne?) (#set! priority 110))

; Preserve builtin variables even in parameter declarations.
((identifier) @variable.builtin
  (#any-of? @variable.builtin "self" "cls")
  (#iris-nocturne?) (#set! priority 120))
