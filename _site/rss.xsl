<?xml version="1.0" encoding="utf-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
                xmlns:atom="http://www.w3.org/2005/Atom"
                xmlns:dc="http://purl.org/dc/elements/1.1/"
                xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <xsl:output method="html" encoding="utf-8" doctype-system="about:legacy-compat"/>

  <xsl:template match="/rss/channel">
    <html>
      <head>
        <meta charset="utf-8"/>
        <title><xsl:value-of select="title"/> – RSS Feed</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
        <link rel="preconnect" href="https://fonts.googleapis.com"/>
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin=""/>
        <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;500;700&amp;family=Gelasio:wght@400;700&amp;display=swap" rel="stylesheet"/>
        <style>
          :root {
            --bg: #f5f1eb;
            --text: #1a1a1a;
            --muted: #666;
            --border: #e0e0e0;
            --link: #1a1a1a;
          }
          @media (prefers-color-scheme: dark) {
            :root {
              --bg: #2a2520;
              --text: #d4cfc4;
              --muted: rgba(212,207,196,0.6);
              --border: rgba(212,207,196,0.15);
              --link: #d4cfc4;
            }
          }
          * { box-sizing: border-box; }
          body {
            font-family: 'Gelasio', Georgia, serif;
            background-color: var(--bg);
            color: var(--text);
            max-width: 720px;
            margin: 0 auto;
            padding: 4rem 1.5rem 3rem;
            -webkit-font-smoothing: antialiased;
          }
          h1 {
            font-size: 2.2rem;
            font-weight: 400;
            letter-spacing: -0.02em;
            margin: 0 0 0.4rem;
          }
          .channel-desc {
            font-size: 1.1rem;
            color: var(--muted);
            margin: 0 0 2.5rem;
            padding-bottom: 1.5rem;
            border-bottom: 1px solid var(--border);
            line-height: 1.6;
          }
          .subscribe-hint {
            font-family: 'IBM Plex Mono', monospace;
            font-size: 0.75rem;
            color: var(--muted);
            margin-bottom: 2.5rem;
            padding: 1rem;
            border: 1px solid var(--border);
            border-radius: 4px;
            line-height: 1.6;
          }
          .subscribe-hint a {
            color: var(--link);
            font-weight: 500;
          }
          .item {
            margin-bottom: 2.5rem;
            padding-bottom: 2rem;
            border-bottom: 1px solid var(--border);
          }
          .item:last-child {
            border-bottom: none;
          }
          .item-header {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 0.3rem;
          }
          .item h2 {
            font-size: 1.15rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.4;
          }
          .item h2 a {
            color: var(--link);
            text-decoration: none;
            border-bottom: 1px solid transparent;
            transition: border-bottom 0.2s;
          }
          .item h2 a:hover {
            border-bottom: 1px solid currentColor;
          }
          .item .category {
            font-family: 'IBM Plex Mono', monospace;
            font-size: 0.7rem;
            font-weight: 300;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--muted);
            white-space: nowrap;
          }
          .item .date {
            font-family: 'IBM Plex Mono', monospace;
            font-size: 0.75rem;
            color: var(--muted);
            margin-bottom: 0.6rem;
          }
          .item .desc {
            font-size: 0.95rem;
            color: var(--text);
            opacity: 0.85;
            line-height: 1.65;
            margin: 0;
          }
          .footer {
            margin-top: 2rem;
            text-align: center;
            font-family: 'IBM Plex Mono', monospace;
            font-size: 0.75rem;
            color: var(--muted);
          }
          .footer a {
            color: var(--link);
            text-decoration: underline;
          }
          @media (max-width: 480px) {
            body { padding: 2rem 1rem 2rem; }
            h1 { font-size: 1.8rem; }
            .item-header { flex-direction: column; gap: 0.15rem; }
          }
        </style>
      </head>
      <body>
        <h1><xsl:value-of select="title"/></h1>
        <p class="channel-desc"><xsl:value-of select="description"/></p>

        <div class="subscribe-hint">
          This is an RSS feed. Copy the URL and paste it into your favourite <a href="https://aboutfeeds.com">feed reader</a> to subscribe.
        </div>

        <xsl:for-each select="item">
          <div class="item">
            <div class="item-header">
              <h2>
                <a>
                  <xsl:attribute name="href">
                    <xsl:value-of select="link"/>
                  </xsl:attribute>
                  <xsl:value-of select="title"/>
                </a>
              </h2>
              <xsl:if test="category">
                <span class="category"><xsl:value-of select="category"/></span>
              </xsl:if>
            </div>
            <div class="date">
              <xsl:value-of select="pubDate"/>
            </div>
            <div class="desc">
              <xsl:value-of select="description"/>
            </div>
          </div>
        </xsl:for-each>

        <div class="footer">
          This is an RSS feed. <a href="{link}">Visit the website</a>.
        </div>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>