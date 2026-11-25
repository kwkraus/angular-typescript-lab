import type { Routes } from '@angular/router';
import { LessonDetail } from './lesson-detail';
import { LessonList } from './lesson-list';

export const LESSON_ROUTES: Routes = [
  { path: '', component: LessonList, title: 'Lessons | Angular TypeScript Lab' },
  { path: ':id', component: LessonDetail, title: 'Lesson | Angular TypeScript Lab' },
];
