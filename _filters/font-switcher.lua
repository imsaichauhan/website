-- font-switcher.lua
-- Reads `self-hosted-fonts` metadata (true/false).
-- If true, injects a link to self-hosted fonts.css.
-- If false, injects the original Google Fonts link.

local GOOGLE_LINK = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;500;700&family=Gelasio:wght@400;700&display=swap" rel="stylesheet">'
local SELF_HOSTED_LINK = '<link rel="stylesheet" href="/_assets/css/fonts.css">'

function Meta(meta)
  local use_self = tostring(meta['self-hosted-fonts']):lower() == 'true'
  local link_html = use_self and SELF_HOSTED_LINK or GOOGLE_LINK

  quarto.doc.include_text('in-header', link_html)

  meta['self-hosted-fonts'] = nil
  return meta
end