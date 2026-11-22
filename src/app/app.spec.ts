import { TestBed } from '@angular/core/testing';
import { Router } from '@angular/router';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { App } from './app';
import { appConfig } from './app.config';

describe('Angular TypeScript Lab', () => {
  const scrollIntoViewDescriptor = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollIntoView');

  beforeEach(() => {
    // jsdom does not implement the media queries or scrolling used by PrimeNG overlays.
    vi.stubGlobal('matchMedia', (media: string): MediaQueryList => ({
      matches: false,
      media,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(() => true),
    }));
    Object.defineProperty(Element.prototype, 'scrollIntoView', {
      configurable: true,
      value: vi.fn(),
    });
    TestBed.configureTestingModule(appConfig);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    if (scrollIntoViewDescriptor) {
      Object.defineProperty(Element.prototype, 'scrollIntoView', scrollIntoViewDescriptor);
    } else {
      Reflect.deleteProperty(Element.prototype, 'scrollIntoView');
    }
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
    expect(page.querySelector('[role="status"]')?.textContent).toContain('1 of 7 complete');

    await router.navigateByUrl('/lessons/startup');
    await fixture.whenStable();
    expect(page.querySelector('h1')?.textContent).toContain('From HTML to Angular');
    expect(page.querySelector(startupButton)?.getAttribute('aria-pressed')).toBe('true');

    page.querySelector<HTMLButtonElement>(startupButton)?.click();
    await router.navigateByUrl('/lessons');
    await fixture.whenStable();
    expect(page.querySelector(startupButton)?.getAttribute('aria-pressed')).toBe('false');
    expect(page.querySelector('[role="status"]')?.textContent).toContain('0 of 7 complete');
  });

  it('updates when a route parameter changes and distinguishes missing lessons from unknown pages', async () => {
    const fixture = TestBed.createComponent(App);
    const router = TestBed.inject(Router);
    const page: HTMLElement = fixture.nativeElement;
    fixture.detectChanges();

    for (const [url, heading] of [
      ['/lessons/startup', 'From HTML to Angular'],
      ['/lessons/routing', 'URLs and the router'],
      ['/lessons/template-practice', 'Beginner practice: template interpolation'],
      ['/lessons/filter-practice', 'Intermediate practice: filtering with signals'],
      ['/lessons/derived-state-practice', 'Advanced practice: derived progress state'],
      ['/lessons/missing', 'Lesson not found'],
      ['/missing', 'Page not found'],
    ]) {
      await router.navigateByUrl(url);
      await fixture.whenStable();
      expect(page.querySelector('h1')?.textContent).toContain(heading);
    }
  });

  it.each([
    ['Beginner', ['From HTML to Angular', 'Components and bindings', 'Beginner practice: template interpolation']],
    ['Intermediate', ['URLs and the router', 'Intermediate practice: filtering with signals']],
    ['Advanced', ['Services and dependency injection', 'Advanced practice: derived progress state']],
  ])('filters lessons by %s and preserves completion when showing all levels again', async (level, titles) => {
    const fixture = TestBed.createComponent(App);
    const router = TestBed.inject(Router);
    const page: HTMLElement = fixture.nativeElement;
    fixture.detectChanges();
    await router.navigateByUrl('/lessons');
    await fixture.whenStable();

    const selectLevel = async (label: string) => {
      const dropdown = page.querySelector<HTMLElement>('[role="combobox"]');
      expect(dropdown).not.toBeNull();
      dropdown!.click();
      await fixture.whenStable();
      const option = Array.from(page.querySelectorAll<HTMLElement>('[role="option"]'))
        .find((element) => element.textContent?.trim() === label);
      expect(option).toBeDefined();
      option!.click();
      await fixture.whenStable();
    };

    expect(page.querySelectorAll('lab-lesson-card')).toHaveLength(7);
    await selectLevel(level);
    expect(Array.from(page.querySelectorAll('lab-lesson-card h2')).map((heading) => heading.textContent?.trim()))
      .toEqual(titles);
    expect(Array.from(page.querySelectorAll('lab-lesson-card .lesson-level')).map((badge) => badge.textContent?.trim()))
      .toEqual(titles.map(() => level.toLowerCase()));

    const completionButton = page.querySelector<HTMLButtonElement>('lab-lesson-card button');
    expect(completionButton).not.toBeNull();
    const buttonLabel = completionButton!.getAttribute('aria-label');
    completionButton!.click();
    await fixture.whenStable();
    expect(page.querySelector('[role="status"]')?.textContent).toContain('1 of 7 complete');

    await selectLevel('All levels');
    expect(page.querySelectorAll('lab-lesson-card')).toHaveLength(7);
    expect(Array.from(page.querySelectorAll('lab-lesson-card button'))
      .find((button) => button.getAttribute('aria-label') === buttonLabel)?.getAttribute('aria-pressed'))
      .toBe('true');
  });
});
