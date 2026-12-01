import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { describe, expect, it } from 'vitest';
import { LESSONS, type Lesson } from './lesson';
import { LessonList } from './lesson-list';
import { LessonStore } from './lesson-store';

function render(lessons: readonly Lesson[] = LESSONS) {
  const store = new LessonStore();
  Object.defineProperty(store, 'lessons', { value: lessons });
  TestBed.configureTestingModule({
    providers: [provideRouter([]), { provide: LessonStore, useValue: store }],
  });
  const fixture = TestBed.createComponent(LessonList);
  const page: HTMLElement = fixture.nativeElement;
  fixture.detectChanges();

  function select() {
    const control = page.querySelector('select');
    expect(control).not.toBeNull();
    if (!control) {
      throw new Error('Difficulty select is missing');
    }
    return control;
  }

  return {
    page,
    select,
    async choose(value: string) {
      select().value = value;
      select().dispatchEvent(new Event('change', { bubbles: true }));
      await fixture.whenStable();
    },
    titles: () => Array.from(page.querySelectorAll('h2 a'), (link) => link.textContent?.trim()),
    links: () => Array.from(page.querySelectorAll('h2 a'), (link) => link.getAttribute('href')),
  };
}

describe('Lesson difficulty filter', () => {
  it('starts with All and exposes the four exact labels and values', () => {
    const view = render();
    expect(view.select().value).toBe('All');
    expect(Array.from(view.select().options, (option) => [option.text, option.value])).toEqual([
      ['All', 'All'],
      ['Beginner', 'Beginner'],
      ['Intermediate', 'Intermediate'],
      ['Advanced', 'Advanced'],
    ]);
    expect(view.titles()).toEqual([
      'From HTML to Angular',
      'Components and bindings',
      'URLs and the router',
      'Services and dependency injection',
    ]);
    expect(view.links()).toEqual([
      '/lessons/startup', '/lessons/components', '/lessons/routing', '/lessons/services',
    ]);
  });

  it.each([
    ['Beginner', ['From HTML to Angular', 'Components and bindings'], ['/lessons/startup', '/lessons/components']],
    ['Intermediate', ['URLs and the router'], ['/lessons/routing']],
    ['Advanced', ['Services and dependency injection'], ['/lessons/services']],
  ])('shows only %s lessons and restores All without duplicates', async (difficulty, titles, links) => {
    const view = render();
    await view.choose(difficulty);
    expect(view.titles()).toEqual(titles);
    expect(view.links()).toEqual(links);
    await view.choose(difficulty);
    expect(view.titles()).toEqual(titles);
    await view.choose('All');
    expect(view.titles()).toEqual(LESSONS.map((lesson) => lesson.title));
  });

  it('preserves interleaved catalog order and excludes missing or unexpected metadata', async () => {
    const invalid = [undefined, '', 'beginner', ' Beginner ', 'Expert'].map((difficulty, index) => {
      const lesson: Lesson = { ...LESSONS[0], id: `invalid-${index}`, title: `Invalid ${index}` };
      Object.defineProperty(lesson, 'difficulty', { value: difficulty });
      return lesson;
    });
    const lessons = [
      invalid[0], LESSONS[1], invalid[1], LESSONS[3], invalid[2],
      LESSONS[0], invalid[3], LESSONS[2], invalid[4],
    ];
    const view = render(lessons);
    expect(view.titles()).toEqual(lessons.map((lesson) => lesson.title));
    for (const [choice, expected] of [
      ['Beginner', [LESSONS[1].title, LESSONS[0].title]],
      ['Intermediate', [LESSONS[2].title]],
      ['Advanced', [LESSONS[3].title]],
    ] as const) {
      await view.choose(choice);
      expect(view.titles()).toEqual(expected);
    }
    await view.choose('All');
    expect(view.titles()).toEqual(lessons.map((lesson) => lesson.title));
    expect(invalid.map((lesson) => lesson.difficulty)).toEqual([
      undefined, '', 'beginner', ' Beginner ', 'Expert',
    ]);
  });

  it('explains empty results, retains the selection, and recovers through All', async () => {
    const view = render([LESSONS[0]]);
    await view.choose('Advanced');
    expect(view.titles()).toEqual([]);
    expect(view.page.textContent).toContain('No lessons match this difficulty.');
    expect(view.select().value).toBe('Advanced');
    await view.choose('All');
    expect(view.titles()).toEqual([LESSONS[0].title]);
    expect(view.page.textContent).not.toContain('No lessons match this difficulty.');
  });

  it('keeps the filter usable with an empty catalog', async () => {
    const view = render([]);
    await view.choose('Beginner');
    expect(view.titles()).toEqual([]);
    expect(view.page.textContent).toContain('No lessons match this difficulty.');
    await view.choose('All');
    expect(view.select().value).toBe('All');
    expect(view.titles()).toEqual([]);
  });

  it('labels the native control, retains focus, and announces count and difficulty changes', async () => {
    const view = render();
    const select = view.select();
    expect(Array.from(select.labels ?? [], (label) => label.textContent?.trim())).toEqual(['Difficulty']);
    const status = view.page.querySelector('[role="status"]');
    expect(status).not.toBeNull();
    expect(status?.getAttribute('aria-live')).toBe('polite');
    expect(status?.getAttribute('aria-atomic')).toBe('true');
    select.focus();
    for (const [choice, count] of [['Beginner', 2], ['Intermediate', 1], ['Advanced', 1], ['All', 4]] as const) {
      await view.choose(choice);
      expect(document.activeElement).toBe(select);
      expect(select.selectedOptions[0].text).toBe(choice);
      expect(view.page.querySelector('[role="status"]')).toBe(status);
      expect(status?.textContent).toContain(`${count} ${count === 1 ? 'lesson' : 'lessons'} shown.`);
      expect(status?.textContent).toContain(`Difficulty: ${choice}.`);
    }
  });

  it('retains the live status across empty results and recovery', async () => {
    const view = render([LESSONS[0]]);
    const status = view.page.querySelector('[role="status"]');
    expect(status).not.toBeNull();
    view.select().focus();
    await view.choose('Advanced');
    expect(status?.textContent).toContain('0 lessons shown. Difficulty: Advanced.');
    expect(document.activeElement).toBe(view.select());
    await view.choose('All');
    expect(view.page.querySelector('[role="status"]')).toBe(status);
    expect(status?.textContent).toContain('1 lesson shown. Difficulty: All.');
  });
});
