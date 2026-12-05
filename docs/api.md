# API reference

FastAPI is the authority for saved settings, feedback and counters. A caller
must submit the current round number with feedback. The database locks that
carousel while recording the event and updating counts.

| Method | Path | Result |
|---|---|---|
| GET | `/health` | Process liveness; no database query |
| GET | `/carousels` | Saved projects, alternatives and history |
| POST | `/carousels` | New project and Beta(1, 1) alternatives |
| GET | `/carousels/{id}` | One saved project |
| PUT | `/carousels/{id}` | Partial manual maintenance update |
| POST | `/interactions` | Event, counters and next round saved together |
| PUT | `/carousels/{id}/reset` | Clear observations and restore priors |
| DELETE | `/carousels/{id}` | Delete the project and its children |

Successful operations return 200. Invalid input returns 422; missing projects
return 404; stale/repeated feedback rounds return 409. The maintenance PUT is
for exercises and does not rebuild history; use interactions for user feedback.

See [the worked request example](examples.md) or the running
[OpenAPI playground](http://localhost:8000/docs).

For a step-by-step introduction to GET, POST, PUT and DELETE, see the
[backend tutorial](backend_tutorial.md). It starts with request-only examples
under `/tutorial`, then uses a separate dummy SQLite database under
`/tutorial/db/items`.

## Application

::: main

## Sessions and initialization

::: db.database

## Database operations

::: db.crud

## Carousel routes

::: routes.carousels

## Interaction route

::: routes.interactions

## System routes

::: routes.system

## Tutorial routes

::: routes.tutorial
