export type LessonLevel = 'beginner' | 'intermediate' | 'advanced' | 'crazy-hard';

export interface Lesson {
  readonly id: string;
  readonly title: string;
  readonly level: LessonLevel;
  readonly summary: string;
  readonly source: string;
  readonly exercise: string;
}

export const LESSONS: readonly Lesson[] = [
  {
    id: 'startup',
    title: 'From HTML to Angular',
    level: 'beginner',
    summary: 'Follow the app from its HTML host to the root component and application configuration.',
    source: 'src/main.ts',
    exercise: 'Find the root component selector, then locate the matching element in index.html.',
  },
  {
    id: 'components',
    title: 'Components and bindings',
    level: 'beginner',
    summary: 'Pass a typed value into a child component, then listen for a typed event from it.',
    source: 'projects/lessons/src/lib/lesson-card.ts',
    exercise: 'Try binding a string to the completed input. Run the build to see the template error, then undo the change.',
  },
  {
    id: 'routing',
    title: 'URLs and the router',
    level: 'intermediate',
    summary: 'See how one detail component handles different lessons by reading the URL parameter.',
    source: 'projects/lessons/src/lib/lesson.routes.ts',
    exercise: 'Change the lesson ID in the address bar to an unknown value. Compare that result with visiting /not-a-page.',
  },
  {
    id: 'services',
    title: 'Services and dependency injection',
    level: 'advanced',
    summary: 'Share progress across pages and the header without passing it through every component.',
    source: 'projects/lessons/src/lib/lesson-store.ts',
    exercise: 'Mark a lesson complete here, then return to the list. Refresh to see what in-memory state means.',
  },
  {
    id: 'template-practice',
    title: 'Beginner practice: template interpolation',
    level: 'beginner',
    summary: 'Render a lesson title and summary using Angular template expressions.',
    source: 'projects/lessons/src/lib/lesson-card.html',
    exercise: 'Add the lesson ID below the summary using interpolation. Open the list and check that each card shows its own ID.',
  },
  {
    id: 'filter-practice',
    title: 'Intermediate practice: filtering with signals',
    level: 'intermediate',
    summary: 'Trace how the difficulty dropdown updates a signal and recomputes the visible lessons.',
    source: 'projects/lessons/src/lib/lesson-list.ts',
    exercise: 'Select each difficulty, then All levels. Trace selectedLevel into visibleLessons and confirm that filtering does not change the completion total.',
  },
  {
    id: 'derived-state-practice',
    title: 'Advanced practice: derived progress state',
    level: 'advanced',
    summary: 'Extend the shared store with a computed value while keeping one source of truth.',
    source: 'projects/lessons/src/lib/lesson-store.ts',
    exercise: 'Add a computed remainingCount derived from lessons.length and completedCount(). Display it in the header and verify it updates from both list and detail pages.',
  },
];
