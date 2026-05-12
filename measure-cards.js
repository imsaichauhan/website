#!/usr/bin/env node

/**
 * Measure bookmark card dimensions on desktop and mobile viewports
 * Usage: node measure-cards.js
 */

const fs = require('fs');
const path = require('path');

// Read the CSS file
const cssPath = path.join(__dirname, '_assets/css/bookmarks.css');
const cssContent = fs.readFileSync(cssPath, 'utf8');

// Extract desktop card dimensions
const desktopCardMatch = cssContent.match(/\.bookmark-card\s*\{[\s\S]*?width:\s*([\d.]+)px;[\s\S]*?height:\s*([\d.]+)px;/);
const desktopCardMainMatch = cssContent.match(/\.card-main\s*\{[\s\S]*?height:\s*([\d.]+)px;/);
const desktopCardFooterMatch = cssContent.match(/\.card-footer\s*\{[\s\S]*?height:\s*([\d.]+)px;/);

// Extract mobile media query rules
const mobileMediaMatch = cssContent.match(/@media\s*\(max-width:\s*768px\)\s*\{([\s\S]*?)@media/);
const mobileSection = mobileMediaMatch ? mobileMediaMatch[1] : '';

// Parse mobile card aspect ratio
const mobileAspectMatch = mobileSection.match(/\.bookmark-card\s*\{[\s\S]*?aspect-ratio:\s*([\d/\s]+);/);
const mobileCardMainFlexMatch = mobileSection.match(/\.card-main-link\s*\{[\s\S]*?flex:\s*([\d.]+);/);
const mobileCardMainHeightMatch = mobileSection.match(/\.card-main\s*\{[\s\S]*?height:\s*([\d.%]+);/);
const mobileCardMainFlexMatch2 = mobileSection.match(/\.card-main\s*\{[\s\S]*?flex:\s*([\d.]+);/);
const mobileCardFooterFlexMatch = mobileSection.match(/\.card-footer\s*\{[\s\S]*?flex:\s*([\d.]+);/);

console.log('╔════════════════════════════════════════════════════════════╗');
console.log('║         BOOKMARK CARD DIMENSIONS REPORT                     ║');
console.log('╚════════════════════════════════════════════════════════════╝\n');

// Desktop dimensions
console.log('📱 DESKTOP (Horizontal Scroll)');
console.log('─────────────────────────────────');
if (desktopCardMatch) {
  const width = desktopCardMatch[1];
  const height = desktopCardMatch[2];
  console.log(`Card dimensions: ${width}px × ${height}px`);
  console.log(`Aspect ratio: ${width}:${height} = ${(width/height).toFixed(3)}`);
}
if (desktopCardMainMatch && desktopCardFooterMatch) {
  const cardMain = parseInt(desktopCardMainMatch[1]);
  const cardFooter = parseInt(desktopCardFooterMatch[1]);
  const total = cardMain + cardFooter;
  console.log(`Card-main: ${cardMain}px (${(cardMain/total*100).toFixed(1)}%)`);
  console.log(`Card-footer: ${cardFooter}px (${(cardFooter/total*100).toFixed(1)}%)`);
}

console.log('\n📱 MOBILE (≤768px - 2x2 Grid)');
console.log('─────────────────────────────────');

if (mobileAspectMatch) {
  const aspectRatio = mobileAspectMatch[1].trim();
  console.log(`Aspect ratio constraint: ${aspectRatio}`);
  
  const [numWidth, numHeight] = aspectRatio.split('/').map(n => parseInt(n.trim()));
  console.log(`Aspect ratio value: ${(numWidth/numHeight).toFixed(3)}`);
}

// Calculate flex proportions
if (mobileCardMainFlexMatch) {
  const mainFlex = parseInt(mobileCardMainFlexMatch[1]);
  const footerFlex = parseInt(mobileCardFooterFlexMatch[1]);
  const total = mainFlex + footerFlex;
  console.log(`\nFlex proportions:`);
  console.log(`  Card-main-link flex: ${mainFlex} (${(mainFlex/total*100).toFixed(1)}%)`);
  console.log(`  Card-footer flex: ${footerFlex} (${(footerFlex/total*100).toFixed(1)}%)`);
}

if (mobileCardMainHeightMatch) {
  const mainHeight = mobileCardMainHeightMatch[1];
  console.log(`\nCard-main height: ${mainHeight}`);
}

console.log('\n💡 COMPARISON');
console.log('─────────────────────────────────');
console.log('For a mobile card of width W:');
console.log(`  Height = W × (582/520) = W × ${(582/520).toFixed(3)}`);
console.log(`\nExample at different widths:`);

const viewportWidths = [320, 375, 390, 450];
viewportWidths.forEach(vw => {
  // 2 columns with gap
  const gap = 1; // 1rem ≈ 16px, but let's account for padding too
  const padding = 1; // 1rem padding on each side
  const availableWidth = vw - (padding * 2 * 16) - (gap * 16);
  const cardWidth = availableWidth / 2;
  const cardHeight = cardWidth * (582 / 520);
  
  console.log(`  Viewport ${vw}px → Card: ${cardWidth.toFixed(0)}px × ${cardHeight.toFixed(0)}px`);
});

console.log('\n');
