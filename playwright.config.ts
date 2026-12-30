import { defineConfig } from '@playwright/test';
import { existsSync } from 'node:fs';
import path from 'node:path';
if (existsSync('.cache/browsers')) process.env.PLAYWRIGHT_BROWSERS_PATH ??= path.resolve('.cache/browsers');
export default defineConfig({ testDir: './tests/browser', timeout: 30000, workers: 1, reporter: 'list', use: { baseURL: 'http://127.0.0.1:5173', screenshot: 'only-on-failure', trace: 'retain-on-failure' }, projects: [{ name: 'desktop', use: { viewport: { width: 1440, height: 1000 } } }, { name: 'mobile', use: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } }], webServer: { command: 'npm run dev -- --port 5173', url: 'http://127.0.0.1:5173', reuseExistingServer: true } });
