import type { Routes } from '@angular/router';
import { LESSON_ROUTES } from 'lessons';
import { NotFound } from './not-found';

export const routes: Routes = [
  // Match only the empty URL here, not every URL starting with an empty prefix.
  { path: '', pathMatch: 'full', redirectTo: 'lessons' },
  { path: 'lessons', children: LESSON_ROUTES },
  { path: '**', component: NotFound, title: 'Page not found | Angular TypeScript Lab' },
];
