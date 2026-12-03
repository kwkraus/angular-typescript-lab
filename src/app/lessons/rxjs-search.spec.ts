import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { RxjsSearch } from './rxjs-search';

describe('RxJS lesson search', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    TestBed.configureTestingModule({ providers: [provideRouter([])] });
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  function createDemo() {
    const fixture = TestBed.createComponent(RxjsSearch);
    fixture.detectChanges();
    const page: HTMLElement = fixture.nativeElement;
    const input = page.querySelector<HTMLInputElement>('input')!;
    const type = (query: string) => {
      input.value = query;
      input.dispatchEvent(new Event('input'));
    };
    return { fixture, page, type };
  }

  it('shows all lessons initially and waits 300 ms after the latest input', () => {
    const { fixture, page, type } = createDemo();
    const initial = fixture.componentInstance.results();
    expect(page.querySelectorAll('ul li')).toHaveLength(5);

    type('components');
    vi.advanceTimersByTime(200);
    type('  ROUTER  ');
    vi.advanceTimersByTime(299);
    expect(fixture.componentInstance.results()).toBe(initial);

    vi.advanceTimersByTime(1);
    fixture.detectChanges();
    expect(page.querySelectorAll('ul li')).toHaveLength(1);
    expect(page.querySelector('li a')?.textContent).toBe('URLs and the router');
  });

  it('skips repeated normalized queries after debouncing', () => {
    const { fixture, type } = createDemo();
    type('router');
    vi.advanceTimersByTime(300);
    const results = fixture.componentInstance.results();
    expect(results).toHaveLength(1);

    type(' ROUTER ');
    vi.advanceTimersByTime(300);
    expect(fixture.componentInstance.results()).toBe(results);
  });

  it('shows an empty state and restores all lessons when cleared', () => {
    const { fixture, page, type } = createDemo();
    type('no-such-lesson');
    vi.advanceTimersByTime(300);
    fixture.detectChanges();
    expect(page.querySelector('[role="status"]')?.textContent).toBe('0 lessons found');
    expect(page.textContent).toContain('No lessons match.');

    type('');
    vi.advanceTimersByTime(300);
    fixture.detectChanges();
    expect(page.querySelectorAll('li a')).toHaveLength(5);
    expect(page.querySelector('[role="status"]')?.textContent).toBe('5 lessons found');
  });
});
