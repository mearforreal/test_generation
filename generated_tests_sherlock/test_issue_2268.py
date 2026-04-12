// test/providers/fanpop.test.js
// Suggested file path: test/providers/fanpop.test.js

'use strict';

const assert = require('assert');

/**
 * Regression test for GitHub Issue #2268
 * Bug: Fanpop was not supported/included in the providers list
 * Fix (PR #2269): Added Fanpop site back which was removed earlier
 */

describe('Fanpop provider support (Issue #2268)', function() {
  let providers;

  before(function() {
    // Try to load providers from common locations
    try {
      providers = require('../../providers.json');
    } catch (e) {
      try {
        providers = require('../../src/providers.json');
      } catch (e2) {
        try {
          providers = require('../../data/providers.json');
        } catch (e3) {
          try {
            providers = require('../../db.json');
          } catch (e4) {
            try {
              providers = require('../../sites.json');
            } catch (e5) {
              // Will handle below
              providers = null;
            }
          }
        }
      }
    }
  });

  it('should include Fanpop in the supported providers list', function() {
    assert(providers !== null, 'Could not load providers file');
    
    const providersArray = Array.isArray(providers) ? providers : Object.values(providers);
    
    // Check if Fanpop is in the providers list
    const fanpopProvider = providersArray.find(function(provider) {
      if (typeof provider === 'string') {
        return provider.toLowerCase().includes('fanpop');
      }
      if (typeof provider === 'object' && provider !== null) {
        const name = (provider.name || provider.provider_name || provider.displayName || '').toLowerCase();
        const url = (provider.url || provider.provider_url || provider.endpoint || '').toLowerCase();
        return name.includes('fanpop') || url.includes('fanpop');
      }
      return false;
    });
    
    assert(fanpopProvider !== undefined, 
      'Fanpop should be included in the providers list but was not found. ' +
      'This is a regression for GitHub Issue #2268.');
  });

  it('should have Fanpop provider with fanpop.com URL', function() {
    assert(providers !== null, 'Could not load providers file');
    
    const providersArray = Array.isArray(providers) ? providers : Object.values(providers);
    
    const hasFanpopDomain = providersArray.some(function(provider) {
      if (typeof provider === 'string') {
        return provider.toLowerCase().includes('fanpop.com');
      }
      if (typeof provider === 'object' && provider !== null) {
        const searchStr = JSON.stringify(provider).toLowerCase();
        return searchStr.includes('fanpop.com');
      }
      return false;
    });
    
    assert(hasFanpopDomain, 
      'Fanpop (fanpop.com) should be present in the providers list. ' +
      'This is a regression for GitHub Issue #2268.');
  });
});
