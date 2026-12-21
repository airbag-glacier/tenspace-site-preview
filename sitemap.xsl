<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:s="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<xsl:output method="html" encoding="UTF-8" indent="yes"/>
<xsl:template match="/">
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/><meta name="robots" content="noindex,nofollow"/><title>TENSPACE · Sitemap</title>
<style>body{font-family:Arial,Helvetica,sans-serif;color:#20284F;margin:0;background:#EEF1F6}main{max-width:900px;margin:0 auto;padding:40px 24px}h1{margin:0 0 6px;font-size:30px}p{color:#4A5266;margin:0 0 24px}ul{list-style:none;margin:0;padding:0;background:#fff;border:1px solid #C9D0DC;border-radius:10px}li{border-top:1px solid #C9D0DC;padding:14px 18px;display:flex;justify-content:space-between;gap:16px}li:first-child{border-top:0}a{color:#20284F;font-weight:600}span{color:#4A5266;font-size:14px}</style></head>
<body><main><h1>TENSPACE · Sitemap</h1><p>Homepage in <xsl:value-of select="count(s:urlset/s:url)"/> languages.</p><ul>
<xsl:for-each select="s:urlset/s:url">
<xsl:variable name="path" select="substring-after(s:loc,'/tenspace/')"/>
<xsl:variable name="hl" select="xhtml:link[@href=current()/s:loc][1]/@hreflang"/>
<li><a href="./{$path}"><xsl:choose><xsl:when test="$path=''">/</xsl:when><xsl:otherwise>/<xsl:value-of select="$path"/></xsl:otherwise></xsl:choose></a><span><xsl:value-of select="$hl"/> · <xsl:value-of select="s:lastmod"/></span></li>
</xsl:for-each></ul></main></body></html>
</xsl:template>
</xsl:stylesheet>
