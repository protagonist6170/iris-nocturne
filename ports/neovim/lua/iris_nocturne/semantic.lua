local M = {}

local families = {
  type = "type",
  class = "type",
  struct = "type",
  enum = "type",
  interface = "type",
  typeParameter = "type",
  ["function"] = "function",
  method = "function",
  variable = "variable",
  parameter = "parameter",
  property = "field",
  namespace = "namespace",
  enumMember = "member",
}

local roles = {
  type_declaration = "IrisNocturneTypeDeclaration",
  type_reference = "IrisNocturneTypeReference",
  member_declaration = "IrisNocturneMemberDeclaration",
  member_reference = "IrisNocturneMemberReference",
  function_reference = "IrisNocturneFunctionReference",
  variable_reference = "IrisNocturneVariableReference",
  parameter_reference = "IrisNocturneParameterReference",
  field_reference = "IrisNocturneFieldReference",
  namespace_reference = "IrisNocturneNamespaceReference",
  builtin_variable = "IrisNocturneBuiltinVariable",
  builtin_type = "IrisNocturneBuiltinType",
}

-- Builtin language symbols refine the category; library origin does not.
function M.role(token)
  local modifiers = token.modifiers or {}
  if token.type == "selfKeyword" or token.type == "selfParameter"
      or token.type == "clsParameter" then
    return "builtin_variable"
  end
  local family = families[token.type]
  if modifiers.builtin then
    if family == "variable" or family == "parameter" then
      return "builtin_variable"
    elseif family == "type" then
      return "builtin_type"
    end
  end
  if not family then
    return nil
  end
  local variant = "reference"
  if (family == "type" or family == "member")
      and (modifiers.declaration or modifiers.definition) then
    variant = "declaration"
  end
  return family .. "_" .. variant
end

function M.active()
  return vim.g.colors_name == "iris-nocturne"
end

-- Called after the core groups so UI compatibility roles stay independent.
function M.highlights(colors)
  vim.api.nvim_set_hl(0, "@iris_nocturne.literal", { link = "Boolean" })
  for role, group in pairs(roles) do
    vim.api.nvim_set_hl(0, group, { fg = colors[role] })
    vim.api.nvim_set_hl(0, group .. "Deprecated", {
      fg = colors[role],
      strikethrough = true,
    })
    vim.api.nvim_set_hl(0, "@iris_nocturne." .. role:gsub("_", "."), {
      link = group,
    })
  end
end

-- Query predicates keep declaration captures inactive in other themes.
local registered = false
function M.setup()
  if registered then
    return
  end
  vim.treesitter.query.add_predicate(
    "iris-nocturne?",
    M.active,
    { force = true }
  )
  local group =
    vim.api.nvim_create_augroup("IrisNocturneSemantic", { clear = true })
  vim.api.nvim_create_autocmd("LspTokenUpdate", {
    group = group,
    callback = function(event)
      if not M.active() then
        return
      end
      local token = event.data.token
      local role = M.role(token)
      if role then
        -- Keep deprecated styling even when declaration and library flags overlap.
        local name = roles[role]
        if token.modifiers and token.modifiers.deprecated then
          name = name .. "Deprecated"
        end
        vim.lsp.semantic_tokens.highlight_token(
          token,
          event.buf,
          event.data.client_id,
          name
        )
      end
    end,
  })
  vim.api.nvim_create_autocmd("ColorSchemePre", {
    group = group,
    callback = function()
      -- Our token marks live in the LSP engine's namespace and expire with it.
      -- Refresh both when leaving and reloading this theme, including hidden buffers.
      if M.active() then
        vim.lsp.semantic_tokens.force_refresh()
      end
    end,
  })
  vim.api.nvim_create_autocmd("ColorScheme", {
    group = group,
    callback = function()
      -- Re-evaluate theme-gated query predicates and already received tokens.
      if M.active() then
        vim.lsp.semantic_tokens.force_refresh()
        vim.cmd.redraw()
      end
    end,
  })
  registered = true
end

return M
