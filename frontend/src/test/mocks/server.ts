/**
 * server.ts - MSW Server Setup
 * 
 * 🎯 Purpose: Setup MSW server for Node environment (tests)
 */

import { setupServer } from 'msw/node';
import { handlers } from './handlers';

// Setup server with default handlers
export const server = setupServer(...handlers);
