import { NgModule } from '@angular/core';
import { LessonCard } from './lesson-card';
import { LessonDetail } from './lesson-detail';
import { LessonList } from './lesson-list';

@NgModule({
  imports: [LessonCard, LessonDetail, LessonList],
  exports: [LessonCard, LessonDetail, LessonList],
})
export class LessonsModule {}
