#!/usr/bin/env node

/**
 * Measure actual rendered card dimensions using browser automation
 * Usage: npx playwright install && node measure-rendered-cards.js
 */

const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const context = await browser.createContext();
  const page = await context.newPage();
  
  const filePath = path.join(__dirname, '_site/bookmarks/index.html');
  await page.goto(`file://${filePath}`);
  
  console.log('╔════════════════════════════════════════════════════════════╗');
  console.log('║      ACTUAL RENDERED CARD DIMENSIONS                        ║');
  console.log('╚════════════════════════════════════════════════════════════╝\n');
  
  // Test desktop viewport
  console.log('🖥️  DESKTOP VIEWPORT (1200px × 800px)');
  console.log('─────────────────────────────────────────');
  await page.setViewportSize({ width: 1200, height: 800 });
  
  const desktopMeasure = await page.evaluate(() => {
    const card = document.querySelector('.bookmark-card');
    if (!card) return null;
    const rect = card.getBoundingClientRect();
    const cardMain = card.querySelector('.card-main');
    const cardFooter = card.querySelector('.card-footer');
    const cardMainRect = cardMain?.getBoundingClientRect();
    const cardFooterRect = cardFooter?.getBoundingClientRect();
    
    return {
      card: { width: rect.width, height: rect.height },
      cardMain: { width: cardMainRect?.width, height: cardMainRect?.height },
      cardFooter: { width: cardFooterRect?.width, height: cardFooterRect?.height }
    };
  });
  
  if (desktopMeasure) {
    const { card, cardMain, cardFooter } = desktopMeasure;
    console.log(`Card: ${card.width.toFixed(0)}px × ${card.height.toFixed(0)}px`);
    console.log(`Aspect ratio: ${(card.width/card.height).toFixed(3)}`);
    if (cardMain && cardFooter) {
      const total = cardMain.height + cardFooter.height;
      console.log(`Card-main: ${cardMain.height.toFixed(0)}px (${(cardMain.height/total*100).toFixed(1)}%)`);
      console.log(`Card-footer: ${cardFooter.height.toFixed(0)}px (${(cardFooter.height/total*100).toFixed(1)}%)`);
    }
  }
  
  // Test mobile viewport (375px)
  console.log('\n📱 MOBILE VIEWPORT (375px × 812px - iPhone 12)');
  console.log('─────────────────────────────────────────');
  await page.setViewportSize({ width: 375, height: 812 });
  await page.waitForTimeout(500);
  
  const mobileMeasure = await page.evaluate(() => {
    const cards = document.querySelectorAll('.bookmark-card');
    if (cards.length === 0) return null;
    
    // Measure first card
    const card = cards[0];
    const rect = card.getBoundingClientRect();
    const cardMain = card.querySelector('.card-main');
    const cardFooter = card.querySelector('.card-footer');
    const cardMainRect = cardMain?.getBoundingClientRect();
    const cardFooterRect = cardFooter?.getBoundingClientRect();
    
    // Count how many cards are visible
    const visibleCards = Array.from(cards).filter(c => {
      const r = c.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    }).length;
    
    return {
      visibleCards,
      card: { width: rect.width, height: rect.height },
      cardMain: { width: cardMainRect?.width, height: cardMainRect?.height },
      cardFooter: { width: cardFooterRect?.width, height: cardFooterRect?.height }
    };
  });
  
  if (mobileMeasure) {
    const { visibleCards, card, cardMain, cardFooter } = mobileMeasure;
    console.log(`Cards per row: 2 (${visibleCards} total visible)`);
    console.log(`Card: ${card.width.toFixed(0)}px × ${card.height.toFixed(0)}px`);
    console.log(`Aspect ratio: ${(card.width/card.height).toFixed(3)}`);
    if (cardMain && cardFooter) {
      const total = cardMain.height + cardFooter.height;
      console.log(`Card-main: ${cardMain.height.toFixed(0)}px (${(cardMain.height/total*100).toFixed(1)}%)`);
      console.log(`Card-footer: ${cardFooter.height.toFixed(0)}px (${(cardFooter.height/total*100).toFixed(1)}%)`);
      console.log(`\nCard details:`);
      console.log(`  Image wrapper visible: ${cardMain.height.toFixed(0)}px`);
      console.log(`  Footer visible: ${cardFooter.height.toFixed(0)}px`);
    }
  }
  
  // Test tablet viewport (768px)
  console.log('\n📱 TABLET VIEWPORT (768px × 1024px)');
  console.log('─────────────────────────────────────────');
  await page.setViewportSize({ width: 768, height: 1024 });
  await page.waitForTimeout(500);
  
  const tabletMeasure = await page.evaluate(() => {
    const cards = document.querySelectorAll('.bookmark-card');
    if (cards.length === 0) return null;
    
    const card = cards[0];
    const rect = card.getBoundingClientRect();
    const cardMain = card.querySelector('.card-main');
    const cardFooter = card.querySelector('.card-footer');
    const cardMainRect = cardMain?.getBoundingClientRect();
    const cardFooterRect = cardFooter?.getBoundingClientRect();
    
    return {
      card: { width: rect.width, height: rect.height },
      cardMain: { width: cardMainRect?.width, height: cardMainRect?.height },
      cardFooter: { width: cardFooterRect?.width, height: cardFooterRect?.height }
    };
  });
  
  if (tabletMeasure) {
    const { card, cardMain, cardFooter } = tabletMeasure;
    console.log(`Card: ${card.width.toFixed(0)}px × ${card.height.toFixed(0)}px`);
    console.log(`Aspect ratio: ${(card.width/card.height).toFixed(3)}`);
    if (cardMain && cardFooter) {
      const total = cardMain.height + cardFooter.height;
      console.log(`Card-main: ${cardMain.height.toFixed(0)}px (${(cardMain.height/total*100).toFixed(1)}%)`);
      console.log(`Card-footer: ${cardFooter.height.toFixed(0)}px (${(cardFooter.height/total*100).toFixed(1)}%)`);
    }
  }
  
  console.log('\n✅ Analysis complete\n');
  
  await browser.close();
})().catch(console.error);
