#!/usr/bin/env sh
set -eu

SRC="lineage/chauhan_lineage.pdf"
DST_DIR="_site/lineage"

if [ -f "$SRC" ]; then
  mkdir -p "$DST_DIR"
  cp -a "$SRC" "$DST_DIR/chauhan_lineage.pdf"
  # Create a minimal index.html that embeds the PDF so the directory URL
  # displays the PDF without other site chrome.
  cat > "$DST_DIR/index.html" <<'HTML'
<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Lineage PDF</title>
    <style>html,body{height:100%;margin:0}object{width:100%;height:100%;border:none}</style>
  </head>
  <body>
    <object data="./chauhan_lineage.pdf" type="application/pdf">
      <p>Download the PDF: <a href="./chauhan_lineage.pdf">chauhan_lineage.pdf</a></p>
    </object>
  </body>
</html>
HTML

  echo "Copied $SRC to $DST_DIR/ and created index.html"
else
  echo "Source $SRC not found; skipping" >&2
fi

exit 0
