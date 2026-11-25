# Lessons

An installable Angular library containing the lab's seven-lesson catalog, list,
card, detail page, and shared in-memory progress store.

## Build and share

From the workspace root:

```shell
npm run pack:lessons
```

This builds the Angular Package Format library in `dist/lessons` and creates
`lessons-0.0.1.tgz` in the workspace root. Share that archive; recipients can install
it with `npm install ./lessons-0.0.1.tgz`. Nothing is published automatically.
For registry distribution, publish from `dist/lessons` after choosing an available
package name in this project's `package.json` and updating the workspace imports.

Consumers need Angular 22.2+, Angular CDK, Forms, Router, PrimeNG 22.1.5+, and RxJS 7.8
(within the peer dependency major versions). For the theme below, also install
`@primeuix/themes`.

## Import the module

Use the module in a standalone component's `imports`, or an NgModule's `imports`:

```typescript
import { Component } from '@angular/core';
import { LessonsModule } from 'lessons';

@Component({
  selector: 'app-learning',
  imports: [LessonsModule],
  template: '<lab-lesson-list />',
})
export class Learning {}
```

The module exports `LessonList`, `LessonCard`, and `LessonDetail`. These remain
standalone and can also be imported individually. `LessonCard` requires `lesson`
and `completed` inputs and emits `completionToggled`; `LessonDetail` accepts an `id`.
`Lesson`, `LessonLevel`, `LESSONS`, and `LessonStore` are also public exports.
The store is root-provided; do not provide it again in feature modules if pages
and the host header should share progress. Completion resets when the app reloads.

## Configure routing and PrimeNG

Importing `LessonsModule` does not register routes or change application providers.
Register the exported child routes under **`/lessons`**, which the card and back
links use, and enable route-to-input binding for the detail page:

```typescript
import { ApplicationConfig } from '@angular/core';
import { provideRouter, withComponentInputBinding } from '@angular/router';
import Aura from '@primeuix/themes/aura';
import { providePrimeNG } from 'primeng/config';
import { LESSON_ROUTES } from 'lessons';

export const appConfig: ApplicationConfig = {
  providers: [
    provideRouter(
      [{ path: 'lessons', children: LESSON_ROUTES }],
      withComponentInputBinding(),
    ),
    providePrimeNG({ theme: { preset: Aura } }),
  ],
};
```

The host must render a `RouterOutlet` (and import it for standalone hosts).
If rendering a detail component directly rather than through the router, bind
its `id` input explicitly. The exported routes set lab-specific document titles;
hosts can override the titles when composing their routes.

## Styles

Add this to the consumer's global stylesheet:

```css
@import 'lessons/styles.css';
```

Styles are scoped to lesson elements and the PrimeNG lesson filter overlay.
They use the host's `--cp-*` theme variables when present, with light-theme
fallbacks so they work without the lab's HTML shell. Configure PrimeNG's theme
and dark-mode selector to match the host application.

The catalog's source paths and exercises refer to the original lab workspace;
the packaged library does not include the host application's source files.
