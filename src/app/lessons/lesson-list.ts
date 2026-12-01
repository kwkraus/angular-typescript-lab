import { Component, computed, inject, signal } from '@angular/core';
import { DIFFICULTY_FILTERS, type DifficultyFilter } from './lesson';
import { LessonCard } from './lesson-card';
import { LessonStore } from './lesson-store';

@Component({
  selector: 'lab-lesson-list',
  imports: [LessonCard],
  templateUrl: './lesson-list.html',
})
export class LessonList {
  // The list and the detail page both receive the same root-provided instance.
  protected readonly store = inject(LessonStore);
  protected readonly difficulties = DIFFICULTY_FILTERS;
  protected readonly selectedDifficulty = signal<DifficultyFilter>('All');
  protected readonly visibleLessons = computed(() => {
    const difficulty = this.selectedDifficulty();
    return difficulty === 'All'
      ? this.store.lessons
      : this.store.lessons.filter((lesson) => lesson.difficulty === difficulty);
  });

  protected changeDifficulty(value: string): void {
    const difficulty = this.difficulties.find((option) => option === value);
    if (difficulty === undefined) {
      throw new Error(`Unknown difficulty filter: ${value}`);
    }
    this.selectedDifficulty.set(difficulty);
  }
}
