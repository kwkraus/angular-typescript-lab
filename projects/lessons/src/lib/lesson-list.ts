import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { SelectModule } from 'primeng/select';
import type { LessonLevel } from './lesson';
import { LessonCard } from './lesson-card';
import { LessonStore } from './lesson-store';

@Component({
  selector: 'lab-lesson-list',
  imports: [FormsModule, SelectModule, LessonCard],
  templateUrl: './lesson-list.html',
})
export class LessonList {
  // The list and the detail page both receive the same root-provided instance.
  protected readonly store = inject(LessonStore);
  protected readonly selectedLevel = signal<LessonLevel | 'all'>('all');
  protected readonly levelOptions: { label: string; value: LessonLevel | 'all' }[] = [
    { label: 'All levels', value: 'all' },
    { label: 'Beginner', value: 'beginner' },
    { label: 'Intermediate', value: 'intermediate' },
    { label: 'Advanced', value: 'advanced' },
    { label: 'Crazy Hard', value: 'crazy-hard' }
  ];
  protected readonly visibleLessons = computed(() => {
    const level = this.selectedLevel();
    return this.store.lessons.filter((lesson) => level === 'all' || lesson.level === level);
  });
  protected readonly sig1 = signal(1);

  signalevent(x: number): void{
    this.sig1.set(x);
  }


}
