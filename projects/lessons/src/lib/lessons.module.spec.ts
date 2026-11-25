import { Component, inject } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { expect, it } from 'vitest';
import { LessonStore, LessonsModule } from '../public-api';

@Component({
  imports: [LessonsModule],
  template: `
    <lab-lesson-list />
    <lab-lesson-card
      [lesson]="store.lessons[0]"
      [completed]="store.isComplete(store.lessons[0].id)"
      (completionToggled)="store.toggle($event)"
    />
    <lab-lesson-detail [id]="store.lessons[0].id" />
  `,
})
class Consumer {
  readonly store = inject(LessonStore);
}

it('exports all lesson components and shares progress through the public module API', async () => {
  TestBed.configureTestingModule({ providers: [provideRouter([])] });
  const fixture = TestBed.createComponent(Consumer);
  const page: HTMLElement = fixture.nativeElement;
  fixture.detectChanges();
  await fixture.whenStable();

  expect(page.querySelectorAll('lab-lesson-list lab-lesson-card')).toHaveLength(7);
  const card = page.querySelector('lab-lesson-list + lab-lesson-card');
  const button = card?.querySelector<HTMLButtonElement>('button');
  expect(button).not.toBeNull();
  expect(card?.querySelector('a')?.getAttribute('href')).toBe('/lessons/startup');
  button!.click();
  await fixture.whenStable();

  expect(fixture.componentInstance.store.completedCount()).toBe(1);
  expect(page.querySelector('lab-lesson-list button')?.getAttribute('aria-pressed')).toBe('true');
  expect(page.querySelector('lab-lesson-detail button')?.getAttribute('aria-pressed')).toBe('true');
});
