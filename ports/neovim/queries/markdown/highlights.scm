; extends

([
  (block_quote_marker)
  (block_continuation)
] @markup.quote
  (#iris-nocturne?)
  (#match? @markup.quote ">")
  (#set! priority 110))
