import { Location } from '@angular/common';
import { provideLocationMocks } from '@angular/common/testing';
import { TestBed } from '@angular/core/testing';
import { NavigationEnd, Router } from '@angular/router';
import { filter, firstValueFrom } from 'rxjs';
import { beforeEach, describe, expect, it } from 'vitest';
import { App } from './app';
import { appConfig } from './app.config';

describe('Angular TypeScript Lab', () => {
  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [...appConfig.providers, provideLocationMocks()],
    });
  });

  it('redirects home and keeps completion in sync across list, detail, and header', async () => {
    const fixture = TestBed.createComponent(App);
    const router = TestBed.inject(Router);
    const page: HTMLElement = fixture.nativeElement;

    fixture.detectChanges();
    await router.navigateByUrl('/');
    await fixture.whenStable();
    expect(router.url).toBe('/lessons');

    const startupButton = 'button[aria-label="Complete: From HTML to Angular"]';
    page.querySelector<HTMLButtonElement>(startupButton)?.click();
    await fixture.whenStable();
    expect(page.querySelector('header [role="status"]')?.textContent).toContain('1 of 4 complete');

    await router.navigateByUrl('/lessons/startup');
    await fixture.whenStable();
    expect(page.querySelector('h1')?.textContent).toContain('From HTML to Angular');
    expect(page.querySelector(startupButton)?.getAttribute('aria-pressed')).toBe('true');

    page.querySelector<HTMLButtonElement>(startupButton)?.click();
    await router.navigateByUrl('/lessons');
    await fixture.whenStable();
    expect(page.querySelector(startupButton)?.getAttribute('aria-pressed')).toBe('false');
    expect(page.querySelector('header [role="status"]')?.textContent).toContain('0 of 4 complete');
  });

  it('preserves cards and progress through filtering and resets the filter on every return', async () => {
    const fixture = TestBed.createComponent(App);
    const router = TestBed.inject(Router);
    const location = TestBed.inject(Location);
    const page: HTMLElement = fixture.nativeElement;
    fixture.detectChanges();
    router.initialNavigation();
    await fixture.whenStable();

    function element<T extends Element>(selector: string): T {
      const found = page.querySelector<T>(selector);
      if (!found) {
        throw new Error(`Missing element: ${selector}`);
      }
      return found;
    }

    async function choose(value: string) {
      const select = element<HTMLSelectElement>('select');
      select.value = value;
      select.dispatchEvent(new Event('change', { bubbles: true }));
      await fixture.whenStable();
    }

    const cardContent = () => Array.from(page.querySelectorAll('lab-lesson-card'), (card) => ({
      title: card.querySelector('h2')?.textContent,
      href: card.querySelector('a')?.getAttribute('href'),
      summary: card.querySelector('article > p:not(.eyebrow)')?.textContent,
      button: card.querySelector('button')?.getAttribute('aria-label'),
    }));
    const original = cardContent();
    const startupButton = 'button[aria-label="Complete: From HTML to Angular"]';
    await choose('Beginner');
    element<HTMLButtonElement>(startupButton).click();
    await fixture.whenStable();
    expect(page.querySelector('header [role="status"]')?.textContent).toContain('1 of 4 complete');
    await choose('Advanced');
    expect(page.querySelector(startupButton)).toBeNull();
    await choose('All');
    expect(cardContent()).toEqual(original);
    expect(element(startupButton).getAttribute('aria-pressed')).toBe('true');

    for (const returnVia of ['detail', 'header', 'history']) {
      await choose('Beginner');
      element<HTMLAnchorElement>('h2 a[href="/lessons/startup"]').click();
      await fixture.whenStable();
      expect(router.url).toBe('/lessons/startup');
      expect(element(startupButton).getAttribute('aria-pressed')).toBe('true');
      if (returnVia === 'history') {
        const navigation = firstValueFrom(router.events.pipe(
          filter((event) => event instanceof NavigationEnd),
        ));
        location.back();
        await navigation;
      } else {
        element<HTMLAnchorElement>(
          returnVia === 'detail' ? 'main > lab-lesson-detail > a' : 'header nav a',
        ).click();
      }
      await fixture.whenStable();
      expect(router.url).toBe('/lessons');
      expect(element<HTMLSelectElement>('select').value).toBe('All');
      expect(cardContent()).toEqual(original);
      expect(element(startupButton).getAttribute('aria-pressed')).toBe('true');
      expect(page.querySelector('header [role="status"]')?.textContent).toContain('1 of 4 complete');
    }

    await choose('Advanced');
    await router.navigateByUrl('/lessons/startup');
    await fixture.whenStable();
    expect(page.querySelector('h1')?.textContent).toBe('From HTML to Angular');
    element<HTMLButtonElement>(startupButton).click();
    await fixture.whenStable();
    expect(page.querySelector('header [role="status"]')?.textContent).toContain('0 of 4 complete');
  });

  it('updates when a route parameter changes and distinguishes missing lessons from unknown pages', async () => {
    const fixture = TestBed.createComponent(App);
    const router = TestBed.inject(Router);
    const page: HTMLElement = fixture.nativeElement;
    fixture.detectChanges();

    for (const [url, heading] of [
      ['/lessons/startup', 'From HTML to Angular'],
      ['/lessons/routing', 'URLs and the router'],
      ['/lessons/missing', 'Lesson not found'],
      ['/missing', 'Page not found'],
    ]) {
      await router.navigateByUrl(url);
      await fixture.whenStable();
      expect(page.querySelector('h1')?.textContent).toContain(heading);
    }
  });
});
