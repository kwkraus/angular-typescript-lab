import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { RouterLink } from '@angular/router';
import { debounceTime, distinctUntilChanged, map, Subject } from 'rxjs';
import { type Lesson } from './lesson';
import { LessonStore } from './lesson-store';

@Component({
  selector: 'lab-rxjs-search',
  imports: [RouterLink],
  templateUrl: './rxjs-search.html',
})
export class RxjsSearch {
  private readonly store = inject(LessonStore);
  private readonly queries = new Subject<string>();

  readonly results = toSignal(
    this.queries.pipe(
      map((query) => query.trim().toLowerCase()),
      debounceTime(300),
      distinctUntilChanged(),
      map((query): readonly Lesson[] => this.store.lessons.filter((lesson) =>
        `${lesson.title} ${lesson.summary}`.toLowerCase().includes(query),
      )),
    ),
    { initialValue: this.store.lessons },
  );

  protected search(query: string): void {
    this.queries.next(query);
  }
}
