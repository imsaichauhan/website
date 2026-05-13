<?xml version="1.0" encoding="utf-8"?>
<xsl:stylesheet version="1.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:content="http://purl.org/rss/1.0/modules/content/">

  <xsl:output method="html" encoding="utf-8" doctype-system="about:legacy-compat" indent="yes"/>

  <!-- Format RFC 2822 date to "29 April 2026" -->
  <xsl:template name="formatDate">
    <xsl:param name="pubDate"/>
    <xsl:variable name="dayPart" select="substring-after(substring-before($pubDate, ' '), ', ')"/>
    <xsl:variable name="day" select="substring($dayPart, 1, string-length($dayPart) - string-length(substring-after($dayPart, ' ')))"/>
    <xsl:variable name="monthAbbr" select="substring-before(substring-after($pubDate, concat($day, ' ')), ' ')"/>
    <xsl:variable name="year" select="substring-before(substring-after($pubDate, concat($monthAbbr, ' ')), ' ')"/>
    
    <xsl:choose>
      <xsl:when test="$monthAbbr = 'Jan'">January</xsl:when>
      <xsl:when test="$monthAbbr = 'Feb'">February</xsl:when>
      <xsl:when test="$monthAbbr = 'Mar'">March</xsl:when>
      <xsl:when test="$monthAbbr = 'Apr'">April</xsl:when>
      <xsl:when test="$monthAbbr = 'May'">May</xsl:when>
      <xsl:when test="$monthAbbr = 'Jun'">June</xsl:when>
      <xsl:when test="$monthAbbr = 'Jul'">July</xsl:when>
      <xsl:when test="$monthAbbr = 'Aug'">August</xsl:when>
      <xsl:when test="$monthAbbr = 'Sep'">September</xsl:when>
      <xsl:when test="$monthAbbr = 'Oct'">October</xsl:when>
      <xsl:when test="$monthAbbr = 'Nov'">November</xsl:when>
      <xsl:when test="$monthAbbr = 'Dec'">December</xsl:when>
      <xsl:otherwise><xsl:value-of select="$monthAbbr"/></xsl:otherwise>
    </xsl:choose>
    <xsl:text> </xsl:text>
    <xsl:value-of select="$day"/>
    <xsl:text> </xsl:text>
    <xsl:value-of select="$year"/>
  </xsl:template>

  <xsl:template match="/rss/channel">
    <html lang="en">
    <head>
      <meta charset="utf-8"/>
      <title>RSS Feed · <xsl:value-of select="title"/></title>
      <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
      <link rel="stylesheet" href="/_assets/css/fonts.css"/>
      <link rel="apple-touch-icon" sizes="180x180" href="/_assets/favicon/apple-touch-icon.png"/>
      <link rel="icon" type="image/png" sizes="32x32" href="/_assets/favicon/favicon-32x32.png"/>
      <link rel="icon" type="image/png" sizes="16x16" href="/_assets/favicon/favicon-16x16.png"/>
      <link rel="icon" type="image/x-icon" href="/_assets/favicon/favicon.ico"/>
      <link rel="manifest" href="/_assets/favicon/site.webmanifest"/>
      <style>
        :root {
          --bg: #f5f1eb;
          --text: #1a1a1a;
          --muted: #666;
          --border: #d4cfc4;
          --link: #1a1a1a;
          --accent: #f4d06f;
        }
        @media (prefers-color-scheme: dark) {
          :root {
            --bg: #2a2520;
            --text: #d4cfc4;
            --muted: rgba(212,207,196,0.6);
            --border: rgba(212,207,196,0.15);
            --link: #d4cfc4;
            --accent: #f4d06f;
          }
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          font-family: 'Gelasio', Georgia, serif;
          background-color: var(--bg);
          color: var(--text);
          max-width: 720px;
          margin: 0 auto;
          padding: 4rem 1.5rem 3rem;
          -webkit-font-smoothing: antialiased;
          display: flex;
          flex-direction: column;
          min-height: 100vh;
        }
        main { flex: 1; }
        .rss-badge {
          display: inline-block;
          width: 14px;
          height: 14px;
          fill: #f26522;
          vertical-align: middle;
          margin-left: 0.3rem;
        }
        h1 {
          font-size: 2.2rem;
          font-weight: 400;
          letter-spacing: -0.02em;
          margin-bottom: 1rem;
          display: flex;
          align-items: baseline;
        }
        .intro {
          font-size: 1.1rem;
          color: var(--muted);
          line-height: 1.6;
          margin-bottom: 2.5rem;
          padding-bottom: 1.5rem;
          border-bottom: 1px solid var(--border);
        }
        .feed-url-box {
          margin-bottom: 1.5rem;
        }
        .feed-url-label {
          font-family: 'IBM Plex Mono', monospace;
          font-size: 0.75rem;
          color: var(--muted);
          margin-bottom: 0.5rem;
          display: block;
        }
        .feed-url {
          display: block;
          width: 100%;
          padding: 0.75rem 1rem;
          background: var(--bg);
          border: 1px solid var(--border);
          color: var(--text);
          font-family: 'IBM Plex Mono', monospace;
          font-size: clamp(0.68rem, 1.9vw, 0.85rem);
          line-height: 1.45;
          word-break: break-all;
          overflow-wrap: anywhere;
          white-space: pre-wrap;
          cursor: pointer;
          outline: none;
          border-radius: 0;
          transition: border-color 0.2s;
          resize: none;
          min-height: 3.1rem;
        }
        .feed-url:focus {
          border-color: var(--text);
        }
        .btn-copy {
          display: inline-block;
          font-family: 'IBM Plex Mono', monospace;
          font-size: 0.75rem;
          font-weight: 500;
          color: var(--link);
          background: none;
          border: 1px solid var(--border);
          padding: 0.4rem 1rem;
          margin-top: 0.5rem;
          cursor: pointer;
          transition: background-color 0.2s, color 0.2s;
        }
        .btn-copy:hover {
          background-color: var(--text);
          color: var(--bg);
          border-color: var(--text);
        }
        .copied-feedback {
          display: inline-block;
          margin-left: 0.5rem;
          font-family: 'IBM Plex Mono', monospace;
          font-size: 0.7rem;
          color: var(--muted);
          transition: opacity 0.3s;
          opacity: 0;
        }
        .copied-feedback.visible {
          opacity: 1;
        }
        .links {
          margin-top: 2rem;
          padding-top: 1.5rem;
          border-top: 1px solid var(--border);
          display: flex;
          gap: 2rem;
          flex-wrap: wrap;
        }
        .links a {
          font-family: 'IBM Plex Mono', monospace;
          font-size: 0.75rem;
          color: var(--muted);
          text-decoration: none;
          border-bottom: 1px solid transparent;
          transition: border-bottom 0.2s, color 0.2s;
        }
        .links a:hover {
          color: var(--link);
          border-bottom: 1px solid currentColor;
        }
        footer {
          margin-top: 2rem;
          padding-top: 1.5rem;
          border-top: 1px solid var(--border);
          text-align: right;
          font-family: 'IBM Plex Mono', monospace;
          font-size: 0.65rem;
          color: var(--muted);
        }
        @media (max-width: 480px) {
          body { padding: 2rem 1rem 2rem; }
          h1 { font-size: 1.8rem; flex-direction: column; gap: 0.2rem; }
          .feed-url {
            font-size: clamp(0.56rem, 2.8vw, 0.74rem);
          }
          .links { flex-direction: column; gap: 0.5rem; }
          footer { text-align: left; }
        }
      </style>
    </head>
    <body>
      <main>
        <h1>
          <xsl:value-of select="title"/>
          <svg class="rss-badge" viewBox="0 0 8 8" aria-hidden="true"><circle cx="2" cy="6" r="1.5"/><path d="M1 4a3 3 0 0 1 3 3" fill="none" stroke="currentColor" stroke-width="1"/><path d="M1 1.5a5.5 5.5 0 0 1 5.5 5.5" fill="none" stroke="currentColor" stroke-width="1"/></svg>
        </h1>
        <p class="intro">
          This is an RSS feed. Subscribe by copying the URL below into your favourite feed reader.
        </p>

        <div class="feed-url-box">
          <span class="feed-url-label">Feed URL</span>
          <textarea class="feed-url" id="feedUrl" readonly="readonly" rows="2" onclick="this.select()"><xsl:value-of select="concat(/rss/channel/link, '/rss.xml')"/></textarea>
          <button class="btn-copy" onclick="copyFeedUrl()">Copy</button>
          <span class="copied-feedback" id="copiedFeedback">Copied</span>
        </div>

        <div class="links">
          <a>
            <xsl:attribute name="href"><xsl:value-of select="link"/></xsl:attribute>
            Visit Website
          </a>
          <a href="https://aboutfeeds.com" target="_blank" rel="noopener">What is RSS?</a>
        </div>
      </main>

      <footer>
        <xsl:text>Built </xsl:text>
        <xsl:call-template name="formatDate">
          <xsl:with-param name="pubDate" select="lastBuildDate"/>
        </xsl:call-template>
      </footer>

      <script>
        function copyFeedUrl() {
          var input = document.getElementById('feedUrl');
          var feedback = document.getElementById('copiedFeedback');
          input.select();
          try {
            navigator.clipboard.writeText(input.value).then(function() {
              feedback.classList.add('visible');
              setTimeout(function(){ feedback.classList.remove('visible'); }, 2000);
            }, function() {
              document.execCommand('copy');
              feedback.classList.add('visible');
              setTimeout(function(){ feedback.classList.remove('visible'); }, 2000);
            });
          } catch(e) {
            document.execCommand('copy');
            feedback.classList.add('visible');
            setTimeout(function(){ feedback.classList.remove('visible'); }, 2000);
          }
        }
      </script>
    </body>
    </html>
  </xsl:template>
</xsl:stylesheet>